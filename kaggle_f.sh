#!/bin/bash
# Kaggle, two GPUs: reward-fix runs on the recipe with real stair shapes. usage: kaggle_f.sh a|b|c|d
B=FACE=1,W_TRACK=2.0,LIMB_W=-1.0,LIMB_TERM=1,LIMB_TERM_S=0,LIMB_TERM_IT=1000,ST_SHARE=0.5,STAIR_HMAX=0.24
case "${1:-a}" in
  a) export ARMS="0 F3 0 1 4000 $B,YAW_W=2.0;1 X2b 0 2 4000 $B" ;;
  b) export ARMS="0 F5 0 1 4000 $B,W_FAIL=-1000;1 F4b 0 2 4000 $B,TRACK_XY=1,KNEE_TERM_N=50,YAW_W=2.0" ;;
  # posture runs: J = joint load (torque + acceleration), SL = slower command, S = pelvis height, P2 = pose reward seed 2
  c) export ARMS="0 J 0 1 4000 $B,TORQ_W=-1e-4,ACC_W=-2.5e-7;1 SL 0 1 4000 $B,SPEED_MIN=0.25,SPEED_MAX=0.45" ;;
  d) export ARMS="0 S 0 1 4000 $B,STAND_W=1.0;1 P2 0 2 4000 $B,POSE_W=1.0" ;;
esac
bash run_k7.sh
