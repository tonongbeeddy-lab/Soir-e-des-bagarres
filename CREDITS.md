# Crédits

- **Three.js** (r180), licence MIT : `vendor/THREE-LICENSE`.
- **Barlow Condensed**, SIL Open Font License : `vendor/fonts/OFL.txt`.
- **MakeHuman** : maillage de base, vêtements, textures de peau et unités d'expression, pris dans le paquet npm `makehuman-data` puis transformés dans Blender. Les métadonnées du paquet citent MakeHuman, sous AGPL. À notre connaissance, l'équipe MakeHuman a ensuite placé ses ressources de base sous CC0. À vérifier avant toute diffusion commerciale.
- **Images de la Terre** (jour, nuit, relief, nuages) : images de la NASA, prises dans les exemples du paquet npm `three-globe` (licence MIT), réduites pour le jeu.
- **Nébuleuse de la Carène et Piliers de la Création** : images du télescope James Webb, NASA, ESA, CSA, STScI, réduites et découpées pour le jeu.
- **Photos des panneaux** : fournies par l'auteur du jeu, seulement recadrées et réduites.
- **Coups de feu** (`sons/`) : découpés dans une vidéo fournie par l'auteur du jeu. Droits à vérifier avant toute diffusion commerciale.
- **Firebase JS SDK** (Google), licence Apache 2.0, dans `vendor/firebase.min.js` : connexion et temps de jeu, chargé seulement dans la version avec comptes.
- **MediaPipe** (Google), licence Apache 2.0, dans `vendor/mediapipe/` : outil de lecture 0.10.14 et modèles « Face Landmarker » et « Hair Segmenter ». Sert à créer son personnage avec sa photo, sur l'appareil du joueur.
- **Blender** (`bpy`) et **meshoptimizer** ont servi à fabriquer les modèles. Ils ne sont pas livrés avec le jeu.

- **Moteurs et coups de feu** (`sons/moteur_*`, `pistolet*`, `gros1`, `fusil*`, `mitraillette*`, `lourd*`, `pompe*`, `sniper*`, `canon*`, `recharge1`, `petarade*`) : enregistrements fournis par l'auteur du jeu, qui les déclare libres de publication, découpés par `tools/sons_jeu.py`.

Les robes, gilets, blazers, trenchs et sandales, la ville, les véhicules, les bâtiments, la statue, les missions, les autres sons et la radio sont faits pour ce jeu. Les lieux s'inspirent de Cotonou et de Ouidah, sans en être des copies exactes. Personnages et marques sont fictifs. Les voitures de luxe portent des noms inventés. Certaines armes gardent leur désignation usuelle, sans logo ni lien avec un fabricant.

## Plan de Cotonou
Rues et emplacements du quartier de la Marina : © contributeurs OpenStreetMap (licence ODbL), via Overture Maps. Distances raccourcies, bâtiments éclaircis (tools/trace_marina.py).
Ganhi, Tokpa et Akpakpa : mêmes données et même licence (tools/trace_ganhi.py).

## Mur peint du port de Cotonou
Les fresques (`assets/fresques1.webp`, `assets/fresques2.webp`) viennent de photos fournies par l'auteur du jeu, redressées, nettoyées et réduites. Les œuvres appartiennent à leurs artistes (signatures lisibles : « Reny RBS Crew », « TSA ») et les photos à leurs photographes (mentions lisibles : Got2Globe, Présidence du Bénin). Accord à demander avant toute diffusion commerciale. Les quatre panneaux de motifs (cauris, roues bleues, COTONOU, BÉNIN) sont faits pour ce jeu.

## Concert de l'Esplanade
La musique (`sons/concert_egidio.mp3`) est un morceau de l'auteur du jeu, fourni par lui. Scène, écrans et artistes sont faits pour ce jeu (`tools/build_concert.py`) ; le chanteur est un personnage inventé. Les cris du public (`sons/foule*.mp3`) sont découpés dans une vidéo fournie par l'auteur du jeu, sur des moments sans musique. Droits à vérifier avant toute diffusion commerciale.
