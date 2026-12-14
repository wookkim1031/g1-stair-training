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
  POSE_W=1.0         v6 normal-pose reward: mean over the 29 joints of exp(-((q - q_default)/std_j)^2), per second.
                     std_j loose for hip/knee/ankle pitch (stairs need them: 0.6/0.7/0.4), tight for hip roll/yaw,
                     ankle roll (0.15), waist (0.1-0.2), arms (shoulder 0.2-0.3, elbow 0.3, wrist 0.4). With a
                     still command (|v|+|wz| < 0.1) all std x POSE_STAND_SCALE (0.5): stand normally at the goal.
                     Replaces nothing; the stock `pose` term stays (it is near zero, ~0.003 per episode).
  TORQ_W=-2e-5       penalty sum of squared actuator torques (Nm^2), per second (joint load).
  ACC_W=-2.5e-7      penalty sum of squared joint accelerations ((rad/s^2)^2), per second (jerky balancing).
  TOE_GAP_W=-0.5     per landing (once, like KNOCK_W; landing = first foot contact after >= TOE_MIN_AIR=0.1 s in the air): ground height 5 cm ahead of the toe more than TOE_GAP_H
                     (0.03 m) above the sole at touchdown. Read from a down ray per foot (sensed one step later).
  EDGE_W=-0.5        v6, per landing (same landing rule as TOE_GAP_W): part of the sole hangs over a stair edge. Two down
                     rays per foot, under the front of the sole (EDGE_FRONT=0.08 m ahead of the foot site) and under the
                     heel (EDGE_BACK=0.08 m behind it). Bad if the ground under either point is more than EDGE_H
                     (0.03 m) below the sole at touchdown. With TOE_GAP_W it is the unsafe-stepping idea of Jiang et
                     al. 2026 (toe against a riser, or sole over an edge). Logs Metrics/edge_bad_share.
  Logs: Episode_Reward/<term>, Curriculum/terrain_levels/{knock_ep, shin_knock_ep, knocks_per_ep, mix_fell, mix_share},
  Metrics/knock_onsets_per_robot_s, Metrics/knock_robot_share_step, Metrics/pelvis_h_mean, Metrics/pelvis_pitch_deg_mean,
  Metrics/waist_near_limit_share, Metrics/toe_gap_bad_share.

v5 (every new switch is OFF by default; with none set, v5 = v4). Details and tests: ~/mj_stairs/v5/README.md.
  The training-noise switches carry a DR_ prefix and the terrain share is ST_SHARE, so they never collide with the
  evaluation switches of ~/mj_stairs/robust/robust_ext.py (ACT_DELAY_MS, SCAN_LAG_MS, SCAN_DROP, SCAN_BLIND, STRAIGHT).
  NO_LINVEL=1        actor observation without base_lin_vel (the critic keeps it: asymmetric actor-critic, mjlab
                     groups "actor"/"critic", rsl_rl obs_groups {"actor": ["actor"], "critic": ["critic"]}).
  OBS_HIST=k         actor proprioception (base_ang_vel, projected_gravity, joint_pos, joint_vel, actions, and
                     base_lin_vel if kept) with a history of k frames (mjlab history_length, term-major flattening).
  DR_ACT_DELAY_MS=a,b  action delay drawn once per episode, uniform integer in [a, b] ms rounded to 5 ms physics
                     sub-steps (mjlab actuator delay buffer, one shared lag for all joints of a robot).
  DR_SCAN_LAG_MS=a,b actor height scan delayed by a whole number of 20 ms control steps drawn once per episode in
                     [ceil(a/20), ceil(b/20)] (mjlab observation delay buffer). Critic: no lag.
  SCAN_NOISE=m       (v3, unchanged) uniform noise +-m on the actor scan.
  DR_SCAN_POSE=sxy,syaw_deg,sz  rigid pose error of the actor scan per episode (normal, sigmas), about the first riser
                     on the walking axis; DR_SCAN_POSE_P share of episodes (default 1). Uses a second ray sensor.
  DR_SCAN_DROP=p     each step a random share p of actor scan cells keeps its last shown value.
  DR_SCAN_BLIND=x0,x1  body-frame strip x0..x1 m (all y) of the actor scan filled with the ground height under the
                     pelvis; DR_SCAN_BLIND_P share of episodes (default 1).
  DR_RAMP_IT=a,b     v6: all DR_ robot errors start at zero and grow linearly to their full setting between training
                     iterations a and b (scale s): action-delay and scan-lag maximum lag x s (new episodes),
                     DR_SCAN_DROP x s, DR_SCAN_BLIND_P x s, DR_SCAN_POSE sigmas x s. Iteration = env step counter /
                     steps per iteration (restored on resume). Log Metrics/dr_scale.
  ASSIST=1           v6: torso helper force (Heyrman et al. 2026, "Watch Your Step"): an upward force on the torso of
                     ASSIST_F (0.5) x robot weight (327 N) x max(0, 1 - level / ASSIST_LV (4)), level = the robot's
                     terrain level. Fades to zero from level 4. Training only: the checks run without it.
                     Logs Metrics/assist_force_n.
  GAIT=1             v6: gait clock (periodic leg phase, as Lee et al. 2020 but as an input and a reward, not a
                     foot-path generator). Phase p = frac(GAIT_F x t), t = time in the episode, GAIT_F = 0.8 Hz
                     (one cycle = one left and one right step, so 1.6 steps per second). Left foot should be on the
                     ground for p < GAIT_STANCE (0.55), the right foot half a cycle later. Actor and critic get
                     [sin 2 pi p, cos 2 pi p] x moving, moving = command |v|+|wz| >= 0.1 (clock stops = zeros when
                     the command is still; then both feet should be down). Reward gait_contact (weight GAIT_W=1.0):
                     share of the two feet whose ground contact matches the clock, in [0, 1]. Logs
                     Metrics/gait_match. Swing height stays the stock foot_swing_height / foot_clearance terms.
  ADR=1              v6: automatic domain randomization (OpenAI 2019, Alg. 1), one range per robot error:
                     delay (motor command delay, 0..ADR_DELAY_MS=40), scan_lag (height grid age, 0..ADR_LAG_MS=100),
                     drop (share of grid cells holding an old value, 0..ADR_DROP=0.3), blind (grid strip from the
                     pelvis forward shown as flat ground, 0..ADR_BLIND_M=0.3 m), pose (rigid grid placement error,
                     sigmas ADR_POSE=0.02 m,2 deg,0.01 m). Range i = phi_i x full, phi_i starts at 0. Each episode
                     draws every error uniformly in [0, phi_i x full]. From ADR_START_IT (1000) on, a share ADR_TEST
                     (0.1) of resetting robots are edge testers: one random error i exactly at phi_i x full. After
                     ADR_M (40) tester episodes of error i: r = tester goal success / success of non-testers (EMA);
                     r >= ADR_T hi (0.9) widens phi_i by ADR_STEP (0.05), r <= lo (0.7) narrows it. Relative,
                     because the stair curriculum keeps absolute success near the robot's limit. phi is saved to
                     ./adr_state.json every 50 iterations and read back on start (resume). Logs Metrics/adr_*.
                     Sixth error noise (Heyrman et al. 2026 noise model): a vertical offset of the whole grid drawn
                     once per episode in +-(phi x ADR_OFF=0.05 m) and noise on every cell every step in
                     +-(phi x ADR_PT=0.10 m), both uniform.
                     Sets the DR_ delay/lag buffers itself; DR_RAMP_IT/DR_GATE are ignored.
  DR_GATE=lo,hi,step v6: success gate on top of DR_RAMP_IT (which then only sets the fastest allowed pace). Once
                     per iteration, with f = flat-ground goal success (EMA): f >= hi raises the scale by step,
                     f < lo lowers it by step, in between it holds; never above the DR_RAMP_IT value. Default
                     0.75,0.85,0.004. The gate value is not in the checkpoint: after a resume it climbs again from 0.
  ST_SHARE=s         share s of robots on new straight-stair columns (narrow with side drop or stringers/kerbs,
                     nosing, open risers, 2-step stage, long flights up to 17 rises), see the ST_* switches.
v7 (every new switch is OFF by default; with none set, v7 = v5/v6).
  FLIGHT_W=-5.0      no-jump penalty: 1 for every control step in which neither foot touches the ground, per second
                     (so 1 s of flight costs |FLIGHT_W|; full-speed progress pays 3.2 per s). Walking always has one
                     foot down, running and hopping do not. Logs Metrics/flight_share.
  ARM_LOCK=1         the policy cannot move the arms: the action scale of every shoulder, elbow and wrist joint is
                     set to 0, so their position targets stay at the default pose (the motors hold them there). The
                     action vector keeps its size. Used in training and in the checks. Logs Metrics/arm_err_rad.
  AIR_W=1.0          weight of the stock mjlab feet_air_time reward (0 in the stock G1 config): pays for swing phases
                     between 0.05 and 0.5 s, i.e. real steps instead of foot chatter.
  RED_P=0.3          red light (14 Dec): share of goal episodes in which the command drops to zero RED_N (2) times
                     for U(RED_T) (1-3) s, at random points of the way (15-85 % of the distance to the goal, so mostly
                     on the stair). While red: no progress pay, reward red_still (weight RED_W=1.0) for zero ground
                     speed and yaw rate, cost red_feet (RED_FOOT_W=-1.0) per foot off the ground. RED_AT=<m> (tests):
                     the first red starts after exactly that many metres instead.
  RESTEP_W=-0.2      place-once penalty (14 Dec): cost per touchdown in which a foot comes down within RESTEP_D m
                     (default 0.06, horizontal) of the place where the same foot last stood. Covers the short bounce
                     (contact lost for a few ms) and the real re-step on the same tread. A walking step moves the foot
                     much further, so walking is not penalised. Logs Metrics/restep_per_s and Metrics/touchdowns_per_s.
