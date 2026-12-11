"""G1 stair task with a goal-reaching reward (mjlab 1.6.1).

Each episode the robot gets a goal on the far side of the stair flight
(3.5 m from the tile centre, random direction). The command it observes points
at that goal (body frame: vx, vy, turn rate). Reward: world-frame progress
toward the goal plus a bonus for standing at it. The terrain level goes up only
when the robot arrived, and down when it covered less than half the way.

TWO_CRITICS=1 adds a second value network for the goal rewards.

v3 (all new switches default to the v2 behaviour):
  LIMB_W=-1.0        per-step penalty, weight x (number of limb groups touching the terrain), groups =
                     left knee, right knee, left arm (elbow/wrist/hand), right arm; mjlab scales by dt,
                     so one group in contact for 1 s costs 1.0 (progress pays at most 4*0.8 = 3.2 per s).
  LIMB_TERM=1        terminate on knee (shin) ground contact that lasted longer than LIMB_TERM_S
                     (default 0.2 s; 0 = first touch), only from training iteration LIMB_TERM_IT
                     (default 0) and only for robots on terrain level >= LIMB_TERM_LEVEL (default 0).
                     Counts as a fall: fail penalty and level down. Switched off in EVAL.
  LIMB_SUS_S=0.2     contact longer than this counts as "sustained" in the logs.
  Logs (curriculum/terrain_levels/...): limb_contact (unchanged v2 metric), limb_brief, limb_sustained,
  limb_nofall (limb contact among episodes that did not fall), knee_contact, knee_sustained,
  arm_contact, fell, limb_time (share of steps with any limb contact).

v4 (every new switch is OFF by default; with none set, v4 = v3). Reward units: mjlab multiplies every
term by dt = 0.02 s, so a term value v costs/pays W*v per second. Progress pays at most 4.0*0.8 = 3.2 per s.
  KNOCK_W=-2.0       paid ONCE per new onset of a limb-group (left/right shin = knee_link, left/right arm) terrain
                     contact whose normal force exceeds KNOCK_F (default 50 N). Force from an extra contact sensor
                     with force history over all 4 physics sub-steps; the threshold uses the sub-step MAX, onsets
                     need KNOCK_GAP (4) sub-steps = 20 ms below the threshold before (one knock, one cost). The term returns onsets/dt, so each knock costs
                     exactly |KNOCK_W| reward (KNOCK_W=-2: one knock = 0.63 s of full-speed progress).
  KNOCK_FW=-0.5      force-scaled term: per 20 ms step, sum over groups of clip(mean-over-sub-steps force / 327 N, 0, 3),
                     returned /dt, so one step at body-weight force costs |KNOCK_FW|.
  KNOCK_LOG=1        only add the sensor and the knock logs (no reward). Any knock option switches the logs on.
  STAND_W=1.0        reward exp(-(max(STAND_H - h, 0) / STAND_STD)^2), h = pelvis height above the stance feet
                     (foot sites, sole level; mean of feet in contact, else the lower foot). One-sided: being taller
                     is never punished. STAND_H default 0.73 (measured flat walking value), STAND_STD default 0.10.
  PELVIS_PITCH_W=-2.0 penalty max(|pelvis pitch| - PELVIS_PITCH_DEG, 0) in rad (default 10 deg), per second.
  WAIST_LIMIT_W=-1.0 penalty clip((WAIST_MARGIN_DEG - distance of waist_pitch_joint to its nearer limit)/margin, 0, 1)
                     per second (margin default 5 deg).
  STRAIGHT_POSE=1    the `pose` reward's reference uses straighter legs (HOME keyframe: hip_pitch -0.1, knee 0.3,
                     ankle_pitch -0.2) instead of the knees-bent default (-0.312/0.669/-0.363). Spawn and action
                     offset are unchanged.
  CMD_MIX=0.4        share of episodes whose command is a planner-style command, resampled every CMD_T_MIN..CMD_T_MAX
                     s (2-6): CMD_STOP (0.15) stop, CMD_SPIN (0.15) turn on the spot (wz U(-1,1)), rest forward
                     U(CMD_VMIN, CMD_VMAX) (0.1-0.8) with wz = 0 for half and U(-1,1) for the other half. These robots
                     get no goal progress / reach reward (only tracking), never promote, demote only when they fall.
  YAW_W=2.0          reward exp(-(wz_cmd - wz_world)^2 / YAW_STD2) (default 0.1), wz about the world vertical.
  TRACK_STD=0.25     std of the stock linear tracking kernel (stock sqrt(0.25) = 0.5 m/s).
  PROMOTE_CLEAN=1    promotion also needs no shin knock above KNOCK_F in the episode.
  TOE_GAP_W=-0.5     per landing (once, like KNOCK_W; landing = first foot contact after >= TOE_MIN_AIR=0.1 s in the air): ground height 5 cm ahead of the toe more than TOE_GAP_H
                     (0.03 m) above the sole at touchdown. Read from a down ray per foot (sensed one step later).
  Logs: Episode_Reward/<term>, Curriculum/terrain_levels/{knock_ep, shin_knock_ep, knocks_per_ep, mix_fell, mix_share},
  Metrics/knock_onsets_per_robot_s, Metrics/knock_robot_share_step, Metrics/pelvis_h_mean, Metrics/pelvis_pitch_deg_mean,
  Metrics/waist_near_limit_share, Metrics/toe_gap_bad_share.

Run: python stairs_goal_task.py G1-Stairs-Goal --env.scene.num-envs 2048 ...
"""
import copy, json, math, os
from dataclasses import dataclass

import torch
import mjlab.tasks  # noqa: F401  (fills the registry)
from mjlab.tasks.registry import register_mjlab_task
from mjlab.tasks.velocity.rl import VelocityOnPolicyRunner
from mjlab.tasks.velocity.config.g1.env_cfgs import unitree_g1_rough_env_cfg
from mjlab.tasks.velocity.config.g1.rl_cfg import unitree_g1_ppo_runner_cfg
from mjlab.tasks.velocity.mdp.velocity_command import (
  UniformVelocityCommand, UniformVelocityCommandCfg)
from mjlab.utils.lab_api.math import wrap_to_pi
from rsl_rl.algorithms import PPO
from mjlab.sensor import ContactMatch, ContactSensorCfg
from mjlab.tasks.velocity.mdp.terminations import illegal_contact

