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
  return out


def goal_reached(env, command_name):
  t = env.command_manager.get_term(command_name)
  return (t.goal_dist < ARRIVE).float()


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
  dist = t.goal_dist[env_ids]
  fell = env.termination_manager.terminated[env_ids]
  full = t.steps[env_ids] >= int(0.9 * env.max_episode_length)
  counted = fell | full
  move_up = (dist < ARRIVE) & ~fell & full
  move_down = (dist > 0.5 * GOAL_R) & counted & ~move_up
  if env.common_step_counter == 0:
    move_up, move_down = torch.zeros_like(move_up), torch.zeros_like(move_down)
  elif counted.any():
    types = terrain.terrain_types[env_ids]
    for i in range(len(KEEP)):
      m = counted & (types == i)
      if m.any():
        t.ema[i] = 0.95 * t.ema[i] + 0.05 * move_up[m].float().mean()
    t.ema[-1] = 0.95 * t.ema[-1] + 0.05 * move_up[counted].float().mean()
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
          (LIMB_TERM_S, LIMB_TERM_IT, LIMB_TERM_LEVEL), "limb_sus_s", LIMB_SUS_S, flush=True)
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
