# G1 stair training: test report

Report of the stair-climbing tests for a Unitree G1 in simulation (10-11 December 2026).

**Read it here:** https://wookkim1031.github.io/g1-stair-training/

- `docs/index.html`: the report page (charts are inline SVG)
- `make_report.py`: builds the page from the numbers
- `stairs_task.py`: the mjlab task with stairs from 2 to 22 cm that is being tested now
- `stairs_goal_task.py`: the goal-reaching version (optional second critic with `TWO_CRITICS=1`)
- `run_k3.sh`: trains the mjlab arms and runs the fixed-height check