E = os.environ.get
HMIN, HMAX = float(E("STAIR_HMIN", "0.02")), float(E("STAIR_HMAX", "0.22"))
NOISE = float(E("SCAN_NOISE", "0.02"))
INIT = int(E("INIT_LEVEL", "1"))
GOAL_R = float(E("GOAL_R", "3.5"))        # goal on a square ring this far from the tile centre
ARRIVE = float(E("ARRIVE", "0.4"))        # counts as arrived inside this distance
SPEED = (float(E("SPEED_MIN", "0.5")), float(E("SPEED_MAX", "0.8")))
W_PROG, W_REACH, W_TRACK = float(E("W_PROG", "4.0")), float(E("W_REACH", "2.0")), float(E("W_TRACK", "0.0"))
TWO = E("TWO_CRITICS", "0") == "1"
# REWARD=progress: dense reward for speed toward the goal (our first version).
# REWARD=long: sparse reward after the published goal-reaching recipe: paid for the
#   distance to the goal only once arrived or in the last seconds of the episode;
#   nothing for speed toward the goal or for distance covered.
MODE = E("REWARD", "progress")
W_B, W_S = float(E("W_B", "5.0")), float(E("W_S", "5.0"))   # broad (2.5 m) and sharp (0.25 m) scale
FINAL_S = float(E("FINAL_S", "2.0"))                         # gate opens this long before the time limit
W_STILL, W_FAIL = float(E("W_STILL", "1.0")), float(E("W_FAIL", "-200.0"))
GOAL_TERMS = ("goal_progress", "goal_reached") if MODE == "progress" else ("goal_pos", "goal_still", "fail")
C_W1, C_W2 = float(E("C_W1", "1.0")), float(E("C_W2", "1.0"))
# Discount per critic. Paper values: stability 0.95 (0.4 s horizon), navigation 0.997 (6.7 s).
# Default 0.99 for both = what the single critic uses.
G_STAB, G_NAV = float(E("G_STAB", "0.99")), float(E("G_NAV", "0.99"))
KEEP = tuple(E("KEEP", "flat,pyramid_stairs,pyramid_stairs_inv").split(","))
EP_S = float(E("EP_S", "16.0"))            # episode length in seconds
NO_PUSH = E("NO_PUSH", "0") == "1"         # switch off the random pushes
SPREAD = float(E("GOAL_SPREAD", "30.0"))   # goal direction: a tile axis +- this many degrees
PLANNER = int(E("PLANNER", "0"))           # eval only: 1 = constant vx, 2 = constant vx + yaw steering to the goal
PLANNER_VX = float(E("PLANNER_VX", "0.5"))
FACE = E("FACE", "0") == "1"   # command is forward speed + turn only (never backward/sideways); progress is paid only while facing the goal
TORSO = r"^(pelvis|torso_link)$"
LIMBS = r"^(left_knee_link|right_knee_link|.*wrist.*|.*elbow.*)$"
LIMB_W = float(E("LIMB_W", "0.0"))         # weight per limb group in ground contact (negative = penalty)
LIMB_TERM = E("LIMB_TERM", "0") == "1"     # terminate on sustained knee ground contact
LIMB_TERM_S = float(E("LIMB_TERM_S", "0.2"))
LIMB_TERM_IT = int(E("LIMB_TERM_IT", "0"))       # from this training iteration on
LIMB_TERM_LEVEL = int(E("LIMB_TERM_LEVEL", "0")) # only on terrain levels >= this
LIMB_SUS_S = float(E("LIMB_SUS_S", "0.2"))
# ---- v4 switches (all off by default) ----
KNOCK_W = float(E("KNOCK_W", "0.0"))
KNOCK_F = float(E("KNOCK_F", "50.0"))
KNOCK_FW = float(E("KNOCK_FW", "0.0"))
KNOCK_GAP = int(E("KNOCK_GAP", "4"))        # sub-steps (5 ms) below threshold needed before a new onset counts
PROMOTE_CLEAN = E("PROMOTE_CLEAN", "0") == "1"
KNOCK_ON = KNOCK_W != 0.0 or KNOCK_FW != 0.0 or PROMOTE_CLEAN or E("KNOCK_LOG", "0") == "1"
BODY_W = 327.0                              # G1 weight in N (33.3 kg)
STAND_W = float(E("STAND_W", "0.0"))
STAND_H = float(E("STAND_H", "0.73"))       # run O, flat, plain 0.5 m/s: median 0.729 (p10 0.712, p90 0.738)
STAND_STD = float(E("STAND_STD", "0.10"))
PELVIS_PITCH_W = float(E("PELVIS_PITCH_W", "0.0"))
PELVIS_PITCH_DEG = float(E("PELVIS_PITCH_DEG", "10.0"))
WAIST_LIMIT_W = float(E("WAIST_LIMIT_W", "0.0"))
WAIST_MARGIN_DEG = float(E("WAIST_MARGIN_DEG", "5.0"))
STRAIGHT_POSE = E("STRAIGHT_POSE", "0") == "1"
CMD_MIX = float(E("CMD_MIX", "0.0"))
CMD_T = (float(E("CMD_T_MIN", "2.0")), float(E("CMD_T_MAX", "6.0")))
CMD_STOP, CMD_SPIN = float(E("CMD_STOP", "0.15")), float(E("CMD_SPIN", "0.15"))
CMD_V = (float(E("CMD_VMIN", "0.1")), float(E("CMD_VMAX", "0.8")))
YAW_W = float(E("YAW_W", "0.0"))
YAW_STD2 = float(E("YAW_STD2", "0.1"))
TRACK_STD = E("TRACK_STD", "")
TOE_GAP_W = float(E("TOE_GAP_W", "0.0"))
TOE_GAP_H = float(E("TOE_GAP_H", "0.03"))
TOE_MIN_AIR = float(E("TOE_MIN_AIR", "0.1"))   # swing must have lasted this long to count as a landing
TOE_AHEAD = 0.102 + 0.05                    # foot site -> toe tip is 0.102 m (toe at x=0.142 in the ankle frame), +5 cm


