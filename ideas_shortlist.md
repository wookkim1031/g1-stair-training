Merges made:
- #2 + #18 (stop on the stair)
- #12 + #37 (motor and bandwidth)
- #1 + #15 + #23 (budgets)
- #42 + the statics part of #5 + the critics' torque check and step-to descent
- #36 + the critics' descent autopsy and gait metric
- #22 + #6 (pretrained walker as base)
- #3 + #19 (changed helper force)

## Shortlist, in order

### 1. Measure before training: hop autopsy, descent autopsy, and a gait test that cannot be gamed
- **What:** Run no training. Replay the existing checkpoints (X2, P, J, ASSIST, X1) and log foot forces at simulation rate.
  - Hop: air-phase length, pelvis rise per air phase, air share with action noise off, air share with a debounced touchdown (for example 20 N held for 2 steps, minimum unload time, minimum foot lift), and torque-limit share per leg joint.
  - Descent (22 cm down and long stair down): at which step robots fail, which threshold trips (torso tilt or crouch), whether it happens while walking or while stopping, and knee/ankle torque and speed saturation.
  - Add to the strict test, split by up and down: air share, debounced touchdown rate, slide share, peak foot force, foot speed at touchdown.
- **Problem attacked:** All of the hop numbers (10-28 % air, ~15 touchdowns/s) and all of the descent losses. ASSIST has 2-6 % air but still 15-16 touchdowns/s, so much of the count is probably contact flicker and not flight. Hop figures exist only for going up 17.9 cm; nothing is measured on the 22 cm descent.
- **Cheap first test:** About 1-2 hours of evaluation on the 32 GB GPU, giving two tables (hop, descent).
- **Cluster:** None. If action noise is the cause, a later sweep of noise type x entropy bonus, 5 seeds, about 30 GPU-hours.
- **Main risk:** It may only confirm real flight and a real balance problem. That still fixes the definitions every later idea needs.
- **Prior work:** Lipschitz-constrained policies (2410.11825), the spectral-normalisation follow-up (2504.08246), and the oscillation benchmark (2410.16632). None of them separates chatter from flight.

### 2. Different rules for going down: speed by direction, feasibility check, step-to descent
- **What:** Three linked steps.
  - The planner commands about 0.6 m/s up and about 0.3 m/s down; it knows the direction from the scan.
  - A geometry and torque check: can the G1 lower a foot 22 cm with the rear foot flat without breaking the crouch limit or saturating the stance knee?
  - If not, allow "both feet on each tread" (step-to) as the descent gait for high risers. It is a normal human gait with 0 % flight.
- **Problem attacked:** Down 22 cm and long stair down. The stage-1 table already shows slower commands raise down 22 cm from 51 to 72 % and drop up 22 cm from 99 to 73 %. It also removes a likely hop driver: 0.5-0.8 m/s on 28 cm treads demands 1.8-2.9 steps per second.
- **Cheap first test:** The 20-line kinematics and statics check needs no GPU. Then one 57-minute run of P with the command range widened to 0.25-0.8 m/s, and a pass-rate and air-share sweep over speed, separately for up and down.
- **Cluster:** One wide-range policy with 10 seeds, then a pass-rate surface (speed x riser 14-22 cm x up/down x long stair), about 60 GPU-hours. The output is a speed table for the planner.
- **Main risk:** Loosening the upright rule is only honest if the allowed bend is exactly what the geometry needs. Two-seed differences are noisy.
- **Prior work:** Technique 12.5 (separate up and down experts) and 12.7 (speed experts). No known paper sets stair speed by direction from the planner.

