#!/bin/bash
# Colab, one GPU: arms on the best recipe (episode ends at the first shin touch). $1 = folder name, $2 = which set
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
pip -q install mjlab 2>&1 | tail -1
D=/content/${1:-v1}; mkdir -p $D && cd $D
for f in stairs_goal_task_v3.py stairs_goal_task_v4.py run_k5.sh; do wget -q -O $f https://raw.githubusercontent.com/wookkim1031/g1-stair-training/main/$f; done
V=FACE=1,W_TRACK=2.0,LIMB_W=-1.0,LIMB_TERM=1,LIMB_TERM_S=0,LIMB_TERM_IT=1000
case "${2:-a}" in
 a) export ARMS="0 C6 0 6 3000 $V;0 CH 0 2 3000 $V,STAIR_HMIN=0.10,STAIR_HMAX=0.24;0 CL 0 1 6000 $V";;
 b) export ARMS="0 C7 0 7 3000 $V;0 C8 0 8 3000 $V;0 CH3 0 3 3000 $V,STAIR_HMIN=0.10,STAIR_HMAX=0.24";;
 c) export ARMS="0 C9 0 9 3000 $V;0 C10 0 10 3000 $V;0 CL2 0 2 6000 $V";;
 d) sed -i 's/stairs_goal_task_v3/stairs_goal_task_v4/g' run_k5.sh
    export ARMS="0 DP 0 2 3000 $V,KNOCK_LOG=1,PELVIS_PITCH_W=-2.0;0 DC 0 2 3000 $V,KNOCK_LOG=1,CMD_MIX=0.4,YAW_W=2.0,TRACK_STD=0.25;0 DS 0 2 3000 $V,KNOCK_LOG=1,STAND_W=1.0,STRAIGHT_POSE=1";;
esac
setsid nohup bash run_k5.sh > run.out 2>&1 &
sleep 200; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader
wget -q -O keep.sh https://raw.githubusercontent.com/wookkim1031/g1-stair-training/main/colab_keep.sh && bash keep.sh $D