class GoalCommand(UniformVelocityCommand):
  """Velocity-shaped command that always points at a fixed goal in the world."""

  def __init__(self, cfg, env):
    super().__init__(cfg, env)
    n, d = self.num_envs, self.device
    self.goal_angle = torch.zeros(n, device=d)
    self.goal_speed = torch.full((n,), SPEED[0], device=d)
    self.goal_dist = torch.full((n,), GOAL_R, device=d)
    self.goal_dir_w = torch.zeros(n, 2, device=d)
    self.reach_ema = torch.zeros((), device=d)
    self.arrived = torch.zeros(n, dtype=torch.bool, device=d)
    self.steps = torch.zeros(n, dtype=torch.long, device=d)
    self.ema = torch.zeros(len(KEEP) + 1, device=d)   # reached share per terrain type, then all
    self.ema_limb = torch.zeros((), device=d)
    self.limb = torch.zeros(n, dtype=torch.bool, device=d)
    # v3: per limb group (left knee, right knee, left arm, right arm) current / longest contact run in steps
    names = env.scene["limb_ground"].primary_names
    self.gidx = [[i for i, b in enumerate(names) if b == "left_knee_link"],
                 [i for i, b in enumerate(names) if b == "right_knee_link"],
                 [i for i, b in enumerate(names) if b.startswith("left_") and "knee" not in b],
                 [i for i, b in enumerate(names) if b.startswith("right_") and "knee" not in b]]
    assert all(self.gidx) and sum(map(len, self.gidx)) == len(names), names
    self.run = torch.zeros(n, 4, dtype=torch.long, device=d)
    self.maxrun = torch.zeros(n, 4, dtype=torch.long, device=d)
    self.limb_steps = torch.zeros(n, dtype=torch.long, device=d)
    self.sus_steps = int(round(LIMB_SUS_S / env.step_dt))
    self.ema_x = {k: torch.zeros((), device=d) for k in (
      "limb_brief", "limb_sustained", "limb_nofall", "knee_contact", "knee_sustained", "arm_contact", "fell", "limb_time")}
    # v4: knock tracking (per group, same 4 groups as above, read from the force-history sensor)
    self.knock_stamp = -1
    if KNOCK_ON:
      kn = env.scene["knock_ground"].primary_names
      self.kidx = [[kn.index(b) for b in (names[i] for i in g)] for g in self.gidx]
      self.k_below = torch.full((n, 4), 1000, dtype=torch.long, device=d)  # sub-steps since the group was last above
      self.k_onsets = torch.zeros(n, 4, device=d)                    # onsets this step
      self.k_fmean = torch.zeros(n, 4, device=d)                     # sub-step mean force this step (N)
      self.k_count = torch.zeros(n, 4, dtype=torch.long, device=d)   # onsets this episode
      for k in ("knock_ep", "shin_knock_ep", "knocks_per_ep"):
        self.ema_x[k] = torch.zeros((), device=d)
    # v4: planner-style command mix
    self.mix = torch.zeros(n, dtype=torch.bool, device=d)
    if CMD_MIX > 0:
      self.mix_cmd = torch.zeros(n, 3, device=d)
      self.mix_kind = torch.zeros(n, dtype=torch.long, device=d)    # 0 stop, 1 spin, 2 forward straight, 3 forward + turn
      self.mix_timer = torch.zeros(n, device=d)
      self.ema_x["mix_fell"] = torch.zeros((), device=d)
      self.ema_x["mix_share"] = torch.zeros((), device=d)

  def _draw_mix(self, ids):
    """New planner-style command for env ids (body frame vx, vy=0, wz as a rate)."""
    m = len(ids)
    if m == 0:
      return
    d = self.device
    u = torch.rand(m, device=d)
    kind = torch.full((m,), 2, dtype=torch.long, device=d)
    kind[u < CMD_STOP + CMD_SPIN] = 1
    kind[u < CMD_STOP] = 0
    fwd = kind == 2
    turn = fwd & (torch.rand(m, device=d) < 0.5)
    kind[turn] = 3
    vx = torch.empty(m, device=d).uniform_(*CMD_V) * (kind >= 2)
    wz = torch.empty(m, device=d).uniform_(-1.0, 1.0) * ((kind == 1) | (kind == 3))
    self.mix_cmd[ids, 0], self.mix_cmd[ids, 1], self.mix_cmd[ids, 2] = vx, 0.0, wz
    self.mix_kind[ids] = kind
    self.mix_timer[ids] = torch.empty(m, device=d).uniform_(*CMD_T)

  def _resample_command(self, env_ids):
    r = torch.empty(len(env_ids), device=self.device)
    axis = torch.randint(0, 4, (len(env_ids),), device=self.device).float() * (math.pi / 2)
    self.goal_angle[env_ids] = axis + r.uniform_(-1.0, 1.0) * math.radians(SPREAD)
    self.steps[env_ids] = 0
    self.limb[env_ids] = False
    self.run[env_ids] = 0
    self.maxrun[env_ids] = 0
    self.limb_steps[env_ids] = 0
    self.goal_speed[env_ids] = r.uniform_(*SPEED)
    self.arrived[env_ids] = False
    if KNOCK_ON:
      self.k_below[env_ids] = 1000
      self.k_count[env_ids] = 0
    if CMD_MIX > 0:
      self.mix[env_ids] = torch.rand(len(env_ids), device=self.device) < CMD_MIX
      self._draw_mix(env_ids)

  def _update_command(self, env_ids=None):
    del env_ids
    c, s = torch.cos(self.goal_angle), torch.sin(self.goal_angle)
    k = GOAL_R / torch.maximum(c.abs(), s.abs())
    goal = self._env.scene.env_origins[:, :2] + torch.stack((c * k, s * k), dim=1)
    d = goal - self.robot.data.root_link_pos_w[:, :2]
    dist = torch.norm(d, dim=1)
    dirw = d / dist.clamp(min=1e-3).unsqueeze(1)
    self.goal_dist, self.goal_dir_w = dist, dirw
    self.arrived |= dist < ARRIVE
    self.steps += 1
    g = limb_groups(self._env, self)
    self.limb |= g.any(dim=-1)
    self.run.add_(1).mul_(g.long())
    torch.maximum(self.maxrun, self.run, out=self.maxrun)
    self.limb_steps += g.any(dim=-1).long()
    h = self.robot.data.heading_w
    herr = wrap_to_pi(torch.atan2(d[:, 1], d[:, 0]) - h)
    sp = self.goal_speed * (0.3 + 0.7 * torch.cos(herr).clamp(min=0.0)) * (dist / 0.5).clamp(max=1.0)
    vx, vy = dirw[:, 0] * sp, dirw[:, 1] * sp
    ch, sh = torch.cos(h), torch.sin(h)
    self.vel_command_b[:, 0] = ch * vx + sh * vy
    self.vel_command_b[:, 1] = -sh * vx + ch * vy
    self.vel_command_b[:, 2] = herr.clamp(-1.0, 1.0)
    self.herr = herr
    if FACE:
      self.vel_command_b[:, 0] = self.goal_speed * torch.cos(herr).clamp(min=0.0) * (dist / 0.5).clamp(max=1.0)
      self.vel_command_b[:, 1] = 0.0
    self.vel_command_b[dist < ARRIVE] = 0.0
    if KNOCK_ON:
      knock_update(self._env, self)
    if CMD_MIX > 0:
      self.mix_timer -= self._env.step_dt
      due = (self.mix & (self.mix_timer <= 0)).nonzero(as_tuple=False).flatten()
      self._draw_mix(due)
      self.vel_command_b[self.mix] = self.mix_cmd[self.mix]
    if PLANNER == 1:
      self.vel_command_b[:, 0], self.vel_command_b[:, 1], self.vel_command_b[:, 2] = PLANNER_VX, 0.0, 0.0
    elif PLANNER == 2:
      self.vel_command_b[:, 0], self.vel_command_b[:, 1] = PLANNER_VX, 0.0
      self.vel_command_b[:, 2] = herr.clamp(-1.0, 1.0)


@dataclass(kw_only=True)
class GoalCommandCfg(UniformVelocityCommandCfg):
  def build(self, env):
    return GoalCommand(self, env)


def limb_groups(env, t):
  """[B, 4] bool: left knee, right knee, left arm, right arm touches the terrain (any contact, no force threshold)."""
  f = env.scene["limb_ground"].data.found > 0
  return torch.stack([f[:, i].any(dim=-1) for i in t.gidx], dim=1)


def limb_penalty(env, command_name):
  """Number of limb groups (0-4) in terrain contact this step."""
  return limb_groups(env, env.command_manager.get_term(command_name)).float().sum(dim=1)


