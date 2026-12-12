"""Robustness extension for the strict check (simulation only, never a real robot).

All switches are environment variables; with none set, robust_eval.py behaves exactly like strict_eval.py.

STRAIGHT STAIRS (custom box terrain, replaces the pyramid tiles)
  STRAIGHT=stage|gallery_model|gallery_rule   DIR=up|down   OPEN=0|1 (open risers: treads are 3.5 cm plates)
  STAGE_H=0.22 (stage riser height)  SCANVIS=plates|seethrough|closed (open risers only: what the height scan
  hits: the plates themselves / passes through the plates (raw sensing through grating) / a closed model of the
  stair that the robot cannot touch)
  START_FIXED=1 START_D=<m in front of the first riser> START_YAW_DEG=<deg> START_Y=<m>
SCAN (applied to what the policy sees, never to the world)
  SCAN_DZ   m, + = terrain looks higher            SCAN_DX  m, body frame, + = terrain looks closer (seen too early)
  SCAN_YAW_DEG rotation of the scan pattern        SCAN_LAG_MS newest scan that is at least this old (ceil to 20 ms steps)
  SCAN_GAUSS m (Gaussian per cell and step, on top of the training noise)
  SCAN_DROP fraction, SCAN_DROP_MODE=hold (new random cells each step, cell keeps its last shown value) |
            ground (fixed cells per episode, filled with the ground height under the pelvis)
  SCAN_BLIND="x0,x1" body-frame strip (all y) filled with the ground height under the pelvis
  SCAN_ZERO=1 (observation exactly 0, training noise off)   SCAN_FLAT=1 (every cell = ground under the pelvis)
KNOWN-GEOMETRY MAP (pose error of the whole map, drawn per robot per episode, rigid, about the stair)
  POSE_SXY m, POSE_SYAW deg, POSE_SZ m, POSE_DRIFT m (per-axis random-walk std reached at the episode end)
  POSE_ONLY=along_early|along_late|side|yaw  (split: only that component, along = |N| with a fixed sign)
OTHER OBSERVATIONS
  VEL_OBS=zero | VEL_GAUSS=<m/s> (replaces the training noise U(-0.5,0.5) on base_lin_vel)
ACTUATION
  ACT_DELAY_MS (on the 5 ms physics sub-steps), MOTOR_K (kp, kd and torque limit scale), FOOT_MU (fixed foot friction)
  SHIN_CONDIM=3
"""
import math, os
import numpy as np
import torch

E = os.environ.get


def opts():
  keys = ("NOSING GAL_WIDE GAL_SIDEFILL STRAIGHT DIR OPEN STAGE_H SCANVIS START_FIXED START_D START_YAW_DEG START_Y SCAN_DZ SCAN_DX SCAN_YAW_DEG "
          "SCAN_LAG_MS SCAN_GAUSS SCAN_DROP SCAN_DROP_MODE SCAN_BLIND SCAN_ZERO SCAN_FLAT POSE_SXY POSE_SYAW POSE_SZ "
          "POSE_DRIFT POSE_ONLY VEL_OBS VEL_GAUSS ACT_DELAY_MS MOTOR_K FOOT_MU SHIN_CONDIM EP_S").split()
  return {k: E(k) for k in keys if E(k) not in (None, "")}


# ------------------------------------------------------------------ straight terrain
PLATE = 0.035


def straight_geometry():
  """Stair layout in s = metres along +x from the spawn origin. Returns a dict."""
  kind, d = E("STRAIGHT"), E("DIR", "up")
  if kind == "stage":
    N, h, g, nos, W = 2, float(E("STAGE_H", "0.22")), 0.30, 0.0, 0.90
  elif kind == "gallery_model":
    N, h, g, nos, W = 17, 0.179, 0.294, 0.0, 1.195
  elif kind == "gallery_rule":
    N, h, g, nos, W = 17, 0.182, 0.297, 0.010, 1.195
  else:
    raise ValueError(kind)
  if E("NOSING") not in (None, ""):
    nos = float(E("NOSING"))                  # diagnostic override of the nosing overhang
  if E("GAL_WIDE", "0") == "1":
    W = 7.8                                   # diagnostic: full-width flight, no stringers
  R0 = 1.5
  ris = [R0 + k * g for k in range(N)]
  return dict(kind=kind, up=(d == "up"), N=N, h=h, g=g, nos=nos, W=W, R0=R0, RTOP=ris[-1], ris=ris,
              Lx=12.0, Ly=8.0, xo=2.5, open=E("OPEN", "0") == "1", scanvis=E("SCANVIS", "plates"),
              stage_w=3.0, stage_d=2.5)


