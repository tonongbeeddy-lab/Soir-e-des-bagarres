# Lagune City
Jeu de ville ouvert, original, inspiré du Bénin. Personnages, véhicules et armes fabriqués avec Blender, jeu en three.js.

- `fabrique.py` : personnages (`BLPY=<numpy, PIL> blender -b --python fabrique.py -- homme femme`), données CC0 via `../pov3d/fetch_mh.sh`
- `engins.py` : voitures, moto, avion, armes
- `web/` : le jeu. Essai local : `python3 -m http.server -d web`, puis http://localhost:8000
- Essai à plusieurs sans serveur : ouvrir deux onglets avec `?local=1`

## Activer Google et le jeu en ligne
1. Sur https://console.firebase.google.com, créer un projet gratuit.
2. Authentication : activer le fournisseur Google.
3. Realtime Database : créer une base.
4. Paramètres du projet, ajouter une application Web, et copier la configuration dans `web/config.js`.
5. `npx firebase-tools login`, puis `npx firebase-tools deploy --project <id>` depuis ce dossier.