def knock_update(env, t):
  """Once per env step (first caller wins): knock onsets and mean force per limb group from the force history.

  force_history [B, bodies, 4 sub-steps, 3], index 0 = latest sub-step. The sensor uses reduce="maxforce"
  (strongest single contact per body); limb collision geoms have condim=1, so |force| = normal force.
  A group is "above" in a sub-step when its largest body force exceeds KNOCK_F; an onset is an "above" sub-step
  after at least KNOCK_GAP sub-steps (default 4 = 20 ms) below the threshold, so a knock that flickers
  around 50 N for a few sub-steps is counted once. KNOCK_GAP=1 = plain rising edges.
  Must run before the scene reset of the step (the reward term or the curriculum calls it first; the
  command update calls it otherwise, and nothing has been reset then).
  """
  if t.knock_stamp == env.common_step_counter:
    return
  t.knock_stamp = env.common_step_counter
  fh = torch.norm(env.scene["knock_ground"].data.force_history, dim=-1)     # [B, nb, H]
  fh = fh.flip(-1)                                                            # chronological
  g = torch.stack([fh[:, i].amax(dim=1) for i in t.kidx], dim=1)            # [B, 4, H] group max over bodies
  above = g > KNOCK_F
  ons = torch.zeros_like(t.k_count)
  for s in range(above.shape[-1]):                                          # chronological sub-steps
    a = above[..., s]
    ons += (a & (t.k_below >= KNOCK_GAP)).long()
    t.k_below = torch.where(a, torch.zeros_like(t.k_below), (t.k_below + 1).clamp(max=1000))
  t.k_onsets = ons.float()                                                   # [B, 4]
  t.k_fmean = g.mean(dim=-1)
  t.k_count += t.k_onsets.long()
  log = env.extras.get("log")
  if log is not None:
    log["Metrics/knock_onsets_per_robot_s"] = t.k_onsets.sum() / env.num_envs / env.step_dt
    log["Metrics/knock_robot_share_step"] = (t.k_onsets.sum(dim=1) > 0).float().mean()


def knock_event(env, command_name):
  """Number of new knock onsets (> KNOCK_F) this step, divided by dt so that weight = cost per knock."""
  t = env.command_manager.get_term(command_name)
  knock_update(env, t)
  return t.k_onsets.sum(dim=1) / env.step_dt


def knock_force(env, command_name):
  """Sum over limb groups of clip(sub-step mean force / body weight, 0, 3), divided by dt (weight = cost per step)."""
  t = env.command_manager.get_term(command_name)
  knock_update(env, t)
  return (t.k_fmean / BODY_W).clamp(0.0, 3.0).sum(dim=1) / env.step_dt


def _feet_sites(env):
  robot = env.scene["robot"]
  if not hasattr(env, "_v4_feet"):
    env._v4_feet = [robot.site_names.index(s) for s in ("left_foot", "right_foot")]
  return env._v4_feet


def pelvis_height_feet(env):
  """Pelvis height above the stance feet: pelvis z - mean z of the foot sites in contact (else the lower foot).

  The foot sites sit 0.037 m below the ankle-roll frame, about at the sole, so h is about the pelvis height
  above the ground the robot stands on.
  """
  robot = env.scene["robot"]
  fz = robot.data.site_pos_w[:, _feet_sites(env), 2]
  c = (env.scene["feet_ground_contact"].data.found > 0).float()
  stance = torch.where(c.sum(dim=1) > 0, (fz * c).sum(dim=1) / c.sum(dim=1).clamp(min=1), fz.amin(dim=1))
  return robot.data.root_link_pos_w[:, 2] - stance


def stand_tall(env):
  h = pelvis_height_feet(env)
  env.extras["log"]["Metrics/pelvis_h_mean"] = h.mean()
  return torch.exp(-((STAND_H - h).clamp(min=0.0) / STAND_STD) ** 2)


def pelvis_pitch(env):
  """Signed pelvis pitch (rad), positive = nose down / forward lean."""
  g = env.scene["robot"].data.projected_gravity_b
  return torch.atan2(g[:, 0], -g[:, 2])


def pelvis_pitch_pen(env):
  p = pelvis_pitch(env)
  env.extras["log"]["Metrics/pelvis_pitch_deg_mean"] = torch.rad2deg(p).mean()
  return (p.abs() - math.radians(PELVIS_PITCH_DEG)).clamp(min=0.0)


def waist_limit_pen(env):
  robot = env.scene["robot"]
  if not hasattr(env, "_v4_waist"):
    env._v4_waist = robot.joint_names.index("waist_pitch_joint")
  j = env._v4_waist
  q = robot.data.joint_pos[:, j]
  lim = robot.data.joint_pos_limits[:, j]                                  # [B, 2] hard limits
  dist = torch.minimum(q - lim[:, 0], lim[:, 1] - q)
  m = math.radians(WAIST_MARGIN_DEG)
  out = ((m - dist) / m).clamp(0.0, 1.0)
  env.extras["log"]["Metrics/waist_near_limit_share"] = (out > 0).float().mean()
  return out


def yaw_rate_track(env, command_name):
  """exp(-(wz_cmd - wz)^2 / YAW_STD2) with wz the yaw rate about the world vertical (no roll/pitch rates)."""
  cmd = env.command_manager.get_command(command_name)
  wz = env.scene["robot"].data.root_link_ang_vel_w[:, 2]
  return torch.exp(-(cmd[:, 2] - wz) ** 2 / YAW_STD2)


class toe_gap:
  """Once per landing: ground 5 cm ahead of the toe higher than TOE_GAP_H above the sole at touchdown.

  The ray sensor is sensed after the reward step, so a landing found at step k is judged with the ray data of
  the end of step k, read at step k+1 (20 ms later, correct geometry). Returns count/dt (weight = cost per landing).
  """

  def __init__(self, cfg, env):
    self.pending = torch.zeros(env.num_envs, 2, dtype=torch.bool, device=env.device)

  def __call__(self, env):
    rs = env.scene["toe_probe"].data
    gz = rs.hit_pos_w[:, :, 2]                                               # [B, 2] ground height ahead of toe
    hit = rs.distances >= 0
    sz = env.scene["robot"].data.site_pos_w[:, _feet_sites(env), 2]
    bad = self.pending & hit & (gz - sz > TOE_GAP_H)
    n_land = self.pending.sum()
    env.extras["log"]["Metrics/toe_gap_bad_share"] = bad.sum() / n_land.clamp(min=1)
    fs = env.scene["feet_ground_contact"]
    # a landing = first contact after at least TOE_MIN_AIR s in the air (contact flicker in stance is not a landing)
    self.pending = fs.compute_first_contact(dt=env.step_dt) & (fs.data.last_air_time > TOE_MIN_AIR)
    return bad.float().sum(dim=1) / env.step_dt

  def reset(self, env_ids):
    self.pending[env_ids] = False


