#!/bin/bash
# Rendu complet des plans 3D, reprenable : relancer la commande continue où elle s'était arrêtée. PY = python avec bpy 5.0
cd "$(dirname "$0")"; for essai in 1 2 3; do ECH=.5 SPP=16 $PY film.py nuit rendu/f3d 0 382; ECH=.5 SPP=16 $PY film.py benin rendu/f3d 382 653; done