Run: python stairs_goal_task.py G1-Stairs-Goal --env.scene.num-envs 2048 ...
"""
import copy, json, math, os
from dataclasses import dataclass, field, replace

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
# ---- fixes of 12 Dec (all off by default) ----
KNEE_TERM_N = float(E("KNEE_TERM_N", "0"))   # >0: knee termination only above this force (N, mean of the 4 sub-steps), as in the strict check
TRACK_XY = E("TRACK_XY", "0") == "1"         # linear tracking without the vertical-speed error
ANG_W = E("ANG_W", "")                       # weight of the stock angular tracking term (default: W_TRACK)
KNOCK_ON = KNOCK_W != 0.0 or KNOCK_FW != 0.0 or PROMOTE_CLEAN or E("KNOCK_LOG", "0") == "1" or KNEE_TERM_N > 0
BODY_W = 327.0                              # G1 weight in N (33.3 kg)
STAND_W = float(E("STAND_W", "0.0"))
STAND_H = float(E("STAND_H", "0.73"))       # run O, flat, plain 0.5 m/s: median 0.729 (p10 0.712, p90 0.738)
STAND_STD = float(E("STAND_STD", "0.10"))
PELVIS_PITCH_W = float(E("PELVIS_PITCH_W", "0.0"))
PELVIS_PITCH_DEG = float(E("PELVIS_PITCH_DEG", "10.0"))
WAIST_LIMIT_W = float(E("WAIST_LIMIT_W", "0.0"))
WAIST_MARGIN_DEG = float(E("WAIST_MARGIN_DEG", "5.0"))
STRAIGHT_POSE = E("STRAIGHT_POSE", "0") == "1"
POSE_W = float(E("POSE_W", "0.0"))
POSE_STAND_SCALE = float(E("POSE_STAND_SCALE", "0.5"))
TORQ_W = float(E("TORQ_W", "0.0"))
ACC_W = float(E("ACC_W", "0.0"))
FLIGHT_W = float(E("FLIGHT_W", "0.0"))
ARM_LOCK = E("ARM_LOCK", "0") == "1"
AIR_W = float(E("AIR_W", "0.0"))
RESTEP_W = float(E("RESTEP_W", "0.0"))
RESTEP_D = float(E("RESTEP_D", "0.06"))
RED_P = float(E("RED_P", "0.0"))
RED_T = tuple(float(x) for x in E("RED_T", "1,3").split(","))
RED_N = int(E("RED_N", "2"))
RED_W, RED_FOOT_W = float(E("RED_W", "1.0")), float(E("RED_FOOT_W", "-1.0"))
RED_AT = float(E("RED_AT", "-1"))
CMD_MIX = float(E("CMD_MIX", "0.0"))
CMD_T = (float(E("CMD_T_MIN", "2.0")), float(E("CMD_T_MAX", "6.0")))
CMD_STOP, CMD_SPIN = float(E("CMD_STOP", "0.15")), float(E("CMD_SPIN", "0.15"))
CMD_V = (float(E("CMD_VMIN", "0.1")), float(E("CMD_VMAX", "0.8")))
YAW_W = float(E("YAW_W", "0.0"))
YAW_STD2 = float(E("YAW_STD2", "0.1"))
TRACK_STD = E("TRACK_STD", "")
TOE_GAP_W = float(E("TOE_GAP_W", "0.0"))
TOE_GAP_H = float(E("TOE_GAP_H", "0.03"))
EDGE_W = float(E("EDGE_W", "0.0"))
EDGE_H = float(E("EDGE_H", "0.03"))
EDGE_FRONT = float(E("EDGE_FRONT", "0.08"))
EDGE_BACK = float(E("EDGE_BACK", "0.08"))
TOE_MIN_AIR = float(E("TOE_MIN_AIR", "0.1"))   # swing must have lasted this long to count as a landing
TOE_AHEAD = 0.102 + 0.05                    # foot site -> toe tip is 0.102 m (toe at x=0.142 in the ankle frame), +5 cm
# ---- v5 switches (all off by default) ----
def _split(v):
  """Multi-value switches accept ',' or ':' (use ':' inside run_k5-style ARMS strings, which split on ',')."""
  return [x for x in v.replace(":", ",").replace("+", ",").split(",") if x != ""]


def _pair(name, default=None):
  """'a,b' or 'a:b' -> (a, b); 'b' -> (0, b); unset -> default."""
  v = E(name, "")
  if not v:
    return default
  p = [float(x) for x in _split(v)]
  return (0.0, p[0]) if len(p) == 1 else (p[0], p[1])


def _floats(name):
  v = E(name, "")
  return [float(x) for x in _split(v)] if v else None


NO_LINVEL = E("NO_LINVEL", "0") == "1"
OBS_HIST = int(E("OBS_HIST", "0"))
ACT_DELAY = _pair("DR_ACT_DELAY_MS")             # ms range, per episode
SCAN_LAG = _pair("DR_SCAN_LAG_MS")               # ms range, per episode
SCAN_POSE = _floats("DR_SCAN_POSE")              # sigma xy (m), sigma yaw (deg), sigma z (m)
if SCAN_POSE is not None:
  SCAN_POSE = (SCAN_POSE + [0.0, 0.0, 0.0])[:3]
SCAN_POSE_P = float(E("DR_SCAN_POSE_P", "1.0"))
SCAN_DROP = float(E("DR_SCAN_DROP", "0.0"))
SCAN_BLIND = _floats("DR_SCAN_BLIND")            # x0, x1 (m, body frame, yaw aligned, from the pelvis)
SCAN_BLIND_P = float(E("DR_SCAN_BLIND_P", "1.0"))
ADR = E("ADR", "0") == "1"
GAIT = E("GAIT", "0") == "1"
GAIT_F = float(E("GAIT_F", "0.8"))
GAIT_STANCE = float(E("GAIT_STANCE", "0.55"))
GAIT_W = float(E("GAIT_W", "1.0"))
ADR_NAMES = ("delay", "scan_lag", "drop", "blind", "pose", "noise")
ADR_OFF = float(E("ADR_OFF", "0.05"))
ADR_PT = float(E("ADR_PT", "0.10"))
ASSIST = E("ASSIST", "0") == "1"
ASSIST_F = float(E("ASSIST_F", "0.5"))
ASSIST_LV = float(E("ASSIST_LV", "4"))
ADR_DELAY_MS = float(E("ADR_DELAY_MS", "40"))
ADR_LAG_MS = float(E("ADR_LAG_MS", "100"))
ADR_DROP = float(E("ADR_DROP", "0.3"))
ADR_BLIND_M = float(E("ADR_BLIND_M", "0.3"))
ADR_POSE = ((_floats("ADR_POSE") or []) + [0.02, 2.0, 0.01][len(_floats("ADR_POSE") or []):])[:3]
ADR_START_IT = float(E("ADR_START_IT", "1000"))
ADR_TEST = float(E("ADR_TEST", "0.1"))
ADR_M = int(E("ADR_M", "40"))
ADR_STEP = float(E("ADR_STEP", "0.05"))
ADR_T = _pair("ADR_T", (0.7, 0.9))
ADR_MS = {"ph": 5.0, "dt": 20.0}                 # physics / control step in ms, set in make()
if ADR:   # buffers and sensor paths at full size; the per-robot values come from the ADR state
  ACT_DELAY, SCAN_LAG = (0.0, ADR_DELAY_MS), (0.0, ADR_LAG_MS)
  SCAN_POSE, SCAN_POSE_P = list(ADR_POSE), 1.0
  SCAN_DROP, SCAN_BLIND, SCAN_BLIND_P = ADR_DROP, [0.0, ADR_BLIND_M], 1.0
DR_RAMP = _pair("DR_RAMP_IT")                   # iterations: robot errors from 0 (at a) to full (at b)


DR_GATE = _floats("DR_GATE")                     # lo, hi, step on flat-ground goal success
if DR_GATE is not None:
  DR_GATE = (DR_GATE + [0.75, 0.85, 0.004][len(DR_GATE):])[:3]


def dr_time_scale(env):
  if DR_RAMP is None:
    return 1.0
  a, b = DR_RAMP
  it = env.common_step_counter / RL.num_steps_per_env
  return min(max((it - a) / max(b - a, 1e-9), 0.0), 1.0)


def dr_scale(env):
  if DR_GATE is None:
    return dr_time_scale(env)
  return getattr(env, "_dr_gate", 0.0)


SCAN_CLASS = SCAN_POSE is not None or SCAN_DROP > 0 or SCAN_BLIND is not None
STRAIGHT = float(E("ST_SHARE", "0.0"))        # share of robots on straight-stair columns
ST_ON = STRAIGHT > 0
ST_KINDS = tuple(_split(E("ST_KINDS", "narrow_up,narrow_down,stage_up,stage_down,long_up,long_down")))
ST_WEIGHTS = [float(x) for x in _split(E("ST_WEIGHTS", ",".join(["1"] * len(ST_KINDS))))]
assert len(ST_WEIGHTS) == len(ST_KINDS) and all(k.split("_")[0] in ("narrow", "stage", "long") and k.split("_")[-1] in ("up", "down")
                                                for k in ST_KINDS), (ST_KINDS, ST_WEIGHTS)
ST_COPIES = int(E("ST_COPIES", "2"))          # columns per kind (each column = 10 tiles with own random draws)
ST_H = _pair("ST_H", (HMIN, HMAX))   # riser height range over the difficulty levels (default = STAIR_HMIN,STAIR_HMAX)
ST_W = _pair("ST_W", (0.8, 1.3))              # clear width of narrow stairs (m)
ST_WIDE_P = float(E("ST_WIDE_P", "0.2"))      # share of straight tiles that are full tile width (no side drop)
ST_SIDE_P = float(E("ST_SIDE_P", "0.5"))      # share of narrow tiles with stringers/kerbs (else open drop to the floor)
ST_SIDE_H = _pair("ST_SIDE_H", (0.03, 0.15))  # stringer/kerb top above the tread (m)
ST_NOSE_P = float(E("ST_NOSE_P", "0.5"))
ST_NOSE_MAX = float(E("ST_NOSE_MAX", "0.02"))
ST_OPEN_P = float(E("ST_OPEN_P", "0.3"))
ST_PLATE = float(E("ST_PLATE", "0.035"))      # tread plate thickness (open risers, nosing)
ST_GOING = _pair("ST_GOING", (0.27, 0.32))
ST_NARROW_N = tuple(int(x) for x in _split(E("ST_NARROW_N", "3,8")))
ST_LONG_N = tuple(int(x) for x in _split(E("ST_LONG_N", "9,17")))
ST_SPAWN_Y = float(E("ST_SPAWN_Y", "0.1"))    # lateral spawn range on straight tiles (+-, m)
ST_XS = 1.0                                   # spawn origin: 1.0 m from the tile's -x edge
NEVER = 10 ** 9                               # delay buffers: draw the lag once after each reset, then hold it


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
    # red light: command forced to zero for a while at random points of the way
    self.red = torch.zeros(n, dtype=torch.bool, device=d)
    self.red_frac = torch.full((n, max(RED_N, 1)), 1e9, device=d)   # share of the way at which red k starts
    self.red_k = torch.zeros(n, dtype=torch.long, device=d)          # reds started this episode
    self.red_left = torch.zeros(n, device=d)                         # seconds of red left
    if CMD_MIX > 0:
      self.mix_cmd = torch.zeros(n, 3, device=d)
      self.mix_kind = torch.zeros(n, dtype=torch.long, device=d)    # 0 stop, 1 spin, 2 forward straight, 3 forward + turn
      self.mix_timer = torch.zeros(n, device=d)
      self.ema_x["mix_fell"] = torch.zeros((), device=d)
      self.ema_x["mix_share"] = torch.zeros((), device=d)
    # v5: per-env goal distance and first-riser distance (pyramid: GOAL_R and platform/2 = 1.5 m)
    self.goal_r = torch.full((n,), GOAL_R, device=d)
    self.first_r = torch.full((n,), 1.5, device=d)
    self.st = torch.zeros(n, dtype=torch.bool, device=d)
    if ST_ON:
      gen = env.scene.terrain.cfg.terrain_generator
      cols = list(gen.sub_terrains.values())
      R, F = torch.zeros(gen.num_rows, len(cols), device=d), torch.full((gen.num_rows, len(cols)), 1.5, device=d)
      self.st_col = torch.zeros(len(cols), dtype=torch.bool, device=d)
      self.col_kind = torch.full((len(cols),), -1, dtype=torch.long, device=d)
      for c, sc in enumerate(cols):
        if isinstance(sc, StraightStairsV5Cfg):
          meta = sc.meta[-gen.num_rows:]
          assert len(meta) == gen.num_rows, (c, len(sc.meta))
          self.st_col[c] = True
          self.col_kind[c] = ST_KINDS.index(sc.kind)
          for r, m in enumerate(meta):
            R[r, c], F[r, c] = m["R"], m["first"]
      self.st_R, self.st_F = R, F
      if E("ST_PRINT", "1") == "1":
        for c, sc in enumerate(cols):
          if isinstance(sc, StraightStairsV5Cfg):
            for r, m in enumerate(sc.meta[-gen.num_rows:]):
              print("V5TILE", json.dumps({"col": c, "row": r, **m}), flush=True)
      self.ema_st = torch.zeros(len(ST_KINDS), device=d)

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
    if RED_P > 0:
      m_ = len(env_ids)
      fr = torch.empty(m_, RED_N, device=self.device).uniform_(0.15, 0.85).sort(dim=1).values
      off = (torch.rand(m_, device=self.device) >= RED_P) | self.mix[env_ids]
      fr[off] = 1e9
      self.red_frac[env_ids] = fr
      self.red[env_ids] = False; self.red_k[env_ids] = 0; self.red_left[env_ids] = 0.0
    if ST_ON:   # v5: straight tiles: goal on the tile's +x axis, 0.5 m past the last riser
      ter = self._env.scene.terrain
      lv, ty = ter.terrain_levels[env_ids], ter.terrain_types[env_ids]
      s_ = self.st_col[ty]
      self.st[env_ids] = s_
      self.goal_r[env_ids] = torch.where(s_, self.st_R[lv, ty], torch.full_like(self.goal_r[env_ids], GOAL_R))
      self.first_r[env_ids] = torch.where(s_, self.st_F[lv, ty], torch.full_like(self.first_r[env_ids], 1.5))
      self.goal_angle[env_ids] = torch.where(s_, torch.zeros_like(self.goal_angle[env_ids]), self.goal_angle[env_ids])

  def _update_command(self, env_ids=None):
    del env_ids
    c, s = torch.cos(self.goal_angle), torch.sin(self.goal_angle)
    k = GOAL_R / torch.maximum(c.abs(), s.abs())
    if ST_ON:
      k = torch.where(self.st, self.goal_r, k)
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
    if RED_P > 0:
      trav = k - dist
      thr = self.red_frac.gather(1, self.red_k.clamp(max=RED_N - 1)[:, None]).squeeze(1) * k
      if RED_AT >= 0:
        thr = torch.where((self.red_k == 0) & (thr < 1e8), torch.full_like(thr, RED_AT), thr)
      start = ~self.red & (self.red_k < RED_N) & (trav >= thr) & (dist > ARRIVE)
      ns = int(start.sum())
      if ns:
        self.red_left[start] = torch.empty(ns, device=self.device).uniform_(*RED_T)
        self.red_k[start] += 1
        self.red |= start
      self.red &= self.red_left > 0
      self.red_left -= self._env.step_dt
      self.vel_command_b[self.red] = 0.0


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


class edge_step:
  """Once per landing: ground under the front of the sole or under the heel more than EDGE_H below the sole."""

  def __init__(self, cfg, env):
    self.pending = torch.zeros(env.num_envs, 2, dtype=torch.bool, device=env.device)

  def __call__(self, env):
    rs = env.scene["edge_probe"].data
    gz = rs.hit_pos_w[:, :, 2].view(env.num_envs, 2, 2)                    # [B, foot, front/heel]
    hit = (rs.distances >= 0).view(env.num_envs, 2, 2)
    sz = env.scene["robot"].data.site_pos_w[:, _feet_sites(env), 2]
    low = (~hit) | (sz[:, :, None] - gz > EDGE_H)
    bad = self.pending & low.any(dim=2)
    env.extras["log"]["Metrics/edge_bad_share"] = bad.sum() / self.pending.sum().clamp(min=1)
    fs = env.scene["feet_ground_contact"]
    self.pending = fs.compute_first_contact(dt=env.step_dt) & (fs.data.last_air_time > TOE_MIN_AIR)
    return bad.float().sum(dim=1) / env.step_dt

  def reset(self, env_ids):
    self.pending[env_ids] = False


POSE_STD = ((r".*hip_pitch.*", 0.6), (r".*hip_roll.*", 0.15), (r".*hip_yaw.*", 0.15), (r".*knee.*", 0.7),
            (r".*ankle_pitch.*", 0.4), (r".*ankle_roll.*", 0.15), (r".*waist_yaw.*", 0.2), (r".*waist_roll.*", 0.1),
            (r".*waist_pitch.*", 0.15), (r".*shoulder_pitch.*", 0.3), (r".*shoulder_roll.*", 0.2),
            (r".*shoulder_yaw.*", 0.2), (r".*elbow.*", 0.3), (r".*wrist.*", 0.4))


class torso_assist:
  """v6: bookkeeping term (returns 0) that writes the upward helper force on the torso for the next physics steps."""

  def __init__(self, cfg, env):
    robot = env.scene["robot"]
    self.bid = [robot.body_names.index("torso_link")]
    self.f = torch.zeros(env.num_envs, 1, 3, device=env.device)

  def __call__(self, env):
    lv = env.scene.terrain.terrain_levels.float()
    fz = ASSIST_F * 327.1 * (1.0 - lv / ASSIST_LV).clamp(0.0, 1.0)
    self.f[:, 0, 2] = fz
    env.scene["robot"].data.write_external_wrench(self.f, None, body_ids=self.bid)
    env.extras["log"]["Metrics/assist_force_n"] = fz.mean()
    return torch.zeros(env.num_envs, device=env.device)


def _gait_state(env):
  """Phase in [0, 1) and moving flag (command not still) per robot."""
  t = env.episode_length_buf.float() * env.step_dt
  p = torch.frac(GAIT_F * t)
  cmd = env.command_manager.get_command("twist")
  moving = ((cmd[:, :2].norm(dim=1) + cmd[:, 2].abs()) >= 0.1).float()
  return p, moving


def gait_clock(env):
  p, moving = _gait_state(env)
  a = 2.0 * math.pi * p
  return torch.stack((torch.sin(a), torch.cos(a)), dim=1) * moving[:, None]


def gait_contact(env):
  """Share of the two feet whose ground contact matches the clock (both down when the command is still)."""
  p, moving = _gait_state(env)
  want_l = p < GAIT_STANCE
  want_r = torch.frac(p + 0.5) < GAIT_STANCE
  want = torch.stack((want_l, want_r), dim=1) | (moving[:, None] < 0.5)
  c = env.scene["feet_ground_contact"].data.found > 0          # [N, 2] left, right (site order)
  r = (c == want).float().mean(dim=1)
  env.extras["log"]["Metrics/gait_match"] = r.mean()
  return r


class normal_pose:
  """v6: mean over joints of exp(-((q - q_default)/std_j)^2); tighter (x POSE_STAND_SCALE) when the command is still."""

  def __init__(self, cfg, env):
    import re
    robot = env.scene["robot"]
    self.ref = robot.data.default_joint_pos.clone()
    std = torch.full((len(robot.joint_names),), 0.3, device=env.device)
    for i, n in enumerate(robot.joint_names):
      for pat, v in POSE_STD:
        if re.fullmatch(pat, n):
          std[i] = v
          break
    self.std = std
    self.arm = torch.tensor([any(k in n for k in ("shoulder", "elbow", "wrist")) for n in robot.joint_names],
                            device=env.device)
    print("POSE_W std", {n: round(float(std[i]), 2) for i, n in enumerate(robot.joint_names)}, flush=True)

  def __call__(self, env, command_name):
    robot = env.scene["robot"]
    cmd = env.command_manager.get_command(command_name)
    still = ((cmd[:, :2].norm(dim=1) + cmd[:, 2].abs()) < 0.1).float()
    std = self.std[None, :] * (1.0 + still * (POSE_STAND_SCALE - 1.0))[:, None]
    d = robot.data.joint_pos - self.ref
    log = env.extras["log"]
    log["Metrics/pose_arm_err_rad"] = d[:, self.arm].abs().mean()
    log["Metrics/pose_leg_err_rad"] = d[:, ~self.arm].abs().mean()
    return torch.exp(-(d / std) ** 2).mean(dim=1)

  def reset(self, env_ids):
    pass


def torque_l2(env):
  f = env.scene["robot"].data.actuator_force
  v = (f ** 2).sum(dim=1)
  env.extras["log"]["Metrics/torque_rms_nm"] = (v.mean() / f.shape[1]).sqrt()
  return v


def flight_pen(env):
  c = env.scene["feet_ground_contact"].data.found > 0
  v = (~c.any(dim=1)).float()
  env.extras["log"]["Metrics/flight_share"] = v.mean()
  return v


class restep:
  """v7: count touchdowns in which a foot comes down where it last stood (bounce or re-step on the same spot).

  Returns count/dt, so the weight is the cost per such touchdown.
  """

  def __init__(self, cfg, env):
    self.prev = torch.zeros(env.num_envs, 2, dtype=torch.bool, device=env.device)   # in contact at the last step
    self.have = torch.zeros(env.num_envs, 2, dtype=torch.bool, device=env.device)   # a stance position is stored
    self.xy = torch.zeros(env.num_envs, 2, 2, device=env.device)                    # where the foot last stood

  def __call__(self, env):
    c = env.scene["feet_ground_contact"].data.found > 0
    xy = env.scene["robot"].data.site_pos_w[:, _feet_sites(env), :2]
    land = c & ~self.prev
    bad = land & self.have & ((xy - self.xy).norm(dim=2) < RESTEP_D)
    env.extras["log"]["Metrics/restep_per_s"] = bad.float().sum(dim=1).mean() / env.step_dt
    env.extras["log"]["Metrics/touchdowns_per_s"] = land.float().sum(dim=1).mean() / env.step_dt
    self.xy = torch.where(c[..., None], xy, self.xy); self.have |= c; self.prev = c
    return bad.float().sum(dim=1) / env.step_dt

  def reset(self, env_ids):
    self.prev[env_ids] = False; self.have[env_ids] = False


class arm_lock:
  """v7: zero action scale on the arm joints (targets stay at the default pose). Returns 0 (bookkeeping term)."""

  def __init__(self, cfg, env):
    robot = env.scene["robot"]
    term = env.action_manager.get_term("joint_pos")
    names = list(term.target_names)
    idx = [i for i, n in enumerate(names) if any(k in n for k in ("shoulder", "elbow", "wrist"))]
    sc = term._scale
    if not torch.is_tensor(sc):
      sc = torch.full((env.num_envs, len(names)), float(sc), device=env.device)
    sc = sc.clone(); sc[:, idx] = 0.0
    term._scale = sc
    self.arm = torch.tensor([any(k in n for k in ("shoulder", "elbow", "wrist")) for n in robot.joint_names],
                            device=env.device)
    self.ref = robot.data.default_joint_pos.clone()
    print("ARM_LOCK joints", [names[i] for i in idx], flush=True)

  def __call__(self, env):
    d = env.scene["robot"].data.joint_pos - self.ref
    env.extras["log"]["Metrics/arm_err_rad"] = d[:, self.arm].abs().mean()
    return torch.zeros(env.num_envs, device=env.device)

  def reset(self, env_ids):
    pass


def joint_acc_l2(env):
  a = env.scene["robot"].data.joint_acc
  v = (a ** 2).sum(dim=1)
  env.extras["log"]["Metrics/joint_acc_rms"] = (v.mean() / a.shape[1]).sqrt()
  return v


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
  if KNEE_TERM_N > 0:
    fh = torch.norm(env.scene["knock_ground"].data.force_history, dim=-1)          # [B, bodies, sub-steps], this step
    g = torch.stack([fh[:, i].amax(dim=1) for i in t.kidx[:2]], dim=1)             # [B, 2 knees, sub-steps]
    hit = g.mean(dim=-1).amax(dim=1) > KNEE_TERM_N
  else:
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
  if RED_P > 0:
    out = out * ~t.red      # red light: moving on pays nothing
  return out


def red_still(env, command_name):
  """Red light: stand still (no ground speed, no yaw rate) while the command is forced to zero."""
  t = env.command_manager.get_term(command_name)
  d = env.scene["robot"].data
  v = torch.norm(d.root_link_lin_vel_w[:, :2], dim=1)
  r = t.red.float()
  log = env.extras["log"]
  log["Metrics/red_share"] = r.mean()
  log["Metrics/red_speed"] = (v * r).sum() / r.sum().clamp(min=1.0)
  return r * _kern(v, 0.2) * _kern(d.root_link_ang_vel_w[:, 2].abs(), 0.5)


def red_feet(env, command_name):
  """Red light: number of feet off the ground while the command is forced to zero."""
  t = env.command_manager.get_term(command_name)
  c = env.scene["feet_ground_contact"].data.found > 0
  return t.red.float() * (~c).float().sum(dim=1)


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


def track_lin_xy(env, std, command_name, **kw):
  """Stock linear tracking kernel without the vertical-speed error (a climbing robot has to move up)."""
  cmd = env.command_manager.get_command(command_name)
  v = env.scene["robot"].data.root_link_lin_vel_b
  return torch.exp(-torch.sum(torch.square(cmd[:, :2] - v[:, :2]), dim=1) / std**2)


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
  half = 0.5 * (t.goal_r[env_ids] if ST_ON else GOAL_R)   # v5: straight tiles have their own goal distance
  move_down = torch.where(mix, fell, (dist > half) & counted & ~move_up)
  goal_ep = counted & ~mix
  if ADR and _ADR is not None:
    _ADR.record(env_ids, goal_ep, move_up)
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
      if ST_ON:
        kd = t.col_kind[types]
        for i in range(len(ST_KINDS)):
          m = goal_ep & (kd == i)
          if m.any():
            t.ema_st[i] = 0.95 * t.ema_st[i] + 0.05 * move_up[m].float().mean()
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
  if ST_ON:   # v5: per straight kind (all copies of a kind together)
    kd = t.col_kind[terrain.terrain_types]
    for i, name in enumerate(ST_KINDS):
      m = kd == i
      if m.any():
        out["st_" + name] = levels[m].mean()
      out["reached_st_" + name] = t.ema_st[i]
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


@dataclass
class _FrontBack:
  """Ray pattern: two vertical rays per frame, under the front of the sole and under the heel."""

  def generate_rays(self, mj_model, device):
    del mj_model
    return (torch.tensor([[EDGE_FRONT, 0.0, 0.5], [-EDGE_BACK, 0.0, 0.5]], device=device),
            torch.tensor([[0.0, 0.0, -1.0], [0.0, 0.0, -1.0]], device=device))


# ================================================================ v5: straight stairs
from mjlab.terrains.terrain_generator import SubTerrainCfg


@dataclass(kw_only=True)
class StraightStairsV5Cfg(SubTerrainCfg):
  """Straight flight along the tile's +x axis, centred in y. One random draw per tile (rng of the generator).

  Tile frame: x, y in [0, size]. Floor top at z = 0 over the whole tile. Spawn origin at x = ST_XS (1.0 m),
  y = centre; first riser START_D ahead (1.0 m for long flights, 1.5 m otherwise, like the pyramid tiles).
  up:   floor -> N risers -> landing at N*h (stage: stage_w wide, 2.5 m deep, floor behind; else full tile width
        up to the +x edge).
  down: start plateau at N*h (stage: stage_w wide, 2.5 m deep; else full width from the -x edge) -> N risers -> floor.
  Treads 1..N-1 between the risers, clear width W (wide tiles: full tile width). Closed risers: solid blocks to the
  floor. Open risers: plates of ST_PLATE thickness with nothing below. Nosing: the tread top overhangs the riser line
  by `nos` toward the lower side, as a plate of ST_PLATE thickness (undercut below). Sides (narrow tiles): either a
  drop to the floor, or stringers/kerbs 5 cm wide just outside the clear width, top side_h above each tread, from
  0.3 m below the tread (stepped, as in ~/mj_stairs/robust/robust_ext.py).
  Goal (GoalCommand): 0.5 m past the last riser on the +x axis. meta[] keeps one dict per generated tile (rows in order).
  """
  kind: str = "narrow_up"
  meta: list = field(default_factory=list)

  def function(self, difficulty, spec, rng):
    import mujoco
    import numpy as np
    from mjlab.terrains.terrain_generator import TerrainGeometry, TerrainOutput
    body = spec.body("terrain")
    Lx, Ly = self.size
    yc = Ly / 2
    up = self.kind.endswith("_up")
    base = self.kind.split("_")[0]
    h = ST_H[0] + difficulty * (ST_H[1] - ST_H[0])
    # fixed draw order (every draw is made whether used or not)
    u = rng.random(8)
    g = ST_GOING[0] + u[0] * (ST_GOING[1] - ST_GOING[0])
    n_narrow = int(rng.integers(ST_NARROW_N[0], ST_NARROW_N[1] + 1))
    n_long = int(rng.integers(ST_LONG_N[0], ST_LONG_N[1] + 1))
    N = 2 if base == "stage" else (n_long if base == "long" else n_narrow)
    start_d = 1.0 if base == "long" else 1.5
    x0 = ST_XS + start_d
    # goal at last riser + 0.5 m must leave the 0.4 m arrival circle 5 cm inside the tile
    nmax = int(math.floor((Lx - 0.95 - x0) / g + 1e-9)) + 1
    clipped = N > nmax
    N = min(N, nmax)
    wide = u[1] < ST_WIDE_P
    W = Ly if wide else ST_W[0] + u[2] * (ST_W[1] - ST_W[0])
    side = (not wide) and u[3] < ST_SIDE_P
    side_h = ST_SIDE_H[0] + u[4] * (ST_SIDE_H[1] - ST_SIDE_H[0]) if side else 0.0
    nos = (u[5] * ST_NOSE_MAX) if u[6] < ST_NOSE_P else 0.0
    opn = u[7] < ST_OPEN_P
    stage_w = float(rng.uniform(2.0, 4.0))
    stage_d = 2.5
    pl = ST_PLATE
    ris = [x0 + k * g for k in range(N)]
    top = (lambda k: k * h) if up else (lambda k: (N - k) * h)
    wy = (0.0, Ly) if wide else (yc - W / 2, yc + W / 2)
    geoms = []

    def box(xa, xb, ya, yb, za, zb, color=(0.6, 0.6, 0.6, 1.0)):
      if xb - xa < 1e-4 or yb - ya < 1e-4 or zb - za < 1e-4:
        return
      gm = body.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, size=((xb - xa) / 2, (yb - ya) / 2, (zb - za) / 2),
                         pos=((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2))
      geoms.append(TerrainGeometry(geom=gm, color=color))

    EPS = 0.001
    SEAM = 0.002 if nos > 0 else 0.0   # nose plate overlaps the tread block by 2 mm: no seam for rays on the top face
    TC, NC, SC = (0.8, 0.5, 0.3, 1.0), (0.9, 0.3, 0.2, 1.0), (0.2, 0.2, 0.2, 1.0)
    box(0.0, Lx, 0.0, Ly, -1.0, 0.0)                                           # floor
    if up:
      for k in range(1, N):
        z, xa, xb = top(k), ris[k - 1], ris[k]
        if opn:
          box(xa - nos, xb + EPS, *wy, max(z - pl, 0.0), z, TC)
        else:
          box(xa, xb + EPS, *wy, 0.0, z, TC)     # 1 mm under the next (higher) block: no seam at the riser line
          box(xa - nos, xa + SEAM, *wy, max(z - pl, 0.0), z, NC)
      zl = top(N)
      x1 = min(ris[-1] + stage_d, Lx) if base == "stage" else Lx
      lw = (yc - stage_w / 2, yc + stage_w / 2) if base == "stage" else (0.0, Ly)
      box(ris[-1], x1, *lw, 0.0, zl, TC)                                        # landing / stage
      box(ris[-1] - nos, ris[-1] + SEAM, *wy, max(zl - pl, 0.0), zl, NC)
    else:
      zp = top(0)
      xp = max(ris[0] - stage_d, 0.0) if base == "stage" else 0.0
      pw = (yc - stage_w / 2, yc + stage_w / 2) if base == "stage" else (0.0, Ly)
      box(xp, ris[0], *pw, 0.0, zp, TC)                                         # start plateau / stage
      box(ris[0] - SEAM, ris[0] + nos, *wy, max(zp - pl, 0.0), zp, NC)
      for k in range(1, N):
        z, xa, xb = top(k), ris[k - 1], ris[k]
        if opn:
          box(xa - EPS, xb + nos, *wy, max(z - pl, 0.0), z, TC)
        else:
          box(xa - EPS, xb, *wy, 0.0, z, TC)
          box(xb - SEAM, xb + nos, *wy, max(z - pl, 0.0), z, NC)
    if side:
      for k in range(N):
        xa = ris[k - 1] if k > 0 else ris[0] - 0.3
        z = top(k)
        for y0 in (yc + W / 2, yc - W / 2 - 0.05):
          box(xa, ris[k], y0, y0 + 0.05, max(z - 0.3, 0.0), z + side_h, SC)
    z0 = 0.0 if up else top(0)
    self.meta.append(dict(kind=self.kind, up=up, N=N, h=round(h, 4), going=round(g, 4), nosing=round(nos, 4),
                          W=round(W, 3), wide=bool(wide), side=bool(side), side_h=round(side_h, 3), open=bool(opn),
                          stage_w=round(stage_w, 2), first=start_d, R=ris[-1] + 0.5 - ST_XS,
                          last_riser_x=ris[-1], clipped=bool(clipped), difficulty=round(difficulty, 3)))
    return TerrainOutput(origin=np.array([ST_XS, yc, z0]), geometries=geoms)


def reset_root_v5(env, env_ids, **kw):
  """reset_root_state_uniform, but robots on straight tiles spawn within +-ST_SPAWN_Y of the stair centre line."""
  from mjlab.tasks.velocity import mdp as vmdp
  if env_ids is None:
    env_ids = torch.arange(env.num_envs, device=env.device)
  st = env.scene.terrain.terrain_types[env_ids] >= len(KEEP)
  if (~st).any():
    vmdp.reset_root_state_uniform(env, env_ids[~st], **kw)
  if st.any():
    pr = dict(kw["pose_range"])
    pr["y"] = (-ST_SPAWN_Y, ST_SPAWN_Y)
    vmdp.reset_root_state_uniform(env, env_ids[st], **{**kw, "pose_range": pr})


# ================================================================ v6: automatic domain randomization
class AdrState:
  def __init__(self, n, d):
    k = len(ADR_NAMES)
    self.d, self.k = d, k
    self.phi = [0.0] * k
    self.buf = [[] for _ in range(k)]
    self.last_r = [float("nan")] * k
    self.base = 0.5
    self.tester = torch.full((n,), -1, dtype=torch.long, device=d)
    self.frac = torch.zeros(n, k, device=d)
    self.lag_act = torch.zeros(n, dtype=torch.long, device=d)
    self.lag_scan = torch.zeros(n, dtype=torch.long, device=d)
    self.off = torch.zeros(n, device=d)
    self.patched = set()
    self.path = os.path.join(os.getcwd(), "adr_state.json")
    if os.path.exists(self.path) and len(json.load(open(self.path))["phi"]) == k:
      j = json.load(open(self.path))
      self.phi, self.base = [float(x) for x in j["phi"]], float(j["base"])
      print("ADR state loaded", self.path, dict(zip(ADR_NAMES, self.phi)), flush=True)

  def save(self):
    json.dump({"names": ADR_NAMES, "phi": self.phi, "base": self.base, "last_r": self.last_r}, open(self.path, "w"))

  def sample(self, env, env_ids):
    m = len(env_ids)
    if m == 0:
      return
    d, k = self.d, self.k
    phi = torch.tensor(self.phi, device=d)
    u = torch.rand(m, k, device=d) * phi[None, :]
    on = env.common_step_counter >= ADR_START_IT * RL.num_steps_per_env
    test = (torch.rand(m, device=d) < ADR_TEST) & on
    cond = torch.randint(0, k, (m,), device=d)
    rows = test.nonzero().squeeze(-1)
    u[rows, cond[rows]] = phi[cond[rows]]
    self.frac[env_ids] = u
    self.tester[env_ids] = torch.where(test, cond, torch.full_like(cond, -1))
    self.lag_act[env_ids] = torch.round(u[:, 0] * ADR_DELAY_MS / ADR_MS["ph"]).long()
    self.lag_scan[env_ids] = torch.round(u[:, 1] * ADR_LAG_MS / ADR_MS["dt"]).long()
    self.off[env_ids] = (torch.rand(m, device=d) * 2.0 - 1.0) * u[:, 5] * ADR_OFF

  def record(self, env_ids, goal_ep, success):
    tc = self.tester[env_ids]
    mb = goal_ep & (tc < 0)
    if mb.any():
      self.base = 0.98 * self.base + 0.02 * float(success[mb].float().mean())
    for i in range(self.k):
      mi = goal_ep & (tc == i)
      if mi.any():
        self.buf[i].extend(success[mi].float().tolist())
      if len(self.buf[i]) >= ADR_M:
        r = (sum(self.buf[i]) / len(self.buf[i])) / max(self.base, 1e-3)
        self.buf[i] = []
        self.last_r[i] = r
        if r >= ADR_T[1]:
          self.phi[i] = min(1.0, self.phi[i] + ADR_STEP)
        elif r <= ADR_T[0]:
          self.phi[i] = max(0.0, self.phi[i] - ADR_STEP)
    self.tester[env_ids] = -1

  def patch(self, env):
    """Delay buffers draw each robot's lag from the ADR state (at the first step after its reset)."""
    robot = env.scene["robot"]
    found = []
    for a in getattr(robot, "actuators", None) or getattr(robot, "_actuators", []):
      b = getattr(a, "_delay_buffer", None)
      if b is not None:
        found.append((b, "act"))
    om = getattr(env, "observation_manager", None)
    ob = getattr(om, "_group_obs_term_delay_buffer", {}).get("actor", {}).get("height_scan") if om else None
    if ob is not None:
      found.append((ob, "scan"))
    for b, kind in found:
      if id(b) in self.patched:
        continue
      self.patched.add(id(b))
      src = self.lag_act if kind == "act" else self.lag_scan
      b._sample_lags = (lambda bb, t: (lambda mask: t.clamp(0, bb.max_lag)))(b, src)
      print("ADR patched delay buffer", kind, "max_lag", b.max_lag, flush=True)


