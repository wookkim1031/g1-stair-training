#!/bin/bash
# Kaggle, two GPUs: two more training seeds of the best recipe (episode ends at the first shin touch)
V=FACE=1,W_TRACK=2.0,LIMB_W=-1.0,LIMB_TERM=1,LIMB_TERM_S=0,LIMB_TERM_IT=1000
export ARMS="0 V4 0 ${1:-4} 3000 $V;1 V5 0 ${2:-5} 3000 $V"
bash run_k6.sh
