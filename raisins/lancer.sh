#!/bin/bash
# Calcul complet, reprenable : décors puis acteurs, en 2 moitiés parallèles. PY = python avec bpy 5
cd "$(dirname "$0")"; export TH=2 ECH=.5 SPP=12; mkdir -p rendu/fond rendu/jeu
A=(ciel1 cabine ciel2 moteur chute indemnes marche encercles conduits observe chance reaction fruits menace fuite fuite2 choc fourche cherche decouvre panier cueille retour)
B=(devant sourire abonne annonce epreuve2 senchoc manger regarde fixe paschoix epreuve grimace effort2 effort3 dernier reste ouvre rire promesse nuages celeste question baisse repond cocos effort1 compte)
$PY tourner.py fond ${A[@]} & $PY tourner.py fond ${B[@]} & wait
$PY tourner.py jeu ${A[@]} & $PY tourner.py jeu ${B[@]} & wait