_ADR = None


def adr_get(env):
  global _ADR
  if _ADR is None:
    _ADR = AdrState(env.num_envs, env.device)
  return _ADR


# ================================================================ v5: actor height scan with sensor errors
class actor_scan:
  """Actor height scan (metres, before noise/scale) with optional per-episode pose error, held dropouts and a blind strip.

  The critic keeps its own clean term on the untouched sensor `terrain_scan`.
  SCAN_POSE: the actor reads a second ray sensor `terrain_scan_actor` (same pattern). Before its ray cast, the world
  ray start points are moved by the inverse of a rigid map error drawn once per episode (along/side ~ N(0, sxy),
  yaw ~ N(0, syaw) about the first riser on the walking axis, as in robust_ext.py; vertical ~ N(0, sz) subtracted from
  the heights), for a share SCAN_POSE_P of episodes.
  SCAN_DROP: each step a share p of cells keeps the value it showed last step (fresh after a reset).
  SCAN_BLIND: cells with body-frame x in [x0, x1] show the ground height under the pelvis (the centre cell).
  """

  def __init__(self, cfg, env):
    self.env = env
    n, d = env.num_envs, env.device
    self.sname = cfg.params["sensor_name"]
    self.ea, self.el, self.ey, self.ez = (torch.zeros(n, device=d) for _ in range(4))
    self.blind_on = torch.zeros(n, dtype=torch.bool, device=d)
    self.fresh = torch.ones(n, dtype=torch.bool, device=d)
    self.shown = None
    self.step = -1
    self.ctr = None
    self.bmask = None
    if SCAN_POSE is not None:
      ts = env.scene[self.sname]
      orig = ts.prepare_rays

      def prep():
        orig()
        import warp as wp
        cmd = env.command_manager.get_term("twist") if hasattr(env, "command_manager") else None
        if cmd is None:
          return
        ga = cmd.goal_angle
        uu = torch.stack((torch.cos(ga), torch.sin(ga)), dim=1)
        pp = torch.stack((-uu[:, 1], uu[:, 0]), dim=1)
        piv = env.scene.env_origins[:, :2] + cmd.first_r[:, None] * uu
        e = self.ea[:, None] * uu + self.el[:, None] * pp
        B, Nr = env.num_envs, ts._num_rays
        pnt = wp.to_torch(ts._ray_pnt).view(B, Nr, 3)
        w = pnt[..., :2] - piv[:, None, :] - e[:, None, :]
        c, s = torch.cos(-self.ey)[:, None], torch.sin(-self.ey)[:, None]
        pnt[..., :2] = torch.stack((c * w[..., 0] - s * w[..., 1], s * w[..., 0] + c * w[..., 1]), dim=-1) + piv[:, None, :]
        ts._cached_world_origins = pnt.clone()
      ts.prepare_rays = prep
    if ADR:
      adr_get(env).patch(env)
    self.reset(None)

  def reset(self, env_ids=None):
    d = self.env.device
    if env_ids is None or isinstance(env_ids, slice):
      env_ids = torch.arange(self.env.num_envs, device=d)
    m = len(env_ids)
    if m == 0:
      return
    self.fresh[env_ids] = True
    s_ = dr_scale(self.env)
    if ADR:
      a = adr_get(self.env)
      a.sample(self.env, env_ids)
      s_ = a.frac[env_ids, 4]
    if SCAN_POSE is not None:
      on = (torch.rand(m, device=d) < SCAN_POSE_P).float() * s_
      sxy, syaw, sz = SCAN_POSE[0], math.radians(SCAN_POSE[1]), SCAN_POSE[2]
      self.ea[env_ids] = torch.randn(m, device=d) * sxy * on
      self.el[env_ids] = torch.randn(m, device=d) * sxy * on
      self.ey[env_ids] = torch.randn(m, device=d) * syaw * on
      self.ez[env_ids] = torch.randn(m, device=d) * sz * on
    if SCAN_BLIND is not None and not ADR:
      self.blind_on[env_ids] = torch.rand(m, device=d) < SCAN_BLIND_P * s_

  def __call__(self, env, sensor_name, **kw):
    from mjlab.envs import mdp as envs_mdp
    raw = envs_mdp.height_scan(env, sensor_name, **kw).clone()
    if self.ctr is None:
      lo = env.scene[sensor_name]._local_offsets
      self.ctr = int(((lo[:, 0].abs() < 1e-4) & (lo[:, 1].abs() < 1e-4)).nonzero()[0])
      self.lox = lo[:, 0].clone()
      if SCAN_BLIND is not None:
        self.bmask = (lo[:, 0] >= SCAN_BLIND[0] - 1e-6) & (lo[:, 0] <= SCAN_BLIND[1] + 1e-6)
    if SCAN_POSE is not None and SCAN_POSE[2] > 0:
      raw = raw - self.ez[:, None]        # + ez = terrain looks higher (height = pelvis z - hit z)
    st = int(env.common_step_counter)
    if SCAN_DROP > 0:
      if self.shown is None:
        self.shown = raw.clone()
      if st != self.step:
        p_drop = (adr_get(env).frac[:, 2:3] * ADR_DROP) if ADR else SCAN_DROP * dr_scale(env)
        keep = torch.rand_like(raw) < p_drop
        self.shown = torch.where(keep & ~self.fresh[:, None], self.shown, raw)
      self.shown[self.fresh] = raw[self.fresh]
      raw = self.shown.clone()
    if ADR:
      g = raw[:, self.ctr:self.ctr + 1]
      L = adr_get(env).frac[:, 3:4] * ADR_BLIND_M
      fill = (self.lox[None, :] >= -1e-6) & (self.lox[None, :] <= L + 1e-6) & (L > 0.01)
      raw = torch.where(fill, g.expand_as(raw), raw)
      a = adr_get(env)
      raw = raw + a.off[:, None] + (torch.rand_like(raw) * 2.0 - 1.0) * a.frac[:, 5:6] * ADR_PT
    elif self.bmask is not None:
      g = raw[:, self.ctr:self.ctr + 1]
      fill = self.blind_on[:, None] & self.bmask[None, :]
      raw = torch.where(fill, g.expand_as(raw), raw)
    self.fresh[:] = False
    self.step = st
    return raw