def make_straight_cfg(G):
  import mujoco
  from dataclasses import dataclass
  from mjlab.terrains.terrain_generator import SubTerrainCfg, TerrainGeometry, TerrainOutput

  @dataclass(kw_only=True)
  class StraightStairCfg(SubTerrainCfg):
    def function(self, difficulty, spec, rng):
      body = spec.body("terrain")
      sbody = spec.body("stringers")
      if sbody is None:
        sbody = spec.worldbody.add_body(name="stringers")
      geoms = []
      Lx, Ly, xo, yc = G["Lx"], G["Ly"], G["xo"], G["Ly"] / 2
      N, h, nos, W = G["N"], G["h"], G["nos"], G["W"]
      X = lambda s: xo + s

      def box(x0, x1, y0, y1, z0, z1, b=body, group=0, collide=True, color=(0.6, 0.6, 0.6, 1)):
        gm = b.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, size=((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2),
                        pos=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        gm.group = group
        if not collide:
          gm.contype = 0
          gm.conaffinity = 0
        geoms.append(TerrainGeometry(geom=gm, color=color))
        return gm

      box(0, Lx, 0, Ly, -1.0, 0.0)                                          # floor, top at z = 0
      ris = [X(r) for r in G["ris"]]
      top = (lambda k: k * h) if G["up"] else (lambda k: (N - k) * h)      # tread top after riser k (k = 0: start side)
      stage = G["kind"] == "stage"
      wy = (yc - W / 2, yc + W / 2)
      far_w = (yc - G["stage_w"] / 2, yc + G["stage_w"] / 2) if stage else (0, Ly)
      tread_vis_group = 1 if (G["open"] and G["scanvis"] == "seethrough") else 0
      # start side (down: high platform / stage, solid)
      if not G["up"]:
        x_start = ris[0] - G["stage_d"] if stage else 0.0
        box(x_start, ris[0] + (nos if True else 0), *far_w, 0.0, top(0))
      # treads 1 .. N-1
      for k in range(1, N):
        xa, xb = ris[k - 1], ris[k]
        z = top(k)
        if G["up"]:
          pa, pb = xa - nos, xb                      # nosing overhangs toward the lower side (-x)
        else:
          pa, pb = xa, xb + nos                      # stair rises toward -x: nosing toward +x
        if G["open"]:
          box(pa, pb, *wy, z - PLATE, z, group=tread_vis_group, color=(0.8, 0.5, 0.3, 1))
          if G["scanvis"] == "closed":               # closed model: seen by the scan, not touchable
            box(xa, xb, *wy, 0.0 if G["up"] else -0.0, z - PLATE, collide=False, color=(0.3, 0.3, 0.9, 0.3))
        else:
          box(xa, xb, *wy, 0.0, z, color=(0.8, 0.5, 0.3, 1))
          if nos > 0:
            box(pa, pa + nos, *wy, z - PLATE, z) if G["up"] else box(pb - nos, pb, *wy, z - PLATE, z)
      # far side (up: landing / stage, solid)
      if G["up"]:
        x_end = ris[-1] + G["stage_d"] if stage else Lx
        box(ris[-1] - nos, x_end, *far_w, 0.0, top(N))
      # diagnostic: scan-only side fill (not touchable) so the scan sees a full-width stair beside the real one
      if E("GAL_SIDEFILL", "0") == "1":
        for k in range(1, N):
          for (ya, yb) in ((0.0, yc - W / 2 - 0.05), (yc + W / 2 + 0.05, Ly)):
            box(ris[k - 1], ris[k], ya, yb, 0.0, top(k), collide=False, color=(0.3, 0.3, 0.9, 0.2))
      # stringers (gallery): 5 cm thick, top 10 cm above each tread, from 0.3 m before the first riser to the last
      if not stage and E("GAL_WIDE", "0") != "1":
        for side in (-1, 1):
          y0 = yc + side * (W / 2 + 0.025) - 0.025
          y1 = y0 + 0.05
          for k in range(0, N):
            xa = ris[k - 1] if k > 0 else ris[0] - 0.3
            xb = ris[k]
            z = top(k)
            box(xa, xb, y0, y1, max(z - 0.3, 0.0) if k else 0.0, z + 0.10, b=sbody, color=(0.2, 0.2, 0.2, 1))
      z0 = 0.0 if G["up"] else top(0)
      return TerrainOutput(origin=np.array([xo, yc, z0]), geometries=geoms)

  return StraightStairCfg(proportion=1.0)


def setup_straight_cfg(cfg, T_):
  """Replace the terrain by the straight stair; fix the goal to +x. Call before the env is built."""
  G = straight_geometry()
  gen = cfg.scene.terrain.terrain_generator
  gen.size = (G["Lx"], G["Ly"])
  gen.sub_terrains = {"straight": make_straight_cfg(G)}
  gen.curriculum = True
  pr = cfg.events["reset_base"].params["pose_range"]
  if E("START_FIXED", "0") == "1":
    sx = G["R0"] - float(E("START_D", "1.5"))
    yaw0 = math.radians(float(E("START_YAW_DEG", "0")))
    y0 = float(E("START_Y", "0"))
    pr["x"] = (sx, sx); pr["y"] = (y0, y0); pr["yaw"] = (yaw0, yaw0)
  _orig = T_.GoalCommand._resample_command

  def _res(self, env_ids):
    _orig(self, env_ids)
    self.goal_angle[env_ids] = 0.0
  T_.GoalCommand._resample_command = _res
  return G


# ------------------------------------------------------------------ cfg-level switches (before env build)
def setup_cfg(cfg):
  info = {}
  if E("FOOT_MU"):
    mu = float(E("FOOT_MU"))
    cfg.events["foot_friction"].params["ranges"] = (mu, mu)
    info["foot_mu"] = mu
  if E("SHIN_CONDIM"):
    col = cfg.scene.entities["robot"].collisions[0]
    cd = {r"^(left|right)_foot[1-7]_collision$": 3, r"^(left|right)_shin_collision$": int(E("SHIN_CONDIM")),
          ".*_collision": 1}
    col.condim = cd
    pr = dict(col.priority) if isinstance(col.priority, dict) else col.priority
    info["shin_condim"] = int(E("SHIN_CONDIM"))
  if E("SCAN_ZERO", "0") == "1":
    cfg.observations["actor"].terms["height_scan"].noise = None
  if E("VEL_OBS") == "zero" or E("VEL_GAUSS"):
    cfg.observations["actor"].terms["base_lin_vel"].noise = None
  return info


# ------------------------------------------------------------------ runtime patches (after env build)
def install(env, cfg, G=None, sub=None):
  dev = env.device
  n = env.num_envs
  info = {}
  ts = env.scene["terrain_scan"]
  lo0 = ts._local_offsets.clone()
  ctr = int(((lo0[:, 0].abs() < 1e-4) & (lo0[:, 1].abs() < 1e-4)).nonzero()[0])
  info["scan_rays"] = int(lo0.shape[0])

  # --- body-frame shift / yaw of the scan pattern
  dx, yaw = float(E("SCAN_DX", "0")), math.radians(float(E("SCAN_YAW_DEG", "0")))
  if dx or yaw:
    lo = lo0.clone()
    c, s = math.cos(yaw), math.sin(yaw)
    lo[:, 0] = c * lo0[:, 0] - s * lo0[:, 1] + dx
    lo[:, 1] = s * lo0[:, 0] + c * lo0[:, 1]
    ts._local_offsets = lo

  # --- known-geometry map pose error (world frame, about the stair)
  sxy, syaw, sz = float(E("POSE_SXY", "0")), math.radians(float(E("POSE_SYAW", "0"))), float(E("POSE_SZ", "0"))
  drift = float(E("POSE_DRIFT", "0"))
  only = E("POSE_ONLY", "")
  pose = sxy > 0 or syaw > 0 or sz > 0 or drift > 0
  P = {"ea": torch.zeros(n, device=dev), "el": torch.zeros(n, device=dev), "ey": torch.zeros(n, device=dev),
       "ez": torch.zeros(n, device=dev), "da": torch.zeros(n, device=dev), "dl": torch.zeros(n, device=dev),
       "step": -1, "drawn": torch.zeros(n, dtype=torch.bool, device=dev)}
  cmd = env.command_manager.get_term("twist")
  T_steps = int(env.max_episode_length)
  d_step = drift / math.sqrt(max(T_steps, 1))

  def draw(m):
    k = int(m.sum())
    if k == 0:
      return
    rn = lambda: torch.randn(k, device=dev)
    ea, el, ey, ez = rn() * sxy, rn() * sxy, rn() * syaw, rn() * sz
    if only:
      z = torch.zeros(k, device=dev)
      if only == "along_early":
        ea, el, ey = -(rn() * sxy).abs(), z, z
      elif only == "along_late":
        ea, el, ey = (rn() * sxy).abs(), z, z
      elif only == "side":
        ea, ey = z, z
      elif only == "yaw":
        ea, el = z, z
      ez = z if not sz else ez
    P["ea"][m], P["el"][m], P["ey"][m], P["ez"][m] = ea, el, ey, ez
    P["da"][m] = 0.0
    P["dl"][m] = 0.0

  if pose:
    org = env.scene.env_origins
    R0 = G["R0"] if G is not None else sub.platform_width / 2
    orig_prep = ts.prepare_rays

    def prep():
      orig_prep()
      import warp as wp
      new = (env.episode_length_buf == 0) | ~P["drawn"]
      if int(env.common_step_counter) != P["step"]:
        if bool(new.any()):
          draw(new)
          P["drawn"] |= new
        if drift > 0:
          P["da"] += torch.randn(n, device=dev) * d_step
          P["dl"] += torch.randn(n, device=dev) * d_step
        P["step"] = int(env.common_step_counter)
      ga = cmd.goal_angle
      u = torch.stack((torch.cos(ga), torch.sin(ga)), dim=1)
      pp = torch.stack((-u[:, 1], u[:, 0]), dim=1)
      piv = org[:, :2] + R0 * u
      e = (P["ea"] + P["da"])[:, None] * u + (P["el"] + P["dl"])[:, None] * pp
      B, Nr = n, ts._num_rays
      pnt = wp.to_torch(ts._ray_pnt).view(B, Nr, 3)
      w = pnt[..., :2] - piv[:, None, :] - e[:, None, :]
      c, s = torch.cos(-P["ey"])[:, None], torch.sin(-P["ey"])[:, None]
      w2 = torch.stack((c * w[..., 0] - s * w[..., 1], s * w[..., 0] + c * w[..., 1]), dim=-1) + piv[:, None, :]
      pnt[..., :2] = w2
      ts._cached_world_origins = pnt.clone()
    ts.prepare_rays = prep
    info["pose"] = {"sxy": sxy, "syaw_deg": math.degrees(syaw), "sz": sz, "drift": drift, "only": only,
                    "pivot": "first riser on the walking axis", "sign": "+along = stair seen too late"}

  # --- scan value perturbations (wrap the actor height_scan term)
  term = env.observation_manager._group_obs_term_cfgs["actor"][env.observation_manager._group_obs_term_names["actor"].index("height_scan")] \
    if hasattr(env.observation_manager, "_group_obs_term_cfgs") else None
  lag = math.ceil(float(E("SCAN_LAG_MS", "0")) / (env.step_dt * 1000) - 1e-9)
  dz, gs = float(E("SCAN_DZ", "0")), float(E("SCAN_GAUSS", "0"))
  drop, dmode = float(E("SCAN_DROP", "0")), E("SCAN_DROP_MODE", "hold")
  blind = [float(v) for v in E("SCAN_BLIND", "").split(",")] if E("SCAN_BLIND") else None
  zero, flat = E("SCAN_ZERO", "0") == "1", E("SCAN_FLAT", "0") == "1"
  bmask = None
  if blind:
    bmask = (lo0[:, 0] >= blind[0] - 1e-6) & (lo0[:, 0] <= blind[1] + 1e-6)
    info["blind_cells"] = int(bmask.sum())
  S = {"buf": None, "step": -1, "shown": None, "fmask": None}
  if term is not None and (lag or dz or gs or drop or blind or zero or flat or (pose and sz > 0)):
    f0 = term.func

    def hs(env_, **kw):
      raw = f0(env_, **kw)
      st = int(env.common_step_counter)
      rs = env.episode_length_buf == 0
      if lag:
        if S["buf"] is None:
          S["buf"] = raw[None].repeat(lag + 1, 1, 1)
        if st != S["step"]:
          S["buf"] = torch.cat([S["buf"][1:], raw[None]], dim=0)
        S["buf"][:, rs] = raw[rs][None]
        raw = S["buf"][0].clone()
      else:
        raw = raw.clone()
      if dz:
        raw = raw - dz
      if pose and sz > 0:
        raw = raw - P["ez"][:, None]
      g = raw[:, ctr:ctr + 1]
      if drop:
        if dmode == "hold":
          if S["shown"] is None:
            S["shown"] = raw.clone()
          if st != S["step"]:
            keep = torch.rand_like(raw) < drop
            S["shown"] = torch.where(keep, S["shown"], raw)
          S["shown"][rs] = raw[rs]
          raw = S["shown"].clone()
        else:
          if S["fmask"] is None:
            S["fmask"] = torch.rand_like(raw) < drop
          nm = torch.rand_like(raw) < drop
          S["fmask"][rs] = nm[rs]
          raw = torch.where(S["fmask"], g.expand_as(raw), raw)
      if bmask is not None:
        raw[:, bmask] = g.expand(-1, int(bmask.sum()))
      if flat:
        raw = g.expand_as(raw).clone()
      if gs:
        raw = raw + torch.randn_like(raw) * gs
      if zero:
        raw = torch.zeros_like(raw)
      S["step"] = st
      return raw
    term.func = hs
    info["scan_lag_steps"] = lag
  elif lag or dz or gs or drop or blind or zero or flat:
    raise RuntimeError("could not find the actor height_scan term")

  # --- base linear velocity observation
  if E("VEL_OBS") == "zero" or E("VEL_GAUSS"):
    names = env.observation_manager._group_obs_term_names["actor"]
    vt = env.observation_manager._group_obs_term_cfgs["actor"][names.index("base_lin_vel")]
    vf0 = vt.func
    vg = float(E("VEL_GAUSS", "0"))
    def vfun(env_, **kw):
      v = vf0(env_, **kw)
      if E("VEL_OBS") == "zero":
        return torch.zeros_like(v)
      return v + torch.randn_like(v) * vg
    vt.func = vfun
    info["vel_obs"] = E("VEL_OBS") or f"gauss {vg}"

  # --- action delay on the physics sub-steps
  if E("ACT_DELAY_MS") is not None and E("ACT_DELAY_MS") != "":
    phys = env.physics_dt if hasattr(env, "physics_dt") else env.step_dt / env.cfg.decimation
    D = int(round(float(E("ACT_DELAY_MS")) / (phys * 1000)))
    at = env.action_manager.get_term("joint_pos")
    ap0 = at.apply_actions
    H = {"hist": None}
    def ap():
      cur = at._processed_actions
      if H["hist"] is None:
        H["hist"] = cur[None].repeat(D + 1, 1, 1).clone()
      H["hist"] = torch.cat([H["hist"][1:], cur[None]], dim=0)
      rs = env.episode_length_buf == 0
      H["hist"][:, rs] = cur[rs][None]
      at._processed_actions = H["hist"][0]
      try:
        ap0()
      finally:
        at._processed_actions = cur
    at.apply_actions = ap
    info["act_delay_substeps"] = D
    info["physics_dt_ms"] = phys * 1000

  # --- motor strength
  if E("MOTOR_K"):
    k = float(E("MOTOR_K"))
    m = env.sim.model
    def base(f):
      t = getattr(m, f)._tensor
      return t[0] if (t.dim() > 2 and t.stride(0) == 0) else t
    gp, bp, fr = base("actuator_gainprm"), base("actuator_biasprm"), base("actuator_forcerange")
    gp[..., 0] *= k
    bp[..., 1] *= k
    bp[..., 2] *= k
    fr.mul_(k)
    torch.cuda.synchronize()
    info["bias_after"] = [float(bp.reshape(-1, bp.shape[-1])[0, 1]), float(bp.reshape(-1, bp.shape[-1])[0, 2])]
    info["forcerange_after"] = float(fr.reshape(-1, 2)[0, 1])
    info["motor_k"] = k
    info["gain0_after"] = float(m.actuator_gainprm.reshape(-1, m.actuator_gainprm.shape[-1])[0, 0])
  try:
    mm = env.sim.mj_model
    info["shin_geom_condim"] = [int(mm.geom_condim[i]) for i in range(mm.ngeom) if "shin_collision" in mm.geom(i).name]
    info["terrain_geom_condim"] = sorted(set(int(mm.geom_condim[i]) for i in range(mm.ngeom) if mm.geom(i).name.startswith("terrain")))
  except Exception as ex:
    info["condim_err"] = str(ex)
  return info