### 3. Red light on the stair
- **What:** At random moments, including mid-flight, the command drops to zero for 1-3 s. The robot must stand still and tall with feet flat on treads, then continue. Stops come first only in double support, later at any moment. The same event goes into the strict test.
- **Problem attacked:** The squat at the goal (ASSIST seed 2 scored 0 % for this reason) and descent control. As a hypothesis, it also attacks hopping: a robot that balances by pattering cannot stand still on a tread. The planner will send this command anyway.
- **Cheap first test:** Without training, add a 2 s zero command mid-stair to the test for P, J and ASSIST and count who holds still and tall. Then one run of P with red lights in 30 % of episodes.
- **Cluster:** A sweep of share, duration and timing (double support, then any time), 5 seeds, 8000 iterations, about 80 GPU-hours.
- **Main risk:** A two-mode policy that stands well and hops in between. Air share must be reported separately between stops.
- **Prior work:** Zero-velocity commands are standard. Mid-stair stops as a curriculum axis and test item are not known.

### 4. Honest motor from the first iteration
- **What:** Hypothesis: the patter and the delay cliff are one thing, a gait built on an instant motor. Train with a fixed 20 ms delay plus a first-order lag (or a 4 Hz low-pass on leg targets) from iteration 0. Later replace the guessed values with the harness measurement: play the hop and walk joint commands in the air and fit delay, lag and torque-speed limit per joint.
- **Problem attacked:** Hopping, and the delay stress test (20 ms halves success, 40 ms kills it).
- **Cheap first test:** Free: measure the air share of the existing X1 checkpoint (trained with 0-20 ms delay) against X2. Then one 57-minute run of P with delay and lag, nothing else changed.
- **Cluster:** A grid of delay (0-40 ms) x lag or cut-off x 3-5 seeds at 8000 iterations, then the measured model with 10 seeds, about 200-350 GPU-hours.
- **Main risk:** Learning collapses (the all-errors run reached 6 %), or the robot shuffles or squats. Filter lag may cost the quick catch on 22 cm descents. It is pointless if item 1 shows the "hops" are contact chatter.
- **Prior work:** Hwangbo 2019 actuator networks, ASAP (G1 system identification), a 4 Hz Butterworth filter on Cassie (2401.16889), and technique 12.12. The claim that hop frequency and delay fragility are the same loop has not been tested anywhere we found.