class straight_posture:
  """mjlab variable_posture with a straighter-leg reference pose (only the reference; spawn/actions unchanged)."""

  def __init__(self, cfg, env):
    from mjlab.tasks.velocity.mdp.rewards import variable_posture
    self.inner = variable_posture(cfg, env)
    robot = env.scene["robot"]
    ref = self.inner.default_joint_pos.clone()
    for pat, v in ((r".*_hip_pitch_joint", -0.1), (r".*_knee_joint", 0.3), (r".*_ankle_pitch_joint", -0.2)):
      ids, _ = robot.find_joints(pat)
      ref[:, ids] = v
    self.inner.default_joint_pos = ref
    print("STRAIGHT_POSE reference", {n: round(float(ref[0, i]), 3) for i, n in enumerate(robot.joint_names)
                                      if any(k in n for k in ("hip_pitch", "knee", "ankle_pitch"))}, flush=True)

  def __call__(self, env, **kw):
    return self.inner(env, **kw)

  def reset(self, env_ids):
    pass


def knee_contact_term(env, command_name):
  """Knee (shin) ground contact longer than LIMB_TERM_S, after LIMB_TERM_IT iterations, on levels >= LIMB_TERM_LEVEL.

  Reads the run counters the command updated at the end of the previous step (20 ms lag).
  """
  t = env.command_manager.get_term(command_name)
  if env.common_step_counter < LIMB_TERM_IT * RL.num_steps_per_env:
    return torch.zeros(env.num_envs, dtype=torch.bool, device=env.device)
  need = max(1, int(round(LIMB_TERM_S / env.step_dt)) + (1 if LIMB_TERM_S > 0 else 0))
  hit = t.run[:, :2].amax(dim=1) >= need
  lv = getattr(env.scene.terrain, "terrain_levels", None)
  if LIMB_TERM_LEVEL > 0 and lv is not None:
    hit &= lv >= LIMB_TERM_LEVEL
  return hit


def goal_progress(env, command_name):
  """Speed toward the goal in the world frame (m/s), capped at the asked speed."""
  t = env.command_manager.get_term(command_name)
  v = env.scene["robot"].data.root_link_lin_vel_w[:, :2]
  p = torch.sum(v * t.goal_dir_w, dim=1)
  out = torch.minimum(p, t.goal_speed).clamp(min=-0.5) * (t.goal_dist > ARRIVE)
  if FACE and hasattr(t, "herr"):
    out = torch.where(out > 0, out * torch.cos(t.herr).clamp(min=0.0), out)
  if CMD_MIX > 0:
    out = out * ~t.mix      # planner-command robots are paid by tracking only
  return out


def goal_reached(env, command_name):
  t = env.command_manager.get_term(command_name)
  out = (t.goal_dist < ARRIVE).float()
  if CMD_MIX > 0:
    out = out * ~t.mix
  return out


def _kern(e, s):
  return 1.0 / (1.0 + (e / s) ** 2)


def goal_pos(env, command_name):
  """Position reward, only once arrived or in the final seconds of the episode."""
  t = env.command_manager.get_term(command_name)
  late = env.episode_length_buf >= env.max_episode_length - int(FINAL_S / env.step_dt)
  gate = (t.arrived | late).float()
  return gate * (W_B * _kern(t.goal_dist, 2.5) + W_S * _kern(t.goal_dist, 0.25))


def goal_still(env, command_name):
  """Standing still at the goal."""
  t = env.command_manager.get_term(command_name)
  v = torch.norm(env.scene["robot"].data.root_link_lin_vel_w[:, :2], dim=1)
  return (t.goal_dist < ARRIVE).float() * _kern(v, 0.2)


def fail(env):
  return env.termination_manager.terminated.float()


def terrain_levels_goal(env, env_ids, command_name):
  """Up a level: ended standing within ARRIVE of the goal. Down: covered less than half the way.

  Episodes cut short by the random start length (no fall, less than 90 % of the time) are not counted.
  """
  terrain = env.scene.terrain
  t = env.command_manager.get_term(command_name)
  if KNOCK_ON:
    knock_update(env, t)     # before the scene reset of this step
  dist = t.goal_dist[env_ids]
  fell = env.termination_manager.terminated[env_ids]
  full = t.steps[env_ids] >= int(0.9 * env.max_episode_length)
  counted = fell | full
  mix = t.mix[env_ids]       # v4: planner-command episodes never promote; they demote only on a fall
  move_up = (dist < ARRIVE) & ~fell & full & ~mix
  if PROMOTE_CLEAN:
    move_up &= t.k_count[env_ids, :2].sum(dim=1) == 0
  move_down = torch.where(mix, fell, (dist > 0.5 * GOAL_R) & counted & ~move_up)
  goal_ep = counted & ~mix
  if env.common_step_counter == 0:
    move_up, move_down = torch.zeros_like(move_up), torch.zeros_like(move_down)
  elif counted.any():
    types = terrain.terrain_types[env_ids]
    if goal_ep.any():
      for i in range(len(KEEP)):
        m = goal_ep & (types == i)
        if m.any():
          t.ema[i] = 0.95 * t.ema[i] + 0.05 * move_up[m].float().mean()
      t.ema[-1] = 0.95 * t.ema[-1] + 0.05 * move_up[goal_ep].float().mean()
    t.ema_limb = 0.95 * t.ema_limb + 0.05 * t.limb[env_ids][counted].float().mean()
    c = env_ids[counted]
    sus = (t.maxrun[c] > t.sus_steps)
    fl = fell[counted]
    x = {"limb_brief": t.limb[c] & ~sus.any(dim=1), "limb_sustained": sus.any(dim=1),
         "knee_contact": (t.maxrun[c, :2] > 0).any(dim=1), "knee_sustained": sus[:, :2].any(dim=1),
         "arm_contact": (t.maxrun[c, 2:] > 0).any(dim=1), "fell": fl,
         "limb_time": t.limb_steps[c].float() / t.steps[c].clamp(min=1).float()}
    if (~fl).any():
      x["limb_nofall"] = t.limb[c][~fl]
    if KNOCK_ON:
      kc = t.k_count[c]
      x["knock_ep"] = kc.sum(dim=1) > 0
      x["shin_knock_ep"] = kc[:, :2].sum(dim=1) > 0
      x["knocks_per_ep"] = kc.sum(dim=1).float()
    if CMD_MIX > 0:
      x["mix_share"] = mix[counted]
      if mix[counted].any():
        x["mix_fell"] = fl[mix[counted]]
    for k, v in x.items():
      t.ema_x[k] = 0.95 * t.ema_x[k] + 0.05 * v.float().mean()
  terrain.update_env_origins(env_ids, move_up, move_down)
  levels = terrain.terrain_levels.float()
  out = {"mean": levels.mean(), "max": levels.max(), "reached_goal": t.ema[-1], "limb_contact": t.ema_limb}
  out.update(t.ema_x)
  for i, name in enumerate(KEEP):
    m = terrain.terrain_types == i
    if m.any():
      out[name] = levels[m].mean()
    out["reached_" + name] = t.ema[i]
  return out


