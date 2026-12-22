#!/bin/bash
# Rendu complet des plans 3D, reprenable. Une image sur deux d'abord (vidéo entière plus tôt), puis les autres. PY = python avec bpy 5.0
cd "$(dirname "$0")"; export ECH=.44 SPP=12
for essai in 1 2; do for d in 0 1; do $PY film.py nuit rendu/f3d 0 382 2 $d; $PY film.py benin rendu/f3d 382 654 2 $d; done; done