### 5. The pretrained walker does the walking; PPO only edits the steps
- **What:** Keep the pretrained tracker frozen and feed it a flat-ground walk clip. The new policy sees the height map and outputs 6-8 numbers once per step: swing-foot lift and reach, pelvis offset, clip speed. A small bounded joint correction is optional. If the tracker will not follow edits, the fallback is an action pull toward the walker on flat ground and at standstill (#6).
- **Problem attacked:** Hopping and arm balancing are removed from the search space, because rhythm, arms and pelvis height come from the clip. It also attacks the squat drift in long training, and probably the delay cliff, because decisions come at step rate.
- **Cheap first test:** No learning. A hand rule lifts the reference swing foot by the riser height and centres the landing on the tread, with 256 robots on 17.9 cm up and down. If even 30 % follow, run one hour of PPO on the 8 numbers.
- **Cluster:** The step editor with 5 seeds on all stair types, then with motor and sensor errors. In parallel, fine-tune the tracker or the stair adapter on edited references. About 100-200 GPU-hours.
- **Main risk:** The tracker ignores or falls on 22 cm down-edits. Integration of the tracker into mjlab for 2048 robots may take days, and the tracker stands still below 0.2 m/s.
- **Prior work:** Deep Tracking Control (Jenelten 2024), ASAP delta actions, PULSE, MaskedMimic and HOVER. Read arXiv 2606.08059 (perceptive tracker with terrain-conditioned residuals) before starting.

### 6. The blind adapter as a clip factory, with mid-stair starts
- **What:** Roll out the blind stair adapter on many stairs and keep only episodes that climbed and really walked (debounced metric from item 1). Use them as start states in the middle of a stair, as G1-native clips for the blocked AMP arm (A2), and optionally as a warm start.
- **Problem attacked:** Hopping (the policy starts from a walk instead of having to find it) and descent practice (many down-steps per episode instead of one after a long approach).
- **Cheap first test:** No training: measure the adapter's air share and touchdown rate on 17.9 cm up and down. If it walks, run P once with half the episodes starting from recorded mid-stair states.
- **Cluster:** 100 000 filtered episodes; AMP with these clips against the hand rules, 5 seeds at 8000 iterations; about 150 GPU-hours.
- **Main risk:** The adapter may hop itself, or be thin exactly on 22 cm descents. Earlier adapter success numbers counted non-climbers. A blind, cautious style may not suit a seeing policy.
- **Prior work:** Reference state initialisation (DeepMimic) and AMP (12.9). No known use of a blind adapter as the clip source.

### 7. Budgets instead of penalties (only after item 1)
- **What:** Hard limits on air share, debounced touchdown rate, peak foot force and slide share. A violation ends the episode with a probability that grows with its size. The limits tighten only while the population's stair level holds (the token-bucket idea). Switch on one limit per run.
- **Problem attacked:** Hopping, without the collapse seen with large negatives (fall penalty 8 %, EDGE 12 %).
- **Cheap first test:** One run of P with the touchdown-rate budget alone, tightening between iterations 500 and 3000.
- **Cluster:** About 12 settings x 5 seeds at 8000 iterations, plus 12 000-iteration runs with a long-horizon posture critic, about 150 GPU-hours.
- **Main risk:** The limit is met by shuffling or very long double support. Terminations already hit 40 % of episodes. A clean 22 cm descent may need a force peak above the limit, so measure it first.
- **Prior work:** Constraints as Terminations (2403.18765; critics cite a 2026 humanoid version) and P3O / N-P3O.

### 8. Left-right mirror symmetry (the critics' missing item)
- **What:** Mirrored data augmentation or a symmetry loss in PPO.
- **Problem attacked:** One-sided hop or gallop patterns. It is cheap and combines with everything above.
- **Cheap first test:** First check in the item 1 data whether the patter is asymmetric. Then one run of P with mirror augmentation.
- **Cluster:** None of its own; switch it on in the main run.
- **Main risk:** It gives little if the hop is already symmetric.
- **Prior work:** Yu, Turk and Liu 2018; standard in recent humanoid work.

## One bold main idea for the cluster

Combine items 5, 4 and 3, with 6 as the data source: **the walk is given, not discovered.**

The frozen human-like walker produces the gait. PPO decides only where and when each foot goes, once per step, from the height map. It acts through a motor model with the measured delay and lag from the first iteration. The task includes stopping tall on any tread and a direction-dependent speed. Episodes start from walking poses in the middle of a stair, taken from the adapter's filtered rollouts.

This differs from the textbook plan in what is learned. No joint-level policy has to be taught not to hop, because hopping is not expressible. The later sensor student then only has to copy a few step parameters, not 29 joint targets at 50 Hz.

The gate is two zero-training checks: does the tracker follow a hand-edited reference onto a 17.9 cm step, and does the adapter itself walk? If either fails, the fallback main run is P + honest motor + red lights + mid-stair starts + one budget, with the walker as an action anchor on flat ground.

## Popular but dropped

- **Step toll (#1) as its own item:** A per-touchdown fee has the same shape as the EDGE and fall-penalty collapses, and it counts what is probably contact flicker. Its useful parts (debounce, 1 s averaged speed term) went into items 1 and 7.
- **Conditional harness and parent's hand (#19, #3):** Each adds three mechanisms at once while the one-line fix B2 (help tied to the mean level) has not been run. ASSIST still had 15-16 touchdowns/s, so help has not been shown to fix the patter. Revisit after B2.
- **Single-leg lowering drill (#5) as a training mode:** Transfer from a drill to a moving gait is unclear. Its statics check is kept in item 2.
- **Walker anchor (#6) as a main idea:** The pull is released exactly on the stair, where the problems are. It is kept only as the fallback in item 5 and as a squat guard for long runs.
- **Map from memory (#10):** It does not touch the gait or the descents, which fail even with a perfect map. It is still worth its 15-minute tolerance test in the separate perception question (blind strip, Mid-360 blind zone).
- **Second engine or tracker as a plausibility discriminator, compliant action space, world model as touchdown predictor (critics' extras):** No cheap first test was defined for any of them. Lower leg gains can be one cell in the item 4 grid.