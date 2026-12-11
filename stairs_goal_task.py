"""G1 stair task with a goal-reaching reward (mjlab 1.6.1).

Each episode the robot gets a goal on the far side of the stair flight
(3.5 m from the tile centre, random direction). The command it observes points
at that goal (body frame: vx, vy, turn rate). Reward: world-frame progress
toward the goal plus a bonus for standing at it. The terrain level goes up only
when the robot arrived, and down when it covered less than half the way.

TWO_CRITICS=1 adds a second value network for the goal rewards.

Run: python stairs_goal_task.py G1-Stairs-Goal --env.scene.num-envs 2048 ...
"""
import copy, math, os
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

E = os.environ.get
HMIN, HMAX = float(E("STAIR_HMIN", "0.02")), float(E("STAIR_HMAX", "0.22"))
NOISE = float(E("SCAN_NOISE", "0.02"))
INIT = int(E("INIT_LEVEL", "1"))
GOAL_R = float(E("GOAL_R", "3.5"))        # goal on a square ring this far from the tile centre
ARRIVE = float(E("ARRIVE", "0.4"))        # counts as arrived inside this distance
SPEED = (float(E("SPEED_MIN", "0.5")), float(E("SPEED_MAX", "1.0")))
W_PROG, W_REACH, W_TRACK = float(E("W_PROG", "2.0")), float(E("W_REACH", "3.0")), float(E("W_TRACK", "1.0"))
TWO = E("TWO_CRITICS", "0") == "1"
C_W1, C_W2 = float(E("C_W1", "1.0")), float(E("C_W2", "1.0"))
KEEP = ("flat", "pyramid_stairs", "pyramid_stairs_inv")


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

  def _resample_command(self, env_ids):
    r = torch.empty(len(env_ids), device=self.device)
    self.goal_angle[env_ids] = r.uniform_(-math.pi, math.pi)
    self.goal_speed[env_ids] = r.uniform_(*SPEED)

  def _update_command(self, env_ids=None):
    del env_ids
    c, s = torch.cos(self.goal_angle), torch.sin(self.goal_angle)
    k = GOAL_R / torch.maximum(c.abs(), s.abs())
    goal = self._env.scene.env_origins[:, :2] + torch.stack((c * k, s * k), dim=1)
    d = goal - self.robot.data.root_link_pos_w[:, :2]
    dist = torch.norm(d, dim=1)
    dirw = d / dist.clamp(min=1e-3).unsqueeze(1)
    self.goal_dist, self.goal_dir_w = dist, dirw
    h = self.robot.data.heading_w
    herr = wrap_to_pi(torch.atan2(d[:, 1], d[:, 0]) - h)
    sp = self.goal_speed * (0.3 + 0.7 * torch.cos(herr).clamp(min=0.0)) * (dist / 0.5).clamp(max=1.0)
    vx, vy = dirw[:, 0] * sp, dirw[:, 1] * sp
    ch, sh = torch.cos(h), torch.sin(h)
    self.vel_command_b[:, 0] = ch * vx + sh * vy
    self.vel_command_b[:, 1] = -sh * vx + ch * vy
    self.vel_command_b[:, 2] = herr.clamp(-1.0, 1.0)
    self.vel_command_b[dist < ARRIVE] = 0.0


@dataclass(kw_only=True)
class GoalCommandCfg(UniformVelocityCommandCfg):
  def build(self, env):
    return GoalCommand(self, env)


def goal_progress(env, command_name):
  """Speed toward the goal in the world frame (m/s), capped at the asked speed."""
  t = env.command_manager.get_term(command_name)
  v = env.scene["robot"].data.root_link_lin_vel_w[:, :2]
  p = torch.sum(v * t.goal_dir_w, dim=1)
  return torch.minimum(p, t.goal_speed).clamp(min=-0.5) * (t.goal_dist > ARRIVE)


def goal_reached(env, command_name):
  t = env.command_manager.get_term(command_name)
  return (t.goal_dist < ARRIVE).float()


def terrain_levels_goal(env, env_ids, command_name):
  terrain = env.scene.terrain
  t = env.command_manager.get_term(command_name)
  dist = t.goal_dist[env_ids]
  move_up = dist < 0.5
  move_down = (dist > 0.5 * GOAL_R) & ~move_up
  if env.common_step_counter == 0:
    move_up, move_down = torch.zeros_like(move_up), torch.zeros_like(move_down)
  elif len(env_ids) > 0:
    t.reach_ema = 0.98 * t.reach_ema + 0.02 * move_up.float().mean()
  terrain.update_env_origins(env_ids, move_up, move_down)
  levels = terrain.terrain_levels.float()
  out = {"mean": levels.mean(), "max": levels.max(), "reached_goal": t.reach_ema}
  names = list(terrain.cfg.terrain_generator.sub_terrains.keys())
  if terrain.terrain_origins is not None and terrain.terrain_origins.shape[1] == len(names):
    for i, name in enumerate(names):
      m = terrain.terrain_types == i
      if m.any():
        out[name] = levels[m].mean()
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
    alg._gidx = [rm.active_terms.index(n) for n in ("goal_progress", "goal_reached")]
    alg._gscale = env.unwrapped.step_dt if rm._scale_by_dt else 1.0
    alg.critic2 = copy.deepcopy(alg._raw_critic).to(device)
    alg.opt2 = torch.optim.Adam(alg.critic2.parameters(), lr=1.0e-3)
    alg.r2 = torch.zeros_like(alg.storage.rewards)
    alg.v2 = torch.zeros_like(alg.storage.rewards)
    alg.ret2 = torch.zeros_like(alg.storage.rewards)
    print("TWOCRITIC goal terms", alg._gidx, "weights", (C_W1, C_W2), flush=True)
    return alg

  def act(self, obs):
    self._v2now = self.critic2(obs).detach()
    return super().act(obs)

  def process_env_step(self, obs, rewards, dones, extras):
    r2 = (self._rm._step_reward[:, self._gidx].sum(dim=1) * self._gscale).to(self.device)
    step = self.storage.step
    r2b = r2
    if "time_outs" in extras:
      r2b = r2 + self.gamma * self._v2now.squeeze(1) * extras["time_outs"].to(self.device)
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
      delta = self.r2[step] + nt * self.gamma * nv - self.v2[step]
      adv = delta + nt * self.gamma * self.lam * adv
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
  for k in ("pyramid_stairs", "pyramid_stairs_inv"):
    subs[k].step_height_range = (HMIN, HMAX)
  for v in subs.values():
    v.proportion = 1.0 / len(subs)
  gen.sub_terrains = subs
  cfg.scene.terrain.max_init_terrain_level = INIT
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

  if "terrain_levels" in cfg.curriculum:
    Cur = type(cfg.curriculum["terrain_levels"])
    cfg.curriculum = {"terrain_levels": Cur(func=terrain_levels_goal, params={"command_name": "twist"})}
  if not play:
    print("GOALCFG steps", (HMIN, HMAX), "goal_r", GOAL_R, "arrive", ARRIVE, "speed", SPEED,
          "weights prog/reach/track", (W_PROG, W_REACH, W_TRACK), "noise", NOISE, "init", INIT, flush=True)
  return cfg


RL = unitree_g1_ppo_runner_cfg()
if TWO:
  RL.algorithm.class_name = f"{__name__}:TwoCriticPPO"
register_mjlab_task(task_id="G1-Stairs-Goal", env_cfg=make(), play_env_cfg=make(play=True),
                    rl_cfg=RL, runner_cls=VelocityOnPolicyRunner)

if __name__ == "__main__":
  from mjlab.scripts.train import main
  main()