class dr_ramp:
  """v6: called every step (as a reward term that returns 0); sets the delay buffers' lag range to scale x full."""

  def __init__(self, cfg, env):
    self.full = None

  def __call__(self, env):
    if self.full is None:
      self.full = []
      robot = env.scene["robot"]
      for a in getattr(robot, "actuators", None) or getattr(robot, "_actuators", []):
        b = getattr(a, "_delay_buffer", None)
        if b is not None and all(b is not x[0] for x in self.full):
          self.full.append((b, b.min_lag, b.max_lag))
      ob = getattr(env.observation_manager, "_group_obs_term_delay_buffer", {}).get("actor", {}).get("height_scan")
      if ob is not None:
        self.full.append((ob, ob.min_lag, ob.max_lag))
      print("DR_RAMP buffers", [(lo, hi) for _, lo, hi in self.full], flush=True)
    if DR_GATE is not None and env.common_step_counter % RL.num_steps_per_env == 0 \
        and env.common_step_counter != getattr(env, "_dr_gate_step", -1):
      env._dr_gate_step = env.common_step_counter
      t = env.command_manager.get_term("twist")
      f = float(t.ema[KEEP.index("flat")]) if "flat" in KEEP else float(t.ema[-1])
      g = getattr(env, "_dr_gate", 0.0)
      g += DR_GATE[2] if f >= DR_GATE[1] else (-DR_GATE[2] if f < DR_GATE[0] else 0.0)
      env._dr_gate = min(max(g, 0.0), dr_time_scale(env))
      env.extras["log"]["Metrics/dr_gate_flat_success"] = torch.tensor(f)
    if ADR:
      a = adr_get(env)
      a.patch(env)
      log = env.extras["log"]
      for i, nm in enumerate(ADR_NAMES):
        log["Metrics/adr_" + nm] = torch.tensor(a.phi[i])
        if a.last_r[i] == a.last_r[i]:
          log["Metrics/adr_r_" + nm] = torch.tensor(a.last_r[i])
      log["Metrics/adr_base_success"] = torch.tensor(a.base)
      log["Metrics/adr_act_lag_mean"] = a.lag_act.float().mean()
      it = env.common_step_counter // RL.num_steps_per_env
      if env.common_step_counter % (50 * RL.num_steps_per_env) == 0 and it > 0:
        a.save()
      return torch.zeros(env.num_envs, device=env.device)
    s = dr_scale(env)
    for b, lo, hi in self.full:
      b.max_lag = int(round(s * hi))
      b.min_lag = min(int(round(s * lo)), b.max_lag)
    env.extras["log"]["Metrics/dr_scale"] = torch.tensor(float(s))
    if self.full:
      env.extras["log"]["Metrics/dr_lag0_mean"] = self.full[0][0].current_lags.float().mean()
    return torch.zeros(env.num_envs, device=env.device)

  def reset(self, env_ids):
    pass


