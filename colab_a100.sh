#!/bin/bash
# Colab, one large GPU: three arms in parallel
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
pip -q install mjlab 2>&1 | tail -1
C=11ea17dac9c3030f527f55cb1e4fc4ac0ad470d9
mkdir -p /content/a1 && cd /content/a1
for f in stairs_goal_task_v3.py run_k5.sh; do wget -q -O $f https://raw.githubusercontent.com/wookkim1031/g1-stair-training/$C/$f; done
md5sum stairs_goal_task_v3.py
B=FACE=1,W_TRACK=2.0
export ARMS="0 C1 0 1 3000 $B,LIMB_W=-5.0,STAIR_HMIN=0.10,STAIR_HMAX=0.24;0 C2 0 2 3000 $B,LIMB_W=-5.0;0 C3 0 1 3000 $B,LIMB_W=-10.0"
setsid nohup bash run_k5.sh > a1.out 2>&1 &
sleep 270; tail -c 200 a1.out; ls; for n in C1 C2 C3; do grep -a "Learning iteration" train_$n.log | tail -1; done; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader
