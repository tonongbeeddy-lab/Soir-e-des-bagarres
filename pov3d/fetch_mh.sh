#!/bin/bash
# Récupère les données MakeHuman (CC0) : maillage de base, morphologies, squelette, yeux.
# Seuls des fichiers de données sont lus (aucun code MakeHuman n'est exécuté).
set -e
cd "$(dirname "$0")"; mkdir -p mhdata; T=$(mktemp -d)
git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 "$T/mpfb2"
git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/makehumancommunity/makehuman "$T/mh"
(cd "$T/mh" && git sparse-checkout set --no-cone makehuman/data/eyes && git checkout -q HEAD)
D="$T/mpfb2/src/mpfb/data"
cp -r "$D/3dobjs" "$D/targets" "$D/textures" mhdata/
mkdir -p mhdata/rigs && cp "$D/rigs/standard/rig.game_engine.json" "$D/rigs/standard/weights.game_engine.json" mhdata/rigs/
cp -r "$T/mh/makehuman/data/eyes" mhdata/
cp "$T/mpfb2/LICENSE.ASSETS.md" mhdata/
rm -rf "$T"; echo ok