class TwoCriticPPO(PPO):
  """PPO with a second value network that only judges the goal rewards.

  Critic 1 learns the value of the walking-style rewards, critic 2 the value of
  goal progress and arrival. Each gives its own advantage, both are normalised
  and then added, so the rare goal signal is not drowned by the dense terms.
  """

  @staticmethod
  def construct_algorithm(obs, env, cfg, device):
    alg = PPO.construct_algorithm(obs, env, cfg, device)
    assert not alg.normalize_advantage_per_mini_batch
    rm = env.unwrapped.reward_manager
    alg._rm = rm
    alg._gidx = [rm.active_terms.index(n) for n in GOAL_TERMS]
    alg._gscale = env.unwrapped.step_dt if rm._scale_by_dt else 1.0
    alg.gamma, alg.gamma2 = G_STAB, G_NAV
    alg.critic2 = copy.deepcopy(alg._raw_critic).to(device)
    alg.opt2 = torch.optim.Adam(alg.critic2.parameters(), lr=1.0e-3)
    alg.r2 = torch.zeros_like(alg.storage.rewards)
    alg.v2 = torch.zeros_like(alg.storage.rewards)
    alg.ret2 = torch.zeros_like(alg.storage.rewards)
    print("TWOCRITIC goal terms", alg._gidx, "weights", (C_W1, C_W2), "gamma stab/nav", (G_STAB, G_NAV), flush=True)
    return alg

  def act(self, obs):
    self._v2now = self.critic2(obs).detach()
    return super().act(obs)

  def process_env_step(self, obs, rewards, dones, extras):
    r2 = (self._rm._step_reward[:, self._gidx].sum(dim=1) * self._gscale).to(self.device)
    step = self.storage.step
    r2b = r2
    if "time_outs" in extras:
      r2b = r2 + self.gamma2 * self._v2now.squeeze(1) * extras["time_outs"].to(self.device)
    self.r2[step] = r2b.view(-1, 1)
    self.v2[step] = self._v2now
    self.critic2.update_normalization(obs)
    super().process_env_step(obs, rewards - r2, dones, extras)

  def compute_returns(self, obs):
    super().compute_returns(obs)
    st = self.storage
    last = self.critic2(obs).detach()
    adv = 0
    T = st.num_transitions_per_env
    for step in reversed(range(T)):
      nv = last if step == T - 1 else self.v2[step + 1]
      nt = 1.0 - st.dones[step].float()
      delta = self.r2[step] + nt * self.gamma2 * nv - self.v2[step]
      adv = delta + nt * self.gamma2 * self.lam * adv
      self.ret2[step] = adv + self.v2[step]
    a2 = self.ret2 - self.v2
    a2 = (a2 - a2.mean()) / (a2.std() + 1e-8)
    st.advantages = C_W1 * st.advantages + C_W2 * a2

  def update(self):
    obs = self.storage.observations.flatten(0, 1)
    tgt = self.ret2.flatten(0, 1)
    out = super().update()
    self.critic2.train()
    n = tgt.shape[0]
    tot, k = 0.0, 0
    for _ in range(self.num_learning_epochs):
      for idx in torch.randperm(n, device=self.device).chunk(self.num_mini_batches):
        loss = (self.critic2(obs[idx]) - tgt[idx]).pow(2).mean()
        self.opt2.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.critic2.parameters(), self.max_grad_norm)
        self.opt2.step()
        tot, k = tot + loss.item(), k + 1
    out["value_goal"] = tot / k
    return out


@dataclass
class _OnePoint:
  """Ray pattern: one vertical ray per frame, from 0.5 m above the point TOE_AHEAD in front of the foot site."""

  def generate_rays(self, mj_model, device):
    del mj_model
    return (torch.tensor([[TOE_AHEAD, 0.0, 0.5]], device=device),
            torch.tensor([[0.0, 0.0, -1.0]], device=device))


