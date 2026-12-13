#!/bin/zsh
# usage: run_render.sh MESH OUTDIR LABEL  (run from the experiment folder)
BPY=~/code/github.com/arnegleason/_tools/bpyenv/.venv/bin/python
PY=~/code/github.com/arnegleason/_tools/Hunyuan3D-2/.venv/bin/python
$BPY render_views.py $1 $2 32 > /dev/null 2>&1
$BPY render_head.py $1 $2 48 > /dev/null 2>&1
$PY compare.py inputs $2 $2/compare.jpg "$3"
