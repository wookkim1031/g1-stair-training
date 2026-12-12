"""STRICT, frozen check for the simulated G1 stair policies (simulation only, never a real robot).

Usage (one cell; normally called by run_cells.sh):
  CKPT=<model.pt> KEEP=<flat|pyramid_stairs_inv|pyramid_stairs> STAIR_HMIN=h STAIR_HMAX=h \
  PLANNER=0|1 [PLANNER_VX=0.5] [FACE=1 ... the run's own switches] python strict_eval.py

How it stays independent of the training code:
  * It imports the task file the checkpoint was trained with (TASK=path; default: the
    stairs_goal_task_v3.py copy in the run folder that holds the checkpoint, else
    ~/mj_stairs/stairs_goal_task_v3.py). From it, it uses only make() (scene, observations,
    command), RL (network shape) and the command term "twist". The run's own switches (FACE=1,
    ...) reach the command through the environment, exactly as in training.
  * All reward terms are removed (they do not change the physics; the check never reads them).
  * Terminations are reduced to a fixed whitelist: time_out, out_of_terrain_bounds (both
    time-outs), fell_over (tilt > 70 deg) and torso_contact (pelvis/torso touches the ground).
    Any training-only termination (knee_contact, future ones) is dropped.
  * Curriculum off, pushes off, fixed seed. Observation noise and the training domain
    randomisation (foot friction, encoder bias, CoM) stay ON, as in the old eval.
  * One extra contact sensor (all robot bodies vs terrain, net force, 4-substep history). It is
    read only; it changes neither physics nor observations.

Terrain names: pyramid_stairs_inv = stairs UP (start in the pit), pyramid_stairs = DOWN, flat.
Prints one line: STRICT {json}. Thresholds are frozen below (THRESHOLDS); env overrides exist
only for sensitivity studies and are echoed in the json.
"""
import importlib.util, json, math, os, sys

E = os.environ.get
os.environ.setdefault("GIT_PYTHON_REFRESH", "quiet")
os.environ.setdefault("MUJOCO_GL", "egl")
VERSION = "robust-v1 on strict-v1 (2026-12-11)"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robust_ext as RX

# ----------------------------------------------------------------------------------------------
# FROZEN THRESHOLDS (see ~/mj_stairs/strict/REPORT.md for the reasons)
H_FLAT = 0.72            # m, pelvis height above the stance feet when walking on flat ground (N, O, P, U flat cells)
THRESHOLDS = {
  "torso_tilt_max_deg": float(E("S_TILT", "20.0")),        # max torso_link lean from vertical during the climb
  "pelvis_h_median_min_m": round(0.85 * H_FLAT, 3),          # median pelvis height above stance feet in the climb
  "pelvis_h_min_min_m": round(0.70 * H_FLAT, 3),             # lowest pelvis height above stance feet in the climb (UP and flat)
  "pelvis_h_min_down_allow_risers": 0.5,                     # going DOWN the stance knee must bend to reach the next tread:
                                                             # the min limit is lowered by this many risers (0.5 h)
  "pelvis_h_end_min_m": round(0.70 * H_FLAT, 3),             # pelvis height above the feet in the last 1 s (standing / walking at the end)
  "collapse_h_m": 0.40,                                      # pelvis below this above the feet for >= 0.5 s counts as a fall
  "face_share_min": 0.90,                                    # share of moving steps with velocity within 45 deg of the heading
  "move_speed_mps": 0.15,                                    # a step counts as "moving" above this ground speed
  "knock_N": float(E("S_KNOCK", "50.0")),                    # a contact event whose sub-step-mean force exceeds this is a knock
  "contact_N": 5.0,                                          # a contact event starts / ends at this force
  "top_hold_s": 0.2,                                         # both feet on the far landing this long = reached the top
  "top_past_riser_m": 0.05,                                  # ankle this far past the last riser
  "top_height_tol_m": 0.05,                                  # sole within this of the far landing height
  "waist_near_limit_rad": 0.05,                              # waist pitch within this of a joint limit
  "flat_plain_disp_frac": 0.5,                               # flat + plain command: straight-line displacement >= frac * vx * (T - 2 s)
}
# ----------------------------------------------------------------------------------------------