def make(play=False):
  cfg = unitree_g1_rough_env_cfg(play=play)
  gen = cfg.scene.terrain.terrain_generator
  subs = {k: copy.deepcopy(gen.sub_terrains[k]) for k in KEEP}
  for k in [k for k in KEEP if "stairs" in k]:
    subs[k].step_height_range = (HMIN, HMAX)
  for v in subs.values():
    v.proportion = 1.0 / len(subs)
  gen.sub_terrains = subs
  cfg.scene.terrain.max_init_terrain_level = INIT
  cfg.episode_length_s = EP_S
  if NO_PUSH:
    cfg.events.pop("push_robot", None)
  ground = ContactMatch(mode="body", pattern="terrain")
  cfg.scene.sensors = (cfg.scene.sensors or ()) + tuple(
    ContactSensorCfg(name=nm, primary=ContactMatch(mode="body", pattern=pat, entity="robot"),
                     secondary=ground, fields=("found", "force"), reduce="netforce", num_slots=1)
    for nm, pat in (("torso_ground", TORSO), ("limb_ground", LIMBS)))
  if KNOCK_ON:   # v4: same bodies as limb_ground, strongest contact per body, force kept for all 4 sub-steps
    cfg.scene.sensors = cfg.scene.sensors + (
      ContactSensorCfg(name="knock_ground", primary=ContactMatch(mode="body", pattern=LIMBS, entity="robot"),
                       secondary=ground, fields=("found", "force"), reduce="maxforce", num_slots=1,
                       history_length=cfg.decimation),)
  if TOE_GAP_W != 0.0:   # v4: one down ray per foot, starting 0.5 m above a point 5 cm ahead of the toe
    from mjlab.sensor import ObjRef, RayCastSensorCfg
    cfg.scene.sensors = cfg.scene.sensors + (
      RayCastSensorCfg(name="toe_probe", frame=tuple(ObjRef(type="site", name=s_, entity="robot")
                                                     for s_ in ("left_foot", "right_foot")),
                       ray_alignment="yaw", pattern=_OnePoint(), max_distance=1.5, exclude_parent_body=True,
                       include_geom_groups=(0,), debug_vis=False),)
  Term = type(cfg.terminations["fell_over"])
  cfg.terminations["torso_contact"] = Term(func=illegal_contact, params={"sensor_name": "torso_ground"})
  n = cfg.observations["actor"].terms["height_scan"].noise
  n.n_min, n.n_max = -NOISE, NOISE

  old = cfg.commands["twist"]
  cfg.commands["twist"] = GoalCommandCfg(
    entity_name=old.entity_name, resampling_time_range=(1.0e6, 1.0e6),
    heading_command=False, debug_vis=old.debug_vis, viz=old.viz,
    ranges=UniformVelocityCommandCfg.Ranges(
      lin_vel_x=(-SPEED[1], SPEED[1]), lin_vel_y=(-SPEED[1], SPEED[1]), ang_vel_z=(-1.0, 1.0)))

  Rew = type(cfg.rewards["track_linear_velocity"])
  cfg.rewards["track_linear_velocity"].weight = W_TRACK
  cfg.rewards["track_angular_velocity"].weight = W_TRACK
  cfg.rewards["goal_progress"] = Rew(func=goal_progress, weight=W_PROG, params={"command_name": "twist"})
  cfg.rewards["goal_reached"] = Rew(func=goal_reached, weight=W_REACH, params={"command_name": "twist"})
  if MODE == "progress":
    cfg.rewards["fail"] = Rew(func=fail, weight=W_FAIL, params={})
  if LIMB_W != 0.0:
    cfg.rewards["limb_contact"] = Rew(func=limb_penalty, weight=LIMB_W, params={"command_name": "twist"})
  if LIMB_TERM:
    cfg.terminations["knee_contact"] = Term(func=knee_contact_term, params={"command_name": "twist"})
  # ---- v4 terms ----
  P = {"command_name": "twist"}
  if KNOCK_W != 0.0:
    cfg.rewards["knock"] = Rew(func=knock_event, weight=KNOCK_W, params=P)
  if KNOCK_FW != 0.0:
    cfg.rewards["knock_force"] = Rew(func=knock_force, weight=KNOCK_FW, params=P)
  if STAND_W != 0.0:
    cfg.rewards["stand_tall"] = Rew(func=stand_tall, weight=STAND_W, params={})
  if PELVIS_PITCH_W != 0.0:
    cfg.rewards["pelvis_pitch"] = Rew(func=pelvis_pitch_pen, weight=PELVIS_PITCH_W, params={})
  if WAIST_LIMIT_W != 0.0:
    cfg.rewards["waist_limit"] = Rew(func=waist_limit_pen, weight=WAIST_LIMIT_W, params={})
  if STRAIGHT_POSE:
    cfg.rewards["pose"].func = straight_posture
  if YAW_W != 0.0:
    cfg.rewards["track_yaw_rate"] = Rew(func=yaw_rate_track, weight=YAW_W, params=P)
  if TRACK_STD:
    cfg.rewards["track_linear_velocity"].params["std"] = float(TRACK_STD)
  if TOE_GAP_W != 0.0:
    cfg.rewards["toe_gap"] = Rew(func=toe_gap, weight=TOE_GAP_W, params={})
  if MODE == "long":
    for k in ("track_linear_velocity", "track_angular_velocity", "goal_progress", "goal_reached"):
      cfg.rewards[k].weight = 0.0
    cfg.rewards["goal_pos"] = Rew(func=goal_pos, weight=1.0, params={"command_name": "twist"})
    cfg.rewards["goal_still"] = Rew(func=goal_still, weight=W_STILL, params={"command_name": "twist"})
    cfg.rewards["fail"] = Rew(func=fail, weight=W_FAIL, params={})          # navigation channel
    cfg.rewards["fail_stab"] = Rew(func=fail, weight=W_FAIL, params={})     # same event, stability channel

  if "terrain_levels" in cfg.curriculum:
    Cur = type(cfg.curriculum["terrain_levels"])
    cfg.curriculum = {"terrain_levels": Cur(func=terrain_levels_goal, params={"command_name": "twist"})}
  if not play:
    print("GOALCFG reward", MODE, "steps", (HMIN, HMAX), "goal_r", GOAL_R, "arrive", ARRIVE, "speed", SPEED,
          "weights prog/reach/track/fail", (W_PROG, W_REACH, W_TRACK, W_FAIL), "noise", NOISE, "init", INIT,
          "ep_s", EP_S, "no_push", NO_PUSH, "spread_deg", SPREAD, "two_critics", TWO, "gamma", (G_STAB, G_NAV),
          "terrains", KEEP, "face", FACE, "limb_w", LIMB_W, "limb_term", LIMB_TERM, "limb_term_s/it/level",
          (LIMB_TERM_S, LIMB_TERM_IT, LIMB_TERM_LEVEL), "limb_sus_s", LIMB_SUS_S,
          "| v4 knock_w/f/fw/gap/on", (KNOCK_W, KNOCK_F, KNOCK_FW, KNOCK_GAP, KNOCK_ON), "promote_clean", PROMOTE_CLEAN,
          "stand_w/h/std", (STAND_W, STAND_H, STAND_STD), "pelvis_pitch_w/deg", (PELVIS_PITCH_W, PELVIS_PITCH_DEG),
          "waist_limit_w/margin_deg", (WAIST_LIMIT_W, WAIST_MARGIN_DEG), "straight_pose", STRAIGHT_POSE,
          "cmd_mix/t/stop/spin/v", (CMD_MIX, CMD_T, CMD_STOP, CMD_SPIN, CMD_V), "yaw_w/std2", (YAW_W, YAW_STD2),
          "track_std", TRACK_STD or "stock", "toe_gap_w/h", (TOE_GAP_W, TOE_GAP_H), flush=True)
  return cfg


RL = unitree_g1_ppo_runner_cfg()
if TWO:
  RL.algorithm.class_name = f"{__name__}:TwoCriticPPO"
register_mjlab_task(task_id="G1-Stairs-Goal", env_cfg=make(), play_env_cfg=make(play=True),
                    rl_cfg=RL, runner_cls=VelocityOnPolicyRunner)

