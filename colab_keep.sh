#!/bin/bash
# Keeps a Colab cell busy while training runs (an idle runtime gets disconnected) and prints progress.
cd ${1:-/content/v1}
while pgrep -f stairs_goal_task > /dev/null; do
  for f in train_*.log; do echo "$f $(date +%T) $(grep -a 'Learning iteration' $f | tail -1 | tr -s ' ')"; done
  sleep 300
done
grep -h GOALCFG train_*.log | cut -c1-200; for f in eval_*.log; do echo "== $f"; cat $f; done
