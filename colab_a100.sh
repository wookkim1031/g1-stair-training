#!/bin/bash
# Colab, one large GPU: three arms with the new options in parallel
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
pip -q install mjlab 2>&1 | tail -1
C=${1:-main}
mkdir -p /content/a1 && cd /content/a1
for f in stairs_goal_task_v4.py run_k5.sh; do wget -q -O $f https://raw.githubusercontent.com/wookkim1031/g1-stair-training/$C/$f; done
sed -i 's/stairs_goal_task_v3/stairs_goal_task_v4/g' run_k5.sh
md5sum stairs_goal_task_v4.py
B=FACE=1,W_TRACK=2.0,LIMB_W=-5.0,KNOCK_LOG=1
K=KNOCK_W=-2.0,KNOCK_FW=-0.5
P=STAND_W=1.0,PELVIS_PITCH_W=-2.0,WAIST_LIMIT_W=-1.0,STRAIGHT_POSE=1
M=CMD_MIX=0.4,YAW_W=2.0,TRACK_STD=0.25
export ARMS="0 A2 0 1 3000 $B,$K,PROMOTE_CLEAN=1,STAIR_HMIN=0.10,STAIR_HMAX=0.24;0 A6 0 1 3000 $B,$K,$P,$M,TOE_GAP_W=-0.5;0 A7 0 2 3000 $B,$K,$P,$M"
setsid nohup bash run_k5.sh > a1.out 2>&1 &
sleep 270; tail -c 200 a1.out; ls; for n in A2 A6 A7; do grep -a "Learning iteration" train_$n.log | tail -1; done; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader
