# Unitree G1: training and test reports

Reports on a Unitree G1 humanoid: stair-climbing tests in simulation (from 10 December 2026), and the speech and face recognition built around the robot.

**Read it here:** https://wookkim1031.github.io/g1-stair-training/

- `docs/index.html`: the overview with one table per group of pages (charts are inline SVG)
- `docs/speech.html`, `docs/face.html`: architecture, software and comparisons for speech and face recognition
- `make_report.py`: builds all pages into `report/`; copy them to `docs/`
- `stairs_task.py`: the mjlab task with stairs from 2 to 22 cm that is being tested now
- `stairs_goal_task.py`: the goal-reaching version (optional second critic with `TWO_CRITICS=1`)
- `run_k3.sh`: trains the mjlab arms and runs the fixed-height check