def _task_path():
  if E("TASK"):
    return os.path.expanduser(E("TASK"))
  d = os.path.dirname(os.path.abspath(E("CKPT")))
  while d and d != "/":
    c = os.path.join(d, "stairs_goal_task_v3.py")
    if os.path.isfile(c) and os.path.basename(d).startswith("run"):
      return c
    d = os.path.dirname(d)
  return os.path.expanduser("~/mj_stairs/stairs_goal_task_v3.py")


def _load_task(path):
  spec = importlib.util.spec_from_file_location("strict_task_module", path)
  m = importlib.util.module_from_spec(spec)
  sys.modules["strict_task_module"] = m
  spec.loader.exec_module(m)
  return m


def wilson_low(k, n, z=1.96):
  if n == 0:
    return 0.0
  p = k / n
  return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def main():
  import torch
  GEO = None
  if E("STRAIGHT"):
    GEO = RX.straight_geometry()
    os.environ["GOAL_R"] = str(GEO["RTOP"] + 0.5)          # goal 0.5 m past the last riser, as in the pyramid tiles
    os.environ["KEEP"] = "flat"                             # make() needs a known name; the terrain is replaced below
  task_file = _task_path()
  T_ = _load_task(task_file)
  from dataclasses import asdict
  from mjlab.envs import ManagerBasedRlEnv
  from mjlab.rl import RslRlVecEnvWrapper
  from mjlab.sensor import ContactMatch, ContactSensorCfg
  from mjlab.tasks.velocity.rl import VelocityOnPolicyRunner

  dev = "cuda:0" if torch.cuda.is_available() else "cpu"
  n = int(E("EVAL_N", "512"))
  seed = int(E("EVAL_SEED", "1"))
  torch.manual_seed(seed)
  keep = E("KEEP").split(",")[0] if GEO is None else "straight"
  planner = int(E("PLANNER", "0"))
  pvx = float(E("PLANNER_VX", "0.5"))

  cfg = T_.make()
  cfg.scene.num_envs = n
  cfg.seed = seed
  cfg.curriculum = {}
  cfg.events.pop("push_robot", None)
  cfg.rewards = {}
  cfg.terminations = {k: v for k, v in cfg.terminations.items()
                      if k in ("time_out", "fell_over", "out_of_terrain_bounds", "torso_contact")}
  ground = ContactMatch(mode="body", pattern="terrain")
  cfg.scene.sensors = tuple(cfg.scene.sensors or ()) + (ContactSensorCfg(
    name="strict_all", primary=ContactMatch(mode="body", pattern=r".*", entity="robot"),
    secondary=ground, fields=("found", "force"), reduce="netforce", num_slots=1,
    history_length=cfg.decimation),)
  if GEO is not None:
    RX.setup_straight_cfg(cfg, T_)
    if GEO["kind"] != "stage":
      cfg.scene.sensors = tuple(cfg.scene.sensors) + (ContactSensorCfg(
        name="stringer_c", primary=ContactMatch(mode="body", pattern=r".*", entity="robot"),
        secondary=ContactMatch(mode="body", pattern="stringers"), fields=("found", "force"), reduce="netforce",
        num_slots=1),)
  rinfo = RX.setup_cfg(cfg)

  env = ManagerBasedRlEnv(cfg=cfg, device=dev)
  rinfo.update(RX.install(env, cfg, GEO, None if GEO is not None else cfg.scene.terrain.terrain_generator.sub_terrains[keep]))
  wenv = RslRlVecEnvWrapper(env, clip_actions=T_.RL.clip_actions)
  runner = VelocityOnPolicyRunner(wenv, asdict(T_.RL), device=dev)
  runner.load(E("CKPT"), load_cfg={"actor": True}, strict=True, map_location=dev)
  policy = runner.get_inference_policy(device=dev)
  robot = env.scene["robot"]
  cmd = env.command_manager.get_term("twist")
  dt = env.step_dt
  TH = THRESHOLDS

  # ---------------- geometry ----------------
  gen = cfg.scene.terrain.terrain_generator
  sub = gen.sub_terrains[keep]
  stairs = "stairs" in keep or GEO is not None
  up = keep == "pyramid_stairs_inv" if GEO is None else GEO["up"]
  h = (float(E("STAIR_HMAX", "0")) if stairs else 0.0) if GEO is None else GEO["h"]
  half = gen.size[0] / 2
  if stairs and GEO is None:
    nris = int((gen.size[0] - 2 * sub.border_width - sub.platform_width) / (2 * sub.step_width)) + 1
    R0 = sub.platform_width / 2                     # first riser, square distance from the tile centre
    RTOP = half - sub.border_width                  # last riser
  elif GEO is None:
    nris, R0, RTOP = 0, 0.0, 0.0
  FAR_END = half + (sub.border_width if stairs and GEO is None else 0.0)
  if GEO is not None:
    nris, R0, RTOP = GEO["N"], GEO["R0"], GEO["RTOP"]
    half = (GEO["RTOP"] + GEO["stage_d"] - 0.05) if (GEO["kind"] == "stage" and GEO["up"]) else (GEO["Lx"] - GEO["xo"] - 0.3)
    FAR_END = half
  ris_t = torch.tensor(GEO["ris"] if GEO is not None else [R0 + k * getattr(sub, "step_width", 0.3) for k in range(nris)], device=dev)
  sgn = 1.0 if up else -1.0
  org = env.scene.env_origins.clone()
  z_far = org[:, 2] + sgn * nris * h                # height of the far landing

  feet = [robot.body_names.index(b) for b in ("left_ankle_roll_link", "right_ankle_roll_link")]
  pelvis_i = robot.body_names.index("pelvis")
  torso_i = robot.body_names.index("torso_link")
  fgc = env.scene["feet_ground_contact"]
  sen = env.scene["strict_all"]
  bnames = list(sen.primary_names)

  def grp(nm):
    if "ankle" in nm: return "foot"
    if "knee" in nm: return "L_shin" if nm.startswith("left") else "R_shin"
    if any(s in nm for s in ("shoulder", "elbow", "wrist", "hand", "rubber")):
      return "L_arm" if nm.startswith("left") else "R_arm"
    if "hip" in nm: return "L_thigh" if nm.startswith("left") else "R_thigh"
    return "trunk"
  GN = ("L_shin", "R_shin", "L_arm", "R_arm", "L_thigh", "R_thigh", "trunk")
  gm = torch.tensor([[grp(b) == g for b in bnames] for g in GN], device=dev, dtype=torch.float32)  # [G, Nb]
  foot_m = torch.tensor([grp(b) == "foot" for b in bnames], device=dev)
  shin_m = torch.tensor([grp(b).endswith("shin") for b in bnames], device=dev)
  KN = [0, 1, 2, 3]                                  # groups in the knock rule: shins and arms
  jn = list(robot.joint_names)
  wp = jn.index("waist_pitch_joint") if "waist_pitch_joint" in jn else None
  if wp is not None:
    lim = robot.data.joint_pos_limits[0, wp] if hasattr(robot.data, "joint_pos_limits") else robot.data.soft_joint_pos_limits[0, wp]
    wp_lo, wp_hi = float(lim[0]), float(lim[1])
  try:
    _m = env.sim.mj_model
    mass = float(sum(_m.body_mass[i] for i in range(_m.nbody) if _m.body(i).name.startswith("robot/")))
  except Exception:
    mass = float("nan")

  # ---------------- state ----------------
  Tn = int(env.max_episode_length)
  Z = lambda: torch.zeros(n, device=dev)
  L = lambda: torch.zeros(n, dtype=torch.long, device=dev)
  B = lambda: torch.zeros(n, dtype=torch.bool, device=dev)
  active, fell, oob, started, reached, collapsed = ~B(), B(), B(), B(), B(), B()
  fell_after = B()
  t_reach, t_start = L() - 1, L() - 1
  far_run, low_run = L(), L()
  last_far = torch.zeros(n, 2, dtype=torch.bool, device=dev)
  stance_z = None
  sole_off = None
  sole_s = []
  hp_buf = torch.full((Tn, n), float("nan"), device=dev)       # pelvis above stance feet, climb window
  hp_pre = torch.full((Tn, n), float("nan"), device=dev)       # same, walking on the start platform / flat
  hp_last = torch.full((n, int(round(1.0 / dt))), float("nan"), device=dev)   # last 1 s alive
  tilt_t_cl, pitch_p_cl, pitch_p_cl_min, tilt_p_cl = Z(), Z() - 99, Z() + 99, Z()
  wp_near_steps, cl_steps = L(), L()
  mov_cl, face_cl, back_cl, mov_all, face_all, back_all, cmdback = L(), L(), L(), L(), L(), L(), L()
  vf_sum, vf_n, vfcl_sum, vfcl_n = Z(), L(), Z(), L()
  yaw_sum, yaw_n = Z(), L()
  path = Z()
  xy0 = robot.data.root_link_pos_w[:, :2].clone()
  hd0 = robot.data.heading_w.clone()
  disp_end = Z()
  hd_unwrap, hd_prev = Z(), hd0.clone()
  G = len(GN)
  in_evt = torch.zeros(n, G, dtype=torch.bool, device=dev)
  counted = torch.zeros(n, G, dtype=torch.bool, device=dev)
  knocks = torch.zeros(n, G, dtype=torch.long, device=dev)
  peak = torch.zeros(n, G, device=dev)
  shin_fz, all_fz = Z(), Z()
  z0 = robot.data.root_link_pos_w[:, 2].clone()
  old_climbed = B()
  arr_end = B()

  tidx = L()
  side_off, str_touch = B(), B()
  str_peak = Z()
  s_after = Z() - 99
  spd_end = Z()
  obs = wenv.get_observations()
  with torch.inference_mode():
    for i in range(Tn):
      obs, _rew, dones, _ext = wenv.step(policy(obs))      # NB: no "_" reuse (old bug 3)
      done = dones.bool()
      term = env.termination_manager.terminated
      newfell = active & done & term
      fell_after |= newfell & reached
      fell |= newfell
      oob |= active & done & ~term & (i < Tn - 1)
      active &= ~done
      a = active
      p = robot.data.root_link_pos_w
      r_p = (p[:, :2] - org[:, :2]).abs().amax(dim=-1) if GEO is None else p[:, 0] - org[:, 0]
      fpos = robot.data.body_link_pos_w[:, feet]                       # [n, 2, 3]
      r_f = (fpos[..., :2] - org[:, None, :2]).abs().amax(dim=-1) if GEO is None else fpos[..., 0] - org[:, None, 0]
      st = fgc.data.found > 0                                          # [n, 2]
      if 10 <= i < 40:
        sole_s.append((fpos[:, :, 2].amin(dim=1) - org[:, 2])[a & st.all(dim=1)])
      if i == 40:
        sole_off = float(torch.cat(sole_s).median())
      soff = sole_off if sole_off is not None else 0.075
      sole = fpos[:, :, 2] - soff
      # stance-foot height: mean sole height of the feet in ground contact; keep the last one in flight
      stz = (sole * st.float()).sum(dim=1) / st.float().sum(dim=1).clamp(min=1)
      stance_z = torch.where(st.any(dim=1), stz, stance_z if stance_z is not None else sole.amin(dim=1))
      hp = p[:, 2] - stance_z
      # ---- reached the far landing (stairs) ----
      if stairs and sole_off is not None:
        on_far = (r_f > RTOP + TH["top_past_riser_m"]) & (r_f < FAR_END) & \
                 ((sole - z_far[:, None]).abs() < TH["top_height_tol_m"])
        last_far = torch.where(st, on_far, last_far)
        far_run = (far_run + 1) * (a & last_far.all(dim=1)).long()
        newly = a & ~reached & (far_run >= int(round(TH["top_hold_s"] / dt)))
        t_reach[newly] = i
        reached |= newly
      # ---- old "climbed" (for comparison only, exactly the old rule without the torso latch) ----
      if stairs:
        tilt_pel = torch.rad2deg(torch.acos((-robot.data.projected_gravity_b[:, 2]).clamp(-1, 1)))
        if GEO is None: old_climbed |= a & ((p[:, 2] - z0).abs() >= (nris - 0.5) * h) & (r_f > 3.0).all(dim=1) & (tilt_pel < 20.0)
      # ---- windows ----
      if stairs:
        ns = a & ~started & (r_p >= R0 - 0.15)
        t_start[ns] = i
        started |= ns
        win = a & started & ~reached & (r_p < half)                    # climb window (posture)
        cwin = a & ~reached & (r_p < half)                             # contact window: own tile, before arrival
        pre = a & ~started & (i >= 25)
      else:
        win = a & (i >= 25)
        cwin = a.clone()
        pre = win
      # ---- posture ----
      q = robot.data.body_link_quat_w[:, torso_i]
      tilt_t = torch.rad2deg(torch.acos((1 - 2 * (q[:, 1] ** 2 + q[:, 2] ** 2)).clamp(-1, 1)))
      gb = robot.data.projected_gravity_b
      pitch_p = torch.rad2deg(torch.asin(gb[:, 0].clamp(-1, 1)))      # + = pelvis nose down (leans forward)
      tilt_p = torch.rad2deg(torch.acos((-gb[:, 2]).clamp(-1, 1)))
      tilt_t_cl = torch.where(win, torch.maximum(tilt_t_cl, tilt_t), tilt_t_cl)
      tilt_p_cl = torch.where(win, torch.maximum(tilt_p_cl, tilt_p), tilt_p_cl)
      pitch_p_cl = torch.where(win, torch.maximum(pitch_p_cl, pitch_p), pitch_p_cl)
      pitch_p_cl_min = torch.where(win, torch.minimum(pitch_p_cl_min, pitch_p), pitch_p_cl_min)
      hp_buf[i] = torch.where(win, hp, hp_buf[i])
      hp_pre[i] = torch.where(pre & (robot.data.root_link_lin_vel_w[:, :2].norm(dim=1) > TH["move_speed_mps"]), hp, hp_pre[i])
      hp_last = torch.where(a[:, None], torch.cat([hp_last[:, 1:], hp[:, None]], dim=1), hp_last)
      low_run = (low_run + 1) * (a & (hp < TH["collapse_h_m"]) & (i >= 25)).long()
      collapsed |= low_run >= int(round(0.5 / dt))
      cl_steps += win.long()
      if wp is not None:
        wq = robot.data.joint_pos[:, wp]
        wp_near_steps += (win & ((wq - wp_lo < TH["waist_near_limit_rad"]) | (wp_hi - wq < TH["waist_near_limit_rad"]))).long()
      # ---- facing / speed ----
      v = robot.data.root_link_lin_vel_w[:, :2]
      hd = robot.data.heading_w
      spd = v.norm(dim=1)
      vf = torch.cos(hd) * v[:, 0] + torch.sin(hd) * v[:, 1]
      mov = spd > TH["move_speed_mps"]
      fok = vf >= math.cos(math.radians(45)) * spd
      mcl, mall = win & mov, a & mov & (i >= 25)
      mov_cl += mcl.long(); face_cl += (mcl & fok).long(); back_cl += (mcl & (vf < 0)).long()
      mov_all += mall.long(); face_all += (mall & fok).long(); back_all += (mall & (vf < 0)).long()
      cmdback += (mall & (cmd.command[:, 0] < -0.05)).long()
      late = a & (i * dt >= 2.0)
      vf_sum += torch.where(late, vf, torch.zeros_like(vf)); vf_n += late.long()
      vfcl_sum += torch.where(win, vf, torch.zeros_like(vf)); vfcl_n += win.long()
      yaw_sum += torch.where(late, robot.data.root_link_ang_vel_w[:, 2], torch.zeros_like(vf)); yaw_n += late.long()
      path += torch.where(a, spd * dt, torch.zeros_like(spd))
      spd_end = torch.where(a, spd, spd_end)
      arr_end = torch.where(a, cmd.goal_dist < T_.ARRIVE, arr_end)
      disp_end = torch.where(a, (p[:, :2] - xy0).norm(dim=1), disp_end)
      dh = torch.atan2(torch.sin(hd - hd_prev), torch.cos(hd - hd_prev))
      hd_unwrap += torch.where(a, dh, torch.zeros_like(dh)); hd_prev = hd.clone()
      # ---- contacts: sub-step MEAN of the net force per body ----
      fm = sen.data.force_history.mean(dim=2)                          # [n, Nb, 3]
      fn = fm.norm(dim=-1)                                             # [n, Nb]
      gf = (fn[:, None, :] * gm[None]).amax(dim=-1)                    # [n, G] strongest body of each group
      now = (gf >= TH["contact_N"]) & cwin[:, None]
      start_e = now & ~in_evt
      counted &= ~start_e
      hit = now & (gf >= TH["knock_N"]) & ~counted
      knocks += hit.long()
      counted |= hit
      in_evt = now
      peak = torch.where(cwin[:, None], torch.maximum(peak, gf), peak)
      fz = fm[..., 2].abs()
      shin_fz += torch.where(cwin, (fz * shin_m).sum(dim=1), torch.zeros_like(path))
      all_fz += torch.where(cwin, fz.sum(dim=1), torch.zeros_like(path))
      # ---- robust extras ----
      tidx = torch.where(a, (r_p[:, None] > ris_t[None]).sum(dim=1), tidx)
      if GEO is not None:
        ylat = (fpos[..., 1] - org[:, None, 1]).abs()
        on_st = (r_f > R0 - 0.02) & (r_f < RTOP + 0.02) & st
        side_off |= a & (on_st & (ylat > GEO["W"] / 2)).any(dim=1)
        if GEO["kind"] != "stage":
          sc_ = env.scene["stringer_c"].data
          fstr = sc_.force.norm(dim=-1).amax(dim=-1) if sc_.force is not None else (sc_.found > 0).float().amax(dim=-1)
          str_touch |= a & (fstr > 1.0)
          str_peak = torch.where(a, torch.maximum(str_peak, fstr), str_peak)
      s_after = torch.where(a & reached, torch.maximum(s_after, r_p), s_after)
      if not active.any():
        break

  # ---------------- summary ----------------
  r = lambda x, k=3: None if x is None else round(float(x), k)
  def med(x, m=None):
    x = x[m] if m is not None else x
    x = x[torch.isfinite(x)]
    return r(x.median()) if x.numel() else None
  def qs(x, m=None):
    x = x[m] if m is not None else x
    x = x[torch.isfinite(x)].float()
    if x.numel() == 0: return None
    return [r(v) for v in torch.quantile(x, torch.tensor([0.05, 0.5, 0.95], device=x.device))]

  hp_med = torch.nanmedian(hp_buf, dim=0).values
  hp_min = torch.where(torch.isnan(hp_buf), torch.full_like(hp_buf, float("inf")), hp_buf).amin(dim=0)
  hp_min = torch.where(torch.isinf(hp_min), torch.full_like(hp_min, float("nan")), hp_min)
  hp_end = torch.nanmedian(hp_last, dim=1).values
  hp_ref = torch.nanmedian(hp_pre, dim=0).values
  face_cl_sh = face_cl.float() / mov_cl.clamp(min=1).float()
  fell_any = fell | collapsed
  T_EP = Tn * dt

  if stairs:
    reach = reached
  elif planner == 0:
    reach = arr_end & ~fell_any
  else:
    reach = disp_end >= TH["flat_plain_disp_frac"] * pvx * (T_EP - 2.0)
  facing = (mov_cl > 0) & (face_cl_sh >= TH["face_share_min"])
  hmin_lim = TH["pelvis_h_min_min_m"] - (TH["pelvis_h_min_down_allow_risers"] * h if (stairs and not up) else 0.0)
  upright = (tilt_t_cl < TH["torso_tilt_max_deg"]) & (hp_med >= TH["pelvis_h_median_min_m"]) & \
            (hp_min >= hmin_lim) & (hp_end >= TH["pelvis_h_end_min_m"])
  upright = upright & torch.isfinite(hp_med)
  knock_any = (knocks[:, KN] > 0).any(dim=1)
  base = reach & ~fell_any & facing & upright
  spass = base & ~knock_any
  k1, k2 = int(spass.sum()), int(base.sum())

  shin_kn = knocks[:, 0] + knocks[:, 1]
  arm_kn = knocks[:, 2] + knocks[:, 3]
  thigh_kn = knocks[:, 4] + knocks[:, 5]
  shin_pk = torch.maximum(peak[:, 0], peak[:, 1])
  arm_pk = torch.maximum(peak[:, 2], peak[:, 3])
  shin_share = shin_fz / all_fz.clamp(min=1e-6)
  rm = reach & ~fell_any                                      # robots that completed: for posture quantiles
  ncl = reach.clone() if stairs else torch.ones_like(reach)
  vx_mean = vf_sum / vf_n.clamp(min=1).float()
  yaw_mean = yaw_sum / yaw_n.clamp(min=1).float()
  alive_end = ~fell_any

  res = {
    "version": VERSION, "ckpt": E("CKPT"), "task_file": task_file, "terrain": keep, "h": h, "up": up if stairs else None,
    "planner": planner, "planner_vx": pvx if planner else None, "face_env": E("FACE", "0"),
    "n": n, "seed": seed, "risers": nris, "robot_weight_N": r(mass * 9.81, 1),
    "strict_pass": r(k1 / n), "strict_pass_wilson_low": r(wilson_low(k1, n)),
    "strict_pass_no_contact_rule": r(k2 / n), "strict_pass_no_contact_rule_wilson_low": r(wilson_low(k2, n)),
    "reached_top": r(reach.float().mean()) if stairs else None,
    "reached": r(reach.float().mean()),
    "fell": r(fell_any.float().mean()), "fell_terminated": r(fell.float().mean()), "collapsed": r(collapsed.float().mean()),
    "fell_after_reaching": r(fell_after.float().mean()), "left_terrain_timeout": r(oob.float().mean()),
    "facing_fwd_share_climb_median": med(face_cl_sh, mov_cl > 0),
    "facing_ok": r((facing).float().mean()),
    "facing_fwd_share_episode": r(face_all.sum().float() / mov_all.sum().clamp(min=1).float()),
    "backward_share_episode": r(back_all.sum().float() / mov_all.sum().clamp(min=1).float()),
    "cmd_points_backward_share": r(cmdback.sum().float() / mov_all.sum().clamp(min=1).float()),
    "upright_ok": r(upright.float().mean()),
    "pelvis_h_platform_walk_median": med(hp_ref),
    "pelvis_h_climb_min_p05_50_95": qs(hp_min, rm), "pelvis_h_climb_median_p05_50_95": qs(hp_med, rm),
    "pelvis_h_end_p05_50_95": qs(hp_end, alive_end),
    "torso_tilt_max_climb_p05_50_95": qs(tilt_t_cl, rm), "pelvis_tilt_max_climb_p50": med(tilt_p_cl, rm),
    "pelvis_pitch_max_climb_p05_50_95": qs(pitch_p_cl, rm), "pelvis_pitch_min_climb_p50": med(pitch_p_cl_min, rm),
    "waist_pitch_near_limit_share_steps": r(wp_near_steps.sum().float() / cl_steps.sum().clamp(min=1).float()) if wp is not None else None,
    "waist_pitch_near_limit_robots": r((wp_near_steps > 0).float().mean()) if wp is not None else None,
    "waist_pitch_limits_rad": [r(wp_lo), r(wp_hi)] if wp is not None else None,
    "shin_knock_share": r((shin_kn > 0).float().mean()),
    "shin_knocks_per_climb_mean": r(shin_kn[ncl].float().mean()) if ncl.any() else None,
    "shin_knock_peak_N_median": med(shin_pk, shin_kn > 0),
    "shin_vertical_load_share_pooled": r(shin_fz.sum() / all_fz.sum().clamp(min=1e-6), 4),
    "shin_vertical_load_share_robot_p50_95": (qs(shin_share, ncl) or [None] * 3)[1:],
    "arm_knock_share": r((arm_kn > 0).float().mean()),
    "arm_knocks_per_climb_mean": r(arm_kn[ncl].float().mean()) if ncl.any() else None,
    "arm_knock_peak_N_median": med(arm_pk, arm_kn > 0),
    "thigh_knock_share_not_in_rule": r((thigh_kn > 0).float().mean()),
    "knock_any_share": r(knock_any.float().mean()),
    "fwd_speed_mean_after_2s": r(vx_mean[vf_n > 0].mean()) if (vf_n > 0).any() else None,
    "fwd_speed_climb_mean": r(vfcl_sum.sum() / vfcl_n.sum().clamp(min=1)),
    "speed_ratio_to_cmd": r(vx_mean[vf_n > 0].mean() / pvx) if planner and (vf_n > 0).any() else None,
    "path_length_m_median": med(path), "displacement_end_m_median": med(disp_end),
    "yaw_drift_rad_s_mean": r(yaw_mean[(yaw_n > 0) & ~fell_any].mean(), 4) if ((yaw_n > 0) & ~fell_any).any() else None,
    "yaw_drift_rad_s_p10_50_90": [r(v, 4) for v in torch.quantile(yaw_mean[(yaw_n > 0) & ~fell_any], torch.tensor([0.1, 0.5, 0.9], device=dev))] if ((yaw_n > 0) & ~fell_any).any() else None,
    "heading_change_deg_median": r(torch.rad2deg(hd_unwrap).median(), 1),
    "climb_time_s_median": med((t_reach - t_start).float() * dt, reached & (t_start >= 0)) if stairs else None,
    "old_climbed_rule": r(old_climbed.float().mean()) if stairs else None,
    "fail_counts": {"not_reached": int((~reach).sum()), "fell": int(fell_any.sum()), "not_facing": int((~facing).sum()),
                    "not_upright": int((~upright).sum()), "knock": int(knock_any.sum())},
    "geometry": {"sole_offset_m": r(sole_off), "first_riser": R0, "last_riser": RTOP, "tile_half": half},
    "thresholds": THRESHOLDS, "pelvis_h_min_limit_this_cell": r(hmin_lim),
    "upright_fail_parts": {"torso_tilt": int((tilt_t_cl >= TH["torso_tilt_max_deg"]).sum()), "pelvis_median": int((hp_med < TH["pelvis_h_median_min_m"]).sum()),
                           "pelvis_min": int((hp_min < hmin_lim).sum()), "pelvis_end": int((hp_end < TH["pelvis_h_end_min_m"]).sum())}, "h_flat_ref": H_FLAT,
  }
  notp = ~spass
  def hist(m):
    return {int(k): int(v) for k, v in zip(*torch.unique(tidx[m], return_counts=True))} if m.any() else {}
  res["robust"] = {
    "options": RX.opts(), "info": rinfo,
    "geometry": ({k: v for k, v in GEO.items() if k != "ris"} if GEO is not None else None),
    "risers_passed_by_pelvis_at_end_or_fall__fails": hist(notp),
    "risers_passed_at_fall": hist(fell_any),
    "risers_passed_not_reached_alive": hist(~reach & ~fell_any),
    "side_off_share": r(side_off.float().mean()) if GEO is not None else None,
    "stringer_touch_share": r(str_touch.float().mean()) if (GEO is not None and GEO["kind"] != "stage") else None,
    "stringer_peak_N_median_touchers": med(str_peak, str_touch) if (GEO is not None and GEO["kind"] != "stage") else None,
    "after_top_max_s_past_last_riser_p50_95": ((qs(s_after - RTOP, reach) or [None] * 3)[1:]) if stairs else None,
    "final_speed_p50_95_alive": (qs(spd_end, ~fell_any) or [None] * 3)[1:],
    "stood_at_end_share_of_reached": r(((spd_end < 0.15) & reach & ~fell_any).sum().float() / reach.sum().clamp(min=1).float()),
    "fell_after_reaching_share": r(fell_after.float().mean()),
    "goal_dist_end_median": med(cmd.goal_dist),
  }
  print("STRICT", json.dumps(res), flush=True)
  if E("EVAL_SAVE"):
    import numpy as np
    np.savez(E("EVAL_SAVE"), spass=spass.cpu().numpy(), base=base.cpu().numpy(), reach=reach.cpu().numpy(),
             fell=fell_any.cpu().numpy(), knocks=knocks.cpu().numpy(), peak=peak.cpu().numpy(),
             hp_min=hp_min.cpu().numpy(), hp_med=hp_med.cpu().numpy(), hp_end=hp_end.cpu().numpy(),
             tilt_t=tilt_t_cl.cpu().numpy(), face=face_cl_sh.cpu().numpy(), shin_share=shin_share.cpu().numpy(),
             vx=vx_mean.cpu().numpy(), yaw=yaw_mean.cpu().numpy(), path=path.cpu().numpy(), disp=disp_end.cpu().numpy())


if __name__ == "__main__":
  main()
