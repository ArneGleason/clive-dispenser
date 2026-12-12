#!/bin/zsh
# TRELLIS.2 (4B) via the trellis-mac port, geometry only
cd "$(dirname $0)/.."
T=~/code/github.com/arnegleason/_tools/trellis-mac
export PYTORCH_ENABLE_MPS_FALLBACK=1
for job in "front 1024_cascade" "left 1024_cascade"; do
  set -- ${=job}
  ( cd $T && /usr/bin/time -l .venv/bin/python generate.py $OLDPWD/inputs/$1.png --seed 42 --no-texture \
      --pipeline-type $2 --output $OLDPWD/sharper/trellis_$1_$2 ) > sharper/trellis_$1_$2.log 2>&1
done
