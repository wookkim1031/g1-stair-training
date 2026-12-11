#!/bin/bash
# Colab: one arm, strong contact penalty, stair heights 10 to 24 cm
nvidia-smi --query-gpu=name,memory.used --format=csv,noheader
pip -q install mjlab 2>&1 | tail -1
C=11ea17dac9c3030f527f55cb1e4fc4ac0ad470d9
mkdir -p /content/c1 && cd /content/c1
for f in stairs_goal_task_v3.py run_k5.sh; do wget -q -O $f https://raw.githubusercontent.com/wookkim1031/g1-stair-training/$C/$f; done
md5sum stairs_goal_task_v3.py
export ARMS="0 C1 0 1 3000 FACE=1,W_TRACK=2.0,LIMB_W=-5.0,STAIR_HMIN=0.10,STAIR_HMAX=0.24"
setsid nohup bash run_k5.sh > c1.out 2>&1 &
sleep 240; tail -c 300 c1.out; ls; grep -a "Learning iteration" train_C1.log | tail -1
