"""G1 velocity task on stairs of the hall's size (mjlab 1.6.1).
Stock rough task: stairs 0-10 cm, 2 of 7 terrain columns, scan noise +-10 cm.
Here: stairs HMIN-HMAX (default 2-22 cm), 2 of 3 columns, scan noise NOISE.
Run: python stairs_task.py G1-Stairs --env.scene.num-envs 2048 ...
"""
import copy, os, sys
import mjlab.tasks  # noqa: F401  (fills the registry)
from mjlab.tasks.registry import register_mjlab_task
from mjlab.tasks.velocity.rl import VelocityOnPolicyRunner
from mjlab.tasks.velocity.config.g1.env_cfgs import unitree_g1_rough_env_cfg
from mjlab.tasks.velocity.config.g1.rl_cfg import unitree_g1_ppo_runner_cfg

HMIN = float(os.environ.get("STAIR_HMIN", "0.02"))
HMAX = float(os.environ.get("STAIR_HMAX", "0.22"))
NOISE = float(os.environ.get("SCAN_NOISE", "0.02"))
INIT = int(os.environ.get("INIT_LEVEL", "1"))
KEEP = os.environ.get("KEEP", "flat,pyramid_stairs,pyramid_stairs_inv").split(",")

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
  if not play:
    print("STAIRCFG", {k: getattr(v, "step_height_range", None) for k, v in subs.items()},
          "rows", gen.num_rows, "init", INIT, "noise", NOISE, flush=True)
  return cfg

register_mjlab_task(task_id="G1-Stairs", env_cfg=make(), play_env_cfg=make(play=True),
                    rl_cfg=unitree_g1_ppo_runner_cfg(), runner_cls=VelocityOnPolicyRunner)

if __name__ == "__main__":
  from mjlab.scripts.train import main
  main()