def make(play=False):
  cfg = unitree_g1_rough_env_cfg(play=play)
  gen = cfg.scene.terrain.terrain_generator
  subs = {k: copy.deepcopy(gen.sub_terrains[k]) for k in KEEP}
  for k in [k for k in KEEP if "stairs" in k]:
    subs[k].step_height_range = (HMIN, HMAX)
  for v in subs.values():
    v.proportion = 1.0 / len(subs)
  if ST_ON:   # v5: straight-stair columns after the KEEP columns; robots split STRAIGHT : 1 - STRAIGHT
    for v in subs.values():
      v.proportion = (1.0 - STRAIGHT) / len(KEEP)
    wsum = sum(ST_WEIGHTS)
    for kind, w in zip(ST_KINDS, ST_WEIGHTS):
      for c in range(ST_COPIES):
        subs[f"st_{kind}_{c}"] = StraightStairsV5Cfg(kind=kind, proportion=STRAIGHT * w / wsum / ST_COPIES)
    cfg.events["reset_base"].func = reset_root_v5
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
  if EDGE_W != 0.0:   # v6: two down rays per foot (front of sole, heel)
    from mjlab.sensor import ObjRef, RayCastSensorCfg
    cfg.scene.sensors = cfg.scene.sensors + (
      RayCastSensorCfg(name="edge_probe", frame=tuple(ObjRef(type="site", name=s_, entity="robot")
                                                      for s_ in ("left_foot", "right_foot")),
                       ray_alignment="yaw", pattern=_FrontBack(), max_distance=1.5, exclude_parent_body=True,
                       include_geom_groups=(0,), debug_vis=False),)
  Term = type(cfg.terminations["fell_over"])
  cfg.terminations["torso_contact"] = Term(func=illegal_contact, params={"sensor_name": "torso_ground"})
  n = cfg.observations["actor"].terms["height_scan"].noise
  n.n_min, n.n_max = -NOISE, NOISE
  # ---- v5: observations and actuation ----
  at = cfg.observations["actor"].terms
  if NO_LINVEL:
    del at["base_lin_vel"]                       # the critic group keeps its own base_lin_vel term
  if OBS_HIST > 0:
    for k in ("base_lin_vel", "base_ang_vel", "projected_gravity", "joint_pos", "joint_vel", "actions"):
      if k in at:
        at[k] = replace(at[k], history_length=OBS_HIST, flatten_history_dim=True)   # copy: the critic is unchanged
  if GAIT:
    for gname, g in cfg.observations.items():
      if "base_ang_vel" in g.terms:
        b0 = g.terms["base_ang_vel"]
        g.terms["gait_clock"] = replace(b0, func=gait_clock, params={}, noise=None, history_length=0,
                                        flatten_history_dim=True, scale=None)
  if SCAN_LAG is not None:
    dt_ms = cfg.sim.mujoco.timestep * cfg.decimation * 1000.0
    ADR_MS["dt"] = dt_ms
    lo, hi = (math.ceil(x / dt_ms - 1e-9) for x in SCAN_LAG)
    if hi > 0:
      at["height_scan"] = replace(at["height_scan"], delay_min_lag=lo, delay_max_lag=hi, delay_per_env=True,
                                  delay_hold_prob=0.0, delay_update_period=NEVER, delay_per_env_phase=False)
  if SCAN_CLASS:
    sname = "terrain_scan"
    if SCAN_POSE is not None:                  # second, perturbed sensor for the actor; the critic keeps terrain_scan
      src = [s_ for s_ in cfg.scene.sensors if s_.name == "terrain_scan"][0]
      cp = copy.deepcopy(src)
      cp.name, cp.debug_vis = "terrain_scan_actor", False
      cfg.scene.sensors = tuple(cfg.scene.sensors) + (cp,)
      sname = "terrain_scan_actor"
    at["height_scan"] = replace(at["height_scan"], func=actor_scan, params={"sensor_name": sname})
  if ACT_DELAY is not None:
    ph_ms = cfg.sim.mujoco.timestep * 1000.0
    ADR_MS["ph"] = ph_ms
    lo, hi = (int(round(x / ph_ms)) for x in ACT_DELAY)
    if hi > 0:
      art = cfg.scene.entities["robot"].articulation
      art.actuators = tuple(replace(a, delay_min_lag=lo, delay_max_lag=hi, delay_hold_prob=0.0,
                                    delay_update_period=NEVER, delay_per_env_phase=False) for a in art.actuators)

  old = cfg.commands["twist"]
  cfg.commands["twist"] = GoalCommandCfg(
    entity_name=old.entity_name, resampling_time_range=(1.0e6, 1.0e6),
    heading_command=False, debug_vis=old.debug_vis, viz=old.viz,
    ranges=UniformVelocityCommandCfg.Ranges(
      lin_vel_x=(-SPEED[1], SPEED[1]), lin_vel_y=(-SPEED[1], SPEED[1]), ang_vel_z=(-1.0, 1.0)))

  Rew = type(cfg.rewards["track_linear_velocity"])
  cfg.rewards["track_linear_velocity"].weight = W_TRACK
  cfg.rewards["track_angular_velocity"].weight = float(ANG_W) if ANG_W else W_TRACK
  if TRACK_XY:
    cfg.rewards["track_linear_velocity"].func = track_lin_xy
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
  if DR_RAMP is not None or DR_GATE is not None or ADR:
    cfg.rewards["dr_ramp"] = Rew(func=dr_ramp, weight=1e-9, params={})   # bookkeeping only, returns 0
  if ASSIST:
    cfg.rewards["torso_assist"] = Rew(func=torso_assist, weight=1e-9, params={})
  if GAIT:
    cfg.rewards["gait_contact"] = Rew(func=gait_contact, weight=GAIT_W, params={})
  if POSE_W != 0.0:
    cfg.rewards["normal_pose"] = Rew(func=normal_pose, weight=POSE_W, params=P)
  if TORQ_W != 0.0:
    cfg.rewards["torque"] = Rew(func=torque_l2, weight=TORQ_W, params={})
  if ACC_W != 0.0:
    cfg.rewards["joint_acc"] = Rew(func=joint_acc_l2, weight=ACC_W, params={})
  if FLIGHT_W != 0.0:
    cfg.rewards["flight"] = Rew(func=flight_pen, weight=FLIGHT_W, params={})
  if ARM_LOCK:
    cfg.rewards["arm_lock"] = Rew(func=arm_lock, weight=1e-9, params={})
  if AIR_W != 0.0:
    cfg.rewards["air_time"].weight = AIR_W
  if RESTEP_W != 0.0:
    cfg.rewards["restep"] = Rew(func=restep, weight=RESTEP_W, params={})
  if RED_P > 0:
    cfg.rewards["red_still"] = Rew(func=red_still, weight=RED_W, params=P)
    cfg.rewards["red_feet"] = Rew(func=red_feet, weight=RED_FOOT_W, params=P)
    print("RED p/t/n/w/foot_w/at", (RED_P, RED_T, RED_N, RED_W, RED_FOOT_W, RED_AT), flush=True)
  if YAW_W != 0.0:
    cfg.rewards["track_yaw_rate"] = Rew(func=yaw_rate_track, weight=YAW_W, params=P)
  if TRACK_STD:
    cfg.rewards["track_linear_velocity"].params["std"] = float(TRACK_STD)
  if EDGE_W != 0.0:
    cfg.rewards["edge_step"] = Rew(func=edge_step, weight=EDGE_W, params={})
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
          "track_std", TRACK_STD or "stock", "fixes knee_n/track_xy/ang_w", (KNEE_TERM_N, TRACK_XY, ANG_W or "w_track"), "toe_gap_w/h", (TOE_GAP_W, TOE_GAP_H), "edge_w/h", (EDGE_W, EDGE_H),
          "| v6 assist", (ASSIST_F, ASSIST_LV) if ASSIST else False, "gait", (GAIT_F, GAIT_STANCE, GAIT_W) if GAIT else False, "adr", (ADR, ADR_START_IT, ADR_TEST, ADR_M, ADR_STEP, ADR_T) if ADR else False, "dr_ramp_it", DR_RAMP, "dr_gate", DR_GATE, "pose_w/stand_scale", (POSE_W, POSE_STAND_SCALE), "torq_w", TORQ_W, "acc_w", ACC_W,
          "| v5 no_linvel", NO_LINVEL, "obs_hist", OBS_HIST, "act_delay_ms", ACT_DELAY, "scan_lag_ms", SCAN_LAG,
          "scan_pose/p", (SCAN_POSE, SCAN_POSE_P), "scan_drop", SCAN_DROP, "scan_blind/p", (SCAN_BLIND, SCAN_BLIND_P),
          "straight", STRAIGHT, flush=True)
    if ST_ON:
      print("V5STRAIGHT kinds", ST_KINDS, "weights", ST_WEIGHTS, "copies", ST_COPIES, "h", ST_H, "w", ST_W,
            "wide_p", ST_WIDE_P, "side_p/h", (ST_SIDE_P, ST_SIDE_H), "nose_p/max", (ST_NOSE_P, ST_NOSE_MAX),
            "open_p", ST_OPEN_P, "plate", ST_PLATE, "going", ST_GOING, "narrow_n", ST_NARROW_N, "long_n", ST_LONG_N,
            "spawn_y", ST_SPAWN_Y, flush=True)
  return cfg


RL = unitree_g1_ppo_runner_cfg()
if TWO:
  RL.algorithm.class_name = f"{__name__}:TwoCriticPPO"
if E("KEEP_LAST", "1") == "1":   # keep only the newest checkpoint of a run (older ones deleted after each save)
  import glob as _glob
  _vsave = VelocityOnPolicyRunner.save
  def _save_last(self, path, infos=None):
    _vsave(self, path, infos)
    for f in _glob.glob(os.path.join(os.path.dirname(path), "model_*.pt")):
      if os.path.basename(f) != os.path.basename(path):
        os.remove(f)
  VelocityOnPolicyRunner.save = _save_last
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
