#!/bin/bash
# Kaggle, two GPUs: reward-fix runs on the recipe with real stair shapes. usage: kaggle_f.sh a|b|c|d
B=FACE=1,W_TRACK=2.0,LIMB_W=-1.0,LIMB_TERM=1,LIMB_TERM_S=0,LIMB_TERM_IT=1000,ST_SHARE=0.5,STAIR_HMAX=0.24
case "${1:-a}" in
  a) export ARMS="0 F3 0 1 4000 $B,YAW_W=2.0;1 X2b 0 2 4000 $B" ;;
  b) export ARMS="0 F5 0 1 4000 $B,W_FAIL=-1000;1 F4b 0 2 4000 $B,TRACK_XY=1,KNEE_TERM_N=50,YAW_W=2.0" ;;
  # posture runs: S = pelvis height, P2/ALL2 = pose / all four with seed 2 (J and SL run on Colab)
  c) export ARMS="0 S 0 1 4000 $B,STAND_W=1.0;1 P2 0 2 4000 $B,POSE_W=1.0" ;;
  e) export ARMS="0 G 0 1 4000 $B,GAIT=1;1 S 0 1 4000 $B,STAND_W=1.0" ;;
  f) export ARMS="0 J_s2 0 2 4000 $B,TORQ_W=-1e-4,ACC_W=-2.5e-7;1 SL_s2 0 2 4000 $B,SPEED_MIN=0.25,SPEED_MAX=0.45" ;;
  e1) export ARMS="0 G 0 1 4000 $B,GAIT=1;0 S 0 1 4000 $B,STAND_W=1.0" ;;   # one GPU (P100): both on GPU 0
  # walking-style runs on the posture recipe P: NJ = no-jump penalty, AL = arms locked, NJAL = both, NJALS = both + step reward
  g) export ARMS="0 NJ 0 1 4000 $B,POSE_W=1.0,FLIGHT_W=-5.0;1 AL 0 1 4000 $B,POSE_W=1.0,ARM_LOCK=1" ;;
  h) export ARMS="0 NJAL 0 1 4000 $B,POSE_W=1.0,FLIGHT_W=-5.0,ARM_LOCK=1;1 NJALS 0 1 4000 $B,POSE_W=1.0,FLIGHT_W=-5.0,ARM_LOCK=1,AIR_W=1.0" ;;
  # place-once runs: RS1 = NJALS + cost for putting a foot down again where it stood (second seed), RS1S = the same with slow commands (0.2 to 0.8 m/s, second seed)
  i) export ARMS="0 RS1_s2 0 2 4000 $B,POSE_W=1.0,FLIGHT_W=-5.0,ARM_LOCK=1,AIR_W=1.0,RESTEP_W=-0.1;1 RS1S_s2 0 2 4000 $B,POSE_W=1.0,FLIGHT_W=-5.0,ARM_LOCK=1,AIR_W=1.0,RESTEP_W=-0.1,SPEED_MIN=0.2" ;;
  j) export ARMS="0 RS1_s2 0 2 4000 $B,POSE_W=1.0,FLIGHT_W=-5.0,ARM_LOCK=1,AIR_W=1.0,RESTEP_W=-0.1;1 RED1_s2 0 2 4000 $B,POSE_W=1.0,FLIGHT_W=-5.0,ARM_LOCK=1,AIR_W=1.0,RED_P=0.3" ;;
  d) export ARMS="0 ALL2 0 2 4000 $B,POSE_W=1.0,TORQ_W=-1e-4,ACC_W=-2.5e-7,SPEED_MIN=0.25,SPEED_MAX=0.45,STAND_W=1.0" ;;
esac
bash run_k7.sh
