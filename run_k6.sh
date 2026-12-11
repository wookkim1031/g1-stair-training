#!/bin/bash
# Trains the arms in parallel (one per GPU), then checks each at fixed step heights.
# ARMS: "gpu name no_push seed iterations extra_env" separated by ; extra_env is VAR=VAL,VAR=VAL or -
ARMS=${ARMS:-"0 L1 0 1 12000 FACE=1,W_TRACK=2.0,LIMB_W=-5.0;1 L2 0 2 12000 FACE=1,W_TRACK=2.0,LIMB_W=-5.0"}
TRAIN_TO=${TRAIN_TO:-33000}
IFS=';' read -ra AR <<< "$ARMS"
for a in "${AR[@]}"; do
  set -- $a
  (
    export CUDA_VISIBLE_DEVICES=$1 MUJOCO_GL=egl NO_PUSH=$3 GIT_PYTHON_REFRESH=quiet
    N=$2
    [ "${6:--}" != "-" ] && export $(echo $6 | tr "," " ")
    timeout $TRAIN_TO python stairs_goal_task_v3.py G1-Stairs-Goal --env.scene.num-envs 2048 --agent.max-iterations $5 --agent.logger tensorboard --agent.seed $4 --agent.run-name $N > train_$N.log 2>&1
    D=$(ls -d logs/rsl_rl/g1_velocity/*_$N | tail -1)
    LAST=$(ls -v $D/model_*.pt | tail -1)
    ev() { EVAL=1 CKPT=$1 KEEP=$2 STAIR_HMIN=$3 STAIR_HMAX=$3 GOAL_SPREAD=0 PLANNER=${4:-0} timeout 900 python stairs_goal_task_v3.py 2>&1 | grep -E "EVALRESULT|Error" | tail -2 >> eval_$N.log; }
    [ -f $D/model_1000.pt ] && ev $D/model_1000.pt pyramid_stairs_inv 0.10
    for k in 3000 6000 9000; do [ -f $D/model_$k.pt ] && { ev $D/model_$k.pt pyramid_stairs_inv 0.179 1; ev $D/model_$k.pt pyramid_stairs_inv 0.179; }; done
    ev $LAST flat 0.0
    for h in 0.10 0.179 0.22; do ev $LAST pyramid_stairs_inv $h; ev $LAST pyramid_stairs $h; done
    ev $LAST pyramid_stairs_inv 0.179 1
    ev $LAST pyramid_stairs 0.179 1
    ev $LAST flat 0.0 1
    PLANNER_VX=0.8 ev $LAST flat 0.0 1
    PLANNER_VX=0.8 ev $LAST pyramid_stairs_inv 0.179 1
  ) &
done
sleep 120
while pgrep -f stairs_goal_task_v3.py > /dev/null; do
  for f in train_*.log; do echo "$f $(date +%T) $(grep -E 'Learning iteration|reached_goal|reached_pyramid|limb_contact|limb_sustained|knee_contact|arm_contact|terrain_levels/(flat|pyramid_stairs|pyramid_stairs_inv):|Mean episode length' $f | tail -11 | tr -s ' ' | tr '\n' ' ')"; done
  sleep 600
done
grep -h GOALCFG train_*.log
for f in eval_*.log; do echo "== $f"; cat $f; done
grep -c -i -E "overflow|nan" train_*.log