def run_eval():
  """One fixed cell: EVAL=1 CKPT=... KEEP=<one terrain> STAIR_HMIN=h STAIR_HMAX=h [PLANNER=1].

  Every robot runs one episode (16 s), deterministic actions, no pushes, no curriculum.
  climbed = latched the first time all hold: pelvis height change >= (N-0.5)*h, both feet
  further than 3.0 m from the tile centre (square distance), no torso/pelvis ground contact,
  tilt < 20 deg. climbed_clean additionally asks for no knee/wrist/elbow ground contact so far.
  """
  from dataclasses import asdict
  from mjlab.envs import ManagerBasedRlEnv
  from mjlab.rl import RslRlVecEnvWrapper
  dev = "cuda:0" if torch.cuda.is_available() else "cpu"
  global CMD_MIX
  CMD_MIX = 0.0   # v4: eval always uses the goal / PLANNER command
  n = int(E("EVAL_N", "1024"))
  torch.manual_seed(int(E("EVAL_SEED", "1")))
  cfg = make()
  cfg.scene.num_envs = n
  cfg.curriculum = {}
  cfg.events.pop("push_robot", None)
  cfg.terminations.pop("knee_contact", None)   # v3: eval keeps the v2 termination set
  env = ManagerBasedRlEnv(cfg=cfg, device=dev)
  wenv = RslRlVecEnvWrapper(env, clip_actions=RL.clip_actions)
  runner = VelocityOnPolicyRunner(wenv, asdict(RL), device=dev)
  runner.load(E("CKPT"), load_cfg={"actor": True}, strict=True, map_location=dev)
  policy = runner.get_inference_policy(device=dev)
  robot = env.scene["robot"]
  t = env.command_manager.get_term("twist")
  feet = [robot.body_names.index(b) for b in ("left_ankle_roll_link", "right_ankle_roll_link")]
  gen = cfg.scene.terrain.terrain_generator
  sub = gen.sub_terrains[KEEP[0]]
  h = HMAX if "stairs" in KEEP[0] else 0.0
  nris = int((gen.size[0] - 2 * sub.border_width - sub.platform_width) / (2 * sub.step_width)) + 1 if h else 0
  obs = wenv.get_observations()
  org = env.scene.env_origins.clone()
  z0 = robot.data.root_link_pos_w[:, 2].clone()
  xy0 = robot.data.root_link_pos_w[:, :2].clone()
  travel = torch.zeros(n, device=dev)
  cmd_sum, cmd_n = torch.zeros(3, device=dev), 0
  herr_sum, herr_n = torch.zeros((), device=dev), torch.zeros((), device=dev)
  B = lambda: torch.zeros(n, dtype=torch.bool, device=dev)
  active, climbed, clean, limb, torso, fell, arr_end = ~B(), B(), B(), B(), B(), B(), B()
  knee, arm, clean_sus = B(), B(), B()
  run, maxrun = torch.zeros(n, 4, dtype=torch.long, device=dev), torch.zeros(n, 4, dtype=torch.long, device=dev)
  sus_steps = int(round(LIMB_SUS_S / env.step_dt))
  dz_end, dist_end, tilt_max = torch.zeros(n, device=dev), torch.zeros(n, device=dev), torch.zeros(n, device=dev)
  T = int(env.max_episode_length)
  with torch.inference_mode():
    for step_i in range(T):
      obs, _, dones, extras = wenv.step(policy(obs))
      done = dones.bool()
      term = env.termination_manager.terminated
      fell |= active & done & term
      active &= ~done
      a = active
      p = robot.data.root_link_pos_w
      dz = p[:, 2] - z0
      fp = robot.data.body_link_pos_w[:, feet, :2] - org[:, None, :2]
      feet_out = (fp.abs().amax(dim=-1) > 3.0).all(dim=-1)
      tilt = torch.rad2deg(torch.acos((-robot.data.projected_gravity_b[:, 2]).clamp(-1, 1)))
      torso |= a & torch.any(env.scene["torso_ground"].data.found > 0, dim=-1)
      lg = limb_groups(env, t) & a[:, None]
      limb |= lg.any(dim=-1)
      knee |= lg[:, :2].any(dim=-1)
      arm |= lg[:, 2:].any(dim=-1)
      run = (run + 1) * lg.long()
      maxrun = torch.maximum(maxrun, run)
      sus_now = (maxrun > sus_steps).any(dim=-1)
      ok = a & (dz.abs() >= (nris - 0.5) * h) & feet_out & ~torso & (tilt < 20.0) if h else B()
      climbed |= ok
      clean |= ok & ~limb
      clean_sus |= ok & ~sus_now
      dz_end[a], dist_end[a] = dz[a], t.goal_dist[a]
      travel[a] = torch.norm(p[a, :2] - xy0[a], dim=1)
      hh0 = robot.data.heading_w
      he0 = torch.atan2(t.goal_dir_w[:, 1], t.goal_dir_w[:, 0]) - hh0
      he0 = torch.atan2(torch.sin(he0), torch.cos(he0)).abs()
      mv0 = a & (t.goal_dist > ARRIVE) & (step_i >= 50)
      if mv0.any(): herr_sum += he0[mv0].sum(); herr_n += mv0.sum()
      if E("EVAL_TRACE", "0") == "1" and a.any():
        hh = robot.data.heading_w
        vw = robot.data.root_link_lin_vel_w[:, :2]
        vf = torch.cos(hh) * vw[:, 0] + torch.sin(hh) * vw[:, 1]
        vl = -torch.sin(hh) * vw[:, 0] + torch.cos(hh) * vw[:, 1]
        he = torch.atan2(t.goal_dir_w[:, 1], t.goal_dir_w[:, 0]) - hh
        he = torch.atan2(torch.sin(he), torch.cos(he))
        vg = (vw * t.goal_dir_w).sum(dim=1)
        c = t.command
        mv = a & (t.goal_dist > ARRIVE)
        row = torch.stack([c[:, 0], c[:, 1], c[:, 2], he.abs(), he, vf, vl, robot.data.root_link_ang_vel_w[:, 2], vg, t.goal_dist], dim=1)
        if not hasattr(run_eval, "_tr"): run_eval._tr = []
        run_eval._tr.append(torch.cat([row[mv].mean(dim=0) if mv.any() else torch.zeros(10, device=dev), mv.float().mean()[None]]).cpu())
      cmd_sum += t.command[a].abs().mean(dim=0) if a.any() else 0; cmd_n += 1
      tilt_max[a] = torch.maximum(tilt_max[a], tilt[a])
      arr_end[a] = t.goal_dist[a] < ARRIVE
      if not active.any():
        break
  arrived = arr_end & ~fell

  def wil(k):
    p, z = k / n, 1.96
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)

  r = lambda x: round(float(x), 3)
  if hasattr(run_eval, "_tr"):
    tr = torch.stack(run_eval._tr); k = int(round(0.5 / env.step_dt))
    print("TRACE t cmd_vx cmd_vy cmd_wz |herr| herr v_fwd v_lat yawrate v_to_goal dist share_still_walking")
    for i in range(0, len(tr), k):
      print("TRACE %.1f " % (i * env.step_dt) + " ".join("%.2f" % x for x in tr[i:i + k].mean(dim=0)), flush=True)
  res = {"ckpt": os.path.basename(E("CKPT")), "terrain": KEEP[0], "h": h, "planner": bool(PLANNER), "planner_mode": PLANNER, "planner_vx": PLANNER_VX, "speed": SPEED, "n": n, "risers": nris,
         "arrived_standing": r(arrived.float().mean()), "climbed": r(climbed.float().mean()),
         "climbed_wilson_low": r(wil(int(climbed.sum()))), "climbed_no_limb_contact": r(clean.float().mean()),
         "fell": r(fell.float().mean()), "limb_contact": r(limb.float().mean()),
         "limb_sustained": r((maxrun > sus_steps).any(dim=-1).float().mean()), "knee_contact": r(knee.float().mean()),
         "arm_contact": r(arm.float().mean()), "limb_contact_nofall": r(limb[~fell].float().mean()) if (~fell).any() else None,
         "climbed_no_sustained_limb": r(clean_sus.float().mean()),
         "median_dz_end": r(dz_end.median()), "median_dz_arrived": r(dz_end[arrived].median()) if arrived.any() else None,
         "mean_goal_dist_end": r(dist_end.mean()), "median_travel_end": r(travel.median()), "mean_abs_heading_err_deg": r(torch.rad2deg(herr_sum / herr_n.clamp(min=1))), "mean_abs_cmd": [r(x) for x in cmd_sum / max(cmd_n, 1)], "max_tilt_median": r(tilt_max.median())}
  print("EVALRESULT", json.dumps(res), flush=True)


if __name__ == "__main__":
  if E("EVAL", "0") == "1":
    run_eval()
  else:
    from mjlab.scripts.train import main
    main()
