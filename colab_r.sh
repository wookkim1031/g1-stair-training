#!/bin/bash
# Colab with Google Drive: training that survives a disconnect. usage: colab_r.sh <name> <set>
# Before this, mount Drive in a notebook cell:   from google.colab import drive; drive.mount('/content/drive')
# Run the same command again after a disconnect: it copies the saved state back and continues.
NAME=${1:-r1}; DR=/content/drive/MyDrive/g1_stairs/$NAME; D=/content/$NAME
[ -d /content/drive/MyDrive ] || { echo "Drive is not mounted. Run first:  from google.colab import drive; drive.mount('/content/drive')"; exit 1; }
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
pip -q install mjlab 2>&1 | tail -1
mkdir -p $D $DR && cd $D
[ -n "$(ls -A $DR 2>/dev/null)" ] && { echo "restoring from Drive"; cp -r $DR/. $D/; }
REF=${REF:-main}
for f in stairs_goal_task_v5.py strict_eval.py robust_eval.py robust_ext.py key.cells run_k7.sh; do wget -q -O $f https://raw.githubusercontent.com/wookkim1031/g1-stair-training/$REF/$f; done
B=FACE=1,W_TRACK=2.0,LIMB_W=-1.0,LIMB_TERM=1,LIMB_TERM_S=0,LIMB_TERM_IT=1000,ST_SHARE=0.5,STAIR_HMAX=0.24
case "${2:-a}" in
  a) export ARMS="0 X2c 0 3 4000 $B;0 X2d 0 4 4000 $B" ;;
  t) export ARMS="0 T1 0 1 150 $B" NUM_ENVS=512 SKIP_EVAL=1 ;;
  j) export ARMS="0 J 0 1 4000 $B,TORQ_W=-1e-4,ACC_W=-2.5e-7" ;;      # joint load (torque + acceleration)
  sl) export ARMS="0 SL 0 1 4000 $B,SPEED_MIN=0.25,SPEED_MAX=0.45" ;; # slower command
  *) export ARMS="$2" ;;
esac
sync_drive() {
  cp -u train_*.log strict_*.log robust_*.log run.out adr_state.json $DR/ 2>/dev/null
  for d in logs/rsl_rl/g1_velocity/*/; do
    n=$(ls -v ${d}model_*.pt 2>/dev/null | tail -1); [ -z "$n" ] && continue
    mkdir -p $DR/$d && cp -u $n $DR/$d && ls -v $DR/${d}model_*.pt | head -n -2 | xargs -r rm -f
  done
}
RESUME=1 setsid nohup bash run_k7.sh >> run.out 2>&1 &
sleep 60
while pgrep -f "run_k7.sh" > /dev/null; do
  for f in train_*.log; do echo "$f $(date +%T) $(grep -a 'Learning iteration' $f | tail -1 | tr -s ' ')"; done
  sync_drive; sleep ${SYNC_S:-300}
done
sync_drive; tail -80 run.out
