#!/bin/bash
# Trains the arms in parallel (one per GPU) with the v5 task, then runs the strict check and the key stress cells.
# RESUME=1: an arm that already has checkpoints continues from its newest one; finished check cells are skipped.
# ARMS: "gpu name no_push seed iterations extra_env" separated by ; extra_env is VAR=VAL,VAR=VAL or - (use : inside multi-value switches)
ARMS=${ARMS:?set ARMS}
TRAIN_TO=${TRAIN_TO:-36000}
H=$(pwd); TF=$H/stairs_goal_task_v5.py
CELLS="flat_goal:flat:0:0:0.5 flat_p0.5:flat:0:1:0.5 flat_p0.2:flat:0:1:0.2 up0.10_goal:pyramid_stairs_inv:0.10:0:0.5 up0.179_goal:pyramid_stairs_inv:0.179:0:0.5 up0.179_p0.5:pyramid_stairs_inv:0.179:1:0.5 up0.179_p0.2:pyramid_stairs_inv:0.179:1:0.2 up0.22_goal:pyramid_stairs_inv:0.22:0:0.5 up0.22_p0.5:pyramid_stairs_inv:0.22:1:0.5 down0.10_goal:pyramid_stairs:0.10:0:0.5 down0.179_goal:pyramid_stairs:0.179:0:0.5 down0.179_p0.5:pyramid_stairs:0.179:1:0.5 down0.22_goal:pyramid_stairs:0.22:0:0.5 down0.22_p0.5:pyramid_stairs:0.22:1:0.5"
IFS=';' read -ra AR <<< "$ARMS"
for a in "${AR[@]}"; do
  set -- $a
  (
    export CUDA_VISIBLE_DEVICES=$1 MUJOCO_GL=egl NO_PUSH=$3 GIT_PYTHON_REFRESH=quiet
    N=$2
    [ "${6:--}" != "-" ] && export $(echo $6 | tr "," " ")
    # newest checkpoint of this arm over all its run folders: "<iteration> <path>"
    best() { ls logs/rsl_rl/g1_velocity/*_$N/model_*.pt 2>/dev/null | sed -E 's/.*model_([0-9]+)\.pt$/\1 &/' | sort -n | tail -1; }
    TOTAL=$5; B=$(best); DONE=${B%% *}; CK=${B#* }; RES=""
    if [ "${RESUME:-0}" = "1" ] && [ -n "$B" ] && [ "$DONE" -gt 0 ]; then
      # continue from the checkpoint: remaining iterations, knee rule counted from the original start,
      # robots spread over the stair levels they had reached (levels are not stored in a checkpoint)
      RES="--agent.resume True --agent.load-run $(basename $(dirname $CK)) --agent.load-checkpoint $(basename $CK)"
      [ -n "$LIMB_TERM_IT" ] && export LIMB_TERM_IT=$(( LIMB_TERM_IT > DONE ? LIMB_TERM_IT - DONE : 0 ))
      LV=$(grep -a "terrain_levels/mean" train_$N.log 2>/dev/null | tail -1 | grep -o "[0-9.]*$")
      [ -n "$LV" ] && export INIT_LEVEL=$(python -c "print(min(9, max(1, round(2*$LV))))")
      echo "RESUME $N from iteration $DONE of $TOTAL ($CK) LIMB_TERM_IT=$LIMB_TERM_IT INIT_LEVEL=$INIT_LEVEL" | tee -a train_$N.log
    else
      DONE=0
    fi
    if [ "$DONE" -lt $((TOTAL - 1)) ]; then
      timeout $TRAIN_TO python $TF G1-Stairs-Goal --env.scene.num-envs ${NUM_ENVS:-2048} --agent.max-iterations $((TOTAL - DONE)) --agent.logger tensorboard --agent.seed $4 --agent.run-name $N $RES >> train_$N.log 2>&1
    fi
    B=$(best); LAST=${B#* }
    [ "${SKIP_EVAL:-0}" = "1" ] && exit 0
    for v in $(echo "${6:--}" | tr "," "\n" | grep -o -E "^(DR_|ST_)[A-Z_]*"); do unset $v; done
    export TASK=$TF NO_PUSH=1 GOAL_SPREAD=0 EVAL_N=512 EVAL_SEED=1 CKPT=$LAST
    for c in $CELLS; do
      IFS=: read NAME TER HH PL VX <<< "$c"
      grep -q "^STRICT $N $NAME " $H/strict_$N.log 2>/dev/null && continue
      KEEP=$TER STAIR_HMIN=$HH STAIR_HMAX=$HH PLANNER=$PL PLANNER_VX=$VX timeout 1200 python $H/strict_eval.py 2>&1 | grep -E "^STRICT |Error|Traceback" | tail -2 | sed "s/^STRICT /STRICT $N $NAME /" >> $H/strict_$N.log
    done
    while IFS='|' read NAME TER HH CENV; do
      [ -z "$NAME" ] && continue
      grep -q "^STRICT $N $NAME " $H/robust_$N.log 2>/dev/null && continue
      env $CENV KEEP=$TER STAIR_HMIN=$HH STAIR_HMAX=$HH PLANNER=0 timeout 1500 python $H/robust_eval.py 2>&1 | grep -E "^STRICT |Error|Traceback" | tail -2 | sed "s/^STRICT /STRICT $N $NAME /" >> $H/robust_$N.log
    done < $H/key.cells
  ) &
done
sleep 120
while pgrep -f "stairs_goal_task_v5.py|strict_eval.py|robust_eval.py" > /dev/null; do
  for f in train_*.log; do echo "$f $(date +%T) $(grep -E 'Learning iteration|reached_goal|knee_contact|fell_over|terrain_levels/(mean|st_[a-z_]*):|Mean episode length' $f | tail -12 | tr -s ' ' | tr '\n' ' ')"; done
  sleep 900
done
grep -h GOALCFG train_*.log
python - <<'P'
import json, glob
for f in sorted(glob.glob("strict_*.log") + glob.glob("robust_*.log")):
    print("==", f)
    for l in open(f):
        if l.startswith("STRICT "):
            _, n, c, js = l.split(" ", 3); d = json.loads(js)
            print("RES", n, c, "pass", d.get("strict_pass"), "top", d.get("reached_top"), "fell", d.get("fell"), "yaw", d.get("yaw_drift_rad_s_mean"), "fails", d.get("fail_counts"))
        else:
            print("BAD", l[:200].strip())
P
grep -c -i -E "overflow|nan" train_*.log
