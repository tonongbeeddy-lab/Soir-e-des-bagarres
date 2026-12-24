#!/bin/bash
# Calcul complet, reprenable, en 2 moitiés : lancer.sh A & lancer.sh B     (PY = python avec bpy 5)
cd "$(dirname "$0")"; export TH=2 ECH=.5 SPP=12; mkdir -p rendu/fond rendu/jeu
L=($($PY -c "from plans import P; print(' '.join(p.nom for p in P))" 2>/dev/null | tail -1)); A=(); B=(); for i in ${!L[@]}; do [ $((i%2)) = 0 ] && A+=(${L[$i]}) || B+=(${L[$i]}); done
m() { $PY tourner.py fond $@; $PY tourner.py jeu $@; }
case $1 in A) m ${A[@]};; B) m ${B[@]};; esac
