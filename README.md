# Gangster in Benin

Jeu d'action 3D en monde ouvert situé à Cotonou. Il tourne dans le navigateur, sur téléphone et sur ordinateur.

## Lancer

Sers le dossier avec un serveur web simple, puis ouvre `index.html` :

    python3 -m http.server 8000

## Commandes

| Action | Ordinateur | Téléphone |
|---|---|---|
| Bouger | ZQSD ou flèches | Glisser à gauche |
| Regarder | Souris | Glisser à droite |
| Courir, sauter | Maj, Espace | Boutons |
| Agir, parler, entrer | E | Bouton vert |
| Monter, descendre | F | Bouton jaune |
| Viser, tirer ou frapper | Clic droit, clic gauche | Boutons |
| Changer d'arme | 1 à 7 par famille, G pour tout voir | Bouton Arme |
| Plonger, remonter | C, Espace | Boutons |
| Hélicoptère | Espace monter, Maj descendre, ZQSD | Monter, Descendre, manette |
| Avion | Z gaz, S frein, Espace nez en haut, Maj nez en bas | Gaz, manette |
| Sauter en parachute, ouvrir la voile | F en vol, puis E | Bouton jaune, puis bouton vert |

## Ton visage dans le jeu

À la création du personnage, « Créer avec ma photo » (puis Pause, « Mon visage » pour y revenir) fait un personnage qui te ressemble : forme du visage, teinte de peau, coiffure et barbe, à ajuster ensuite. La photo est lue sur l'appareil, elle n'est ni envoyée ni gardée ; seules des proportions restent dans la sauvegarde. Chacun utilise sa propre photo.

- `js/avatar.js` lit la photo avec MediaPipe (`vendor/mediapipe/`, téléchargé seulement si on ouvre cet écran).
- `js/visage.js` adapte la tête du personnage. `js/visage-ancres.js` vient de `node tools/build_visages.mjs`, à relancer si les têtes changent.

## Modes

- Histoire : scène d'ouverture filmée, puis sept chapitres avec dialogues à choix. Un repère à l'écran montre toujours où aller. « Passer la scène » saute le film.
- Missions : les six missions du port.
- Balade : aucune contrainte.
- Course : trois circuits contre cinq pilotes.

Le mode se change à l'accueil ou dans Pause.

## Voix

Toutes les phrases sont dans `voix/TEXTES.md`. Une voix se dépose dans `voix/` sous son numéro (`h01.mp3`), puis se déclare dans `voix/liste.json` : `{ "h01": ["h01.mp3", 3.2] }` (fichier, durée en secondes). Sans fichier, le jeu affiche le texte seul.

## Lieux et activités

- Banques (F sur la carte) : braquage des caisses et du coffre.
- Base militaire (P) : prison. On paie, on se bat pour gagner l'argent, ou Afi vient en mode histoire.
- Gym (S), salles de jeux (L), marché Dantokpa (K), départ des courses (C).
- Sous-marin à la base nautique : Espace et C pour monter et descendre.
- Grand fond : à la base nautique, « Plongée à 10 000 mètres ». On peut aussi conduire le sous-marin au large, au-delà du récif. Une fosse descend jusqu'à 10 000 m : pilote automatique par paliers, vue par le hublot, carnet de 32 espèces, prime au fond.
- Espace : F ouvre Destinations. Sortie en combinaison, huit astres où se poser, galaxies, nébuleuses, trou noir.

- Base nautique (N sur la carte) : jet-ski, tenue de plongée, sortie au récif.
- Aéroport de Cotonou (J) : hélicoptère, jets, saut en parachute. Une cible attend au centre du Stade de l'Amitié.
- Prestige Motors (V) : voitures de luxe.
- Base militaire : char d'assaut, à voler.
- Space B (B) : fusée, vol spatial, retour en fusée ou en parachute.

- TGV (G) : deux gares au nord. Le train roule seul, ou tu le conduis avec Gaz et Frein (Z et S).
- Bars et danse (D) : Egidio Club, Bar Le TGV, Bar des Écureuils. Grande soirée avec foule, DJ et lasers : on danse, on s'assoit, on commande, on offre une tournée.
- Stade de l'Amitié : match Bénin - Argentine en continu, tribunes ouvertes.
- Savane, rivière et mer : girafes, éléphants, lions, hippopotames, crocodiles, baleine, requin-baleine. Chiens, chats, chèvres et poules en ville.
- Système solaire : après l'orbite, continue d'accélérer. Chaque astre atteint rapporte 20 000 F.

### Savalou
Le taxi-brousse jaune, sur la place de l'Amazone (à gauche, au bord de la route), emmène à Savalou : palais royal et son portail, arbre des rois, rond-point, roi au buffle, panthéon panafricain, statues à la hache, gueule de la panthère, stade, collines à escalader et cascade. Le même taxi ramène à Cotonou. On ne part pas pendant une mission ni quand la police cherche le joueur. Les collines à vasques et la cascade viennent de vidéos tournées ailleurs (Dassa, nord du pays) : elles sont là pour le plaisir du jeu.

`js/savalou.js` construit la ville à l'arrivée seulement ; ses modèles (`assets/savalou.*`, `tools/build_savalou.py`) ne sont téléchargés qu'au premier voyage (valeur 2 dans `js/poids.js`). Une autre ville se fait sur le même modèle. Le marché de Gbégamey (`assets/gbegamey.*`) est posé à Cotonou, entre l'aéroport et la ville.

### Porto-Novo
Le même taxi-brousse (choix de la ville au moment de monter) emmène à Porto-Novo : place et statue du roi Toffa, Grande Mosquée, musée international du vodun, festival des masques (Zangbéto, Egungun, Guèlèdè, tambours, tribunes), pontons de bois et jardins maraîchers, deux ponts sur la lagune, grand marché, maisons afro-brésiliennes. Les zémidjans y roulent en chemise bleue. On peut aussi aller directement d'une ville à l'autre.

`js/voyage.js` gère les trajets pour toutes les villes ; `js/portonovo.js` et `js/savalou.js` décrivent chacune la leur. Modèles : `assets/portonovo.*`, fabriqués par `tools/build_portonovo.py`. `js/parc.js` dessine le décor répété de ces villes (proche : en détail, un par un ; loin : grands groupes légers). Au premier voyage, `chauffe()` (`js/jeu.js`) envoie tout à la carte graphique derrière l’écran de trajet, et la ville quittée est retirée de la scène.

### Matières photographiées
Sols, murs, bois, tuiles, écorces et nuages viennent de photos libres de droits (Poly Haven, licence CC0), réunies par `tools/build_photo.py` dans `assets/ph_*.webp` et chargées après l'accueil (`photos()` dans `js/pack.js`). Avant leur arrivée, le jeu affiche ses matières calculées.

### Sofitel de Cotonou
Au bord de la route côtière, face à la mer : la façade courbe en pierre, qui descend en escalier à droite, la grande piscine avec ses îlots de palmiers, ses chaises longues dans l'eau, ses parasols, la paillote et le tennis.
- **On entre partout** : hall, bar, ascenseur, couloirs, toit, et les 102 chambres et suites, chacune à sa vraie place dans l'immeuble. On s'approche d'une porte et on ouvre. Certaines chambres sont occupées.
- **Prendre une chambre** à la réception (5 000, 15 000 ou 45 000 F pour 3 nuits). Dans sa chambre : dormir sauvegarde la partie et rend la vie, la penderie change la tenue. Dans toutes : télévision, minibar, douche, balcon.
- `js/sofitel.js` : plan de l'immeuble, collisions, étages, réception, piscine ; chargé quand le joueur approche. Seuls l'étage et les chambres visités sont dessinés de l'intérieur.
- Modèles : `assets/sofitel.*`, fabriqués par `tools/build_sofitel.py` (le même plan y est écrit : changer l'un oblige à changer l'autre).

### Soirée de l'Egidio Club
Les trois bars (Egidio Club, Bar Le TGV, Bar des Écureuils) s'ouvrent sur une grande salle : plafond à caissons et néons verts, bleus et rouges, enseigne à diodes « Bienvenue à la soirée », lasers, scène et DJ, piste lumineuse, bar, coin cuisine avec le chef, une centaine de personnes à table, debout ou sur la piste, serveuse au plateau et porteur de casier.
- **À faire** : danser, s'asseoir à une place libre, commander au bar ou à la cuisine, offrir une tournée, saluer, demander un autre son au DJ (dès qu'il y a au moins deux sons).
- **Ajouter les sons de la soirée** : poser les mp3 dans `sons/` et les nommer dans la liste `SOIREE` de `js/son.js`, `['soiree1.mp3', 'Titre']`. Ils s'enchaînent, et les basses commandent la piste et les lumières. Liste vide : le DJ joue le groove d'origine, fait par le code.
- `js/club.js` : salle, foule (silhouettes en grand nombre qui bougent en rythme, fines de près, légères de loin), personnel, lumières. La salle se charge quand on approche d'un bar.
- `js/vip.js` : salon VIP, videur, passe, courses du patron
- Modèles : `assets/soiree.*`, fabriqués par `tools/build_soiree.py` ; la lumière des lampes y est cuite, et le plan (tables, places, lampes, collisions) voyage avec le modèle.

### Salon VIP de l'Egidio Club
Au fond à droite de l'entrée de la grande salle : une porte de velours gardée par un videur. Il faut le **passe VIP** : 100 000 F, ou offert dès 5 missions ou chapitres réussis (`save.vip`, `PRIX` et `GAGNE` dans `js/vip.js`). À l'intérieur : danseuses et invités en tenue de soirée, piste, banquettes, champagne offert (santé pleine et protection), et le patron, qui confie des courses payées 45 000 F et marque les cauris cachés.
- Modèles : `assets/vip.*`, fabriqués par `tools/build_vip.py`. Tenues de soirée (haut court et mini-jupe, ensemble à strass, robe lacée doublée) : `assets/boite.*`, fabriquées par `tools/build_boite.py`.

### Échangeur de Godomey et université d'Abomey-Calavi
À l'ouest de Cotonou, au bout de la route côtière (aucun voyage à payer) : le viaduc à deux sens de l'échangeur de Godomey, sa bretelle en boucle, la voie du sol, la route de Ouidah, le village et le bas-fond. On roule et on marche dessus comme dessous. Plus loin, le campus : portail d'entrée, monument du cinquantenaire, facultés de droit et des lettres, rectorat, Maison de l'enseignant, chaire Unesco, résidence, bibliothèque, cantine, jardin botanique, ânes, et l'École supérieure Le Faucon juste avant l'entrée.

- `js/echangeur.js` : tracé des voies, hauteurs du viaduc, réseau suivi par les voitures (calcul pur).
- `js/calavi.js` : décor, collisions, éclairage, chargé quand le joueur approche.
- `W.floorY(x, z, y)` : passer `y`, la hauteur de celui qui demande, pour distinguer le dessus et le dessous du pont.
- Modèles : `assets/calavi.*`, fabriqués par `tools/build_calavi.py`.

### Godomey, le ghetto
Au bord de la mer, au sud-est du marché Dantokpa (« Ghetto » dans la carte) : immeubles de briques à escaliers de secours, graffitis, piste de breakdance avec gros poste, fumeurs, skatepark, panier de basket, échoppes de tôle.
- Sur la piste en damier : **Faire du breakdance** (le cercle applaudit et jette des pièces) ; bouger pour arrêter.
- Près des pneus et de la rambarde : **Prendre un skate** ; Sauter fait le ollie, les rampes se montent vraiment.
- Près des gens : **Saluer**.

`js/ghetto.js` place le décor, les habitants et les actions ; modèles dans `assets/ghetto.*` (`tools/build_ghetto.py`). Le nombre d'habitants suit la qualité (8, 13 ou 17). Le même fichier pose les toits de tôle et le mur d'affiches de Dantokpa. La police roule en pick-up camouflé bleu (`benne_police` et `patrouille` dans `tools/build_vehicles.py`).

## Ajouter ta musique

Dépose le fichier sous `musique/theme.mp3`, puis choisis « Ma musique » dans le menu Pause. « Choisir ma musique » lit aussi un fichier de l'appareil, sans l'envoyer nulle part.

## Organisation

- `js/jeu.js` : joueur, caméra, missions, boutiques, menus
- `js/monde.js` : ville, ciel, lumière, eau
- `js/ia.js` : circulation, passants, police
- `js/humains.js` : corps, mouvements, expressions du visage
- `js/voie.js` : les dames du bord de route, devant l'entrée de Godomey (appels, réplique des passants, « Parler », « Offrir un verre »). Toutes adultes et habillées
- `js/abysse.js` : grande fosse, animaux du fond, carnet, pilote automatique. L'origine verticale se décale tous les 1 536 m (`E.base`) ; la vraie profondeur est `E.prof`. Modèles : `tools/build_abysse.py` vers `assets/abysse`
- `js/lieux.js` : aéroport, stade, pas de tir, camp, showroom, base nautique, fond marin
- `js/engins.js` : pilotage de l'hélicoptère, des avions et du char
- `js/action.js` : explosions, projectiles, argent des dégâts, police volante, fusée
- `js/saut.js` : chute libre et parachute
- `js/rail.js` : voie, gares, TGV, dirigeables
- `js/match.js` : match de football et public
- `js/club.js` : grande salle de la soirée, foule, danse, lumières
- `js/faune.js` : animaux
- `js/ciel.js` : montagnes, nuages, vue d'altitude
- `js/intro.js` : scène d'ouverture et plans qui montrent le but
- `js/poursuite.js` : les bandits du début de l'histoire, la course jusqu'à la cachette d'Afi
- `js/histoire.js`, `js/choix.js`, `js/voix.js` : chapitres, dialogues à choix, voix
- `js/prison.js`, `js/banque.js`, `js/loisirs.js`, `js/course.js` : prison, braquages, gym et jeux, courses
- `js/cosmos.js` : trou noir, galaxies, combinaison, sol des planètes
- `js/espace.js` : Terre, système solaire, satellite
- `js/mer.js` : récif, poissons, équipement de plongée
- `js/arsenal.js` : réglages des armes
- `js/son.js` : bruitages et radio, synthétisés, sauf les coups de feu (`sons/`, découpés par `tools/tirs.py`)
- `tools/` : scripts Blender (`bpy`) qui fabriquent `assets/`

Les vêtements (robes, gilets, blazers, trenchs, sandales) sont coupés et drapés sur le corps dans Blender par `tools/tenues.py`, appelé par `build_humans.py`. Après `build_humans.py`, lance `build_lod.mjs`, puis `textures_web.py` (textures des tenues en WebP), `serre.py` et `poids.mjs`.

Le héros (corps `M3`) est sculpté par `tools/build_heros.py` (muscles dans `heros_muscles.py`, barbe, bonnet, vanilles, bandages, jogging et tatouages dans `heros_pieces.py`, écriture dans `heros_ecrit.py`) : `python3 tools/build_heros.py <makehuman-data/package> <sortie> <image des tatouages>`, puis `node tools/build_lod_heros.mjs <sortie> <meshoptimizer>`. Copie ensuite le contenu dans `assets/` et relance `serre.py heros herost`, `textures_web.py` et `poids.mjs`. Torse nu est une tenue comme les autres (`outfit: 'torse'`) ; `barbe`, `tatou` et le bonnet (`hat: 'durag'`) sont des choix de l'apparence. Les gilets et manteaux posés sur lui sont dans `herost.*`, téléchargé après l'accueil.

Le Baron (corps `M4`, assets/baron.*) vient de `tools/build_baron.py` : carrure et visage, puis débardeur, ceinture et tatouages (`baron_pieces.py`), bandana, casque et barbe (`baron_tete.py`). `python3 tools/build_baron.py <makehuman-data/package> <sortie> <image des tatouages>`, puis `node tools/build_lod_baron.mjs <sortie> <meshoptimizer>`, copie dans `assets/`, `python3 tools/serre.py baron`, `python3 tools/textures_web.py` et `node tools/poids.mjs`.

L'actrice Afi (corps `F3`) et la vendeuse de pain (corps `F4`) viennent de `tools/build_filles.py` : visages réglés sur des mesures puis peints (`filles_visages.py`), robe polo, ensemble camouflage et sandales (`filles_habits.py`), nattes, bonnet, sacs, bijoux et téléphone (`filles_pieces.py`). `python3 tools/build_filles.py <makehuman-data/package> <sortie>`, puis `node tools/build_lod_filles.mjs <sortie> <meshoptimizer>`, copie dans `assets/`, `serre.py filles`, `textures_web.py` et `poids.mjs`. Une tenue déjà cousue est gardée dans `tools/.tenues` ; `REFAIS=camo` la recoud. `assets/filles.*` est téléchargé après l'accueil. L'étal de pain vient de `tools/build_pain.py` (`assets/pain.*`) et la vente est dans `js/loisirs.js`.

Les visages fins viennent de `tools/build_tetes.py` : Maya (corps `F5`, tête sculptée gardée dans `tools/tetes.npz`), la peau de visage de chaque corps (`tetes_peau.py` : pores, lèvres, sourcils poil à poil, brillance dans le canal bleu de la normale), les cils, l'iris et les cheveux longs (`tetes_poils.py`). `python3 tools/build_tetes.py <makehuman-data/package> <sortie> [corps à peindre]`, copie dans `assets/`, `serre.py tetes`, puis `poids.mjs`. Les peaux d'origine du héros et du Baron, avant peinture, sont `tools/visage_H_nu.webp` et `tools/visage_B_nu.webp` : après `build_heros.py` ou `build_baron.py`, remplace-les puis relance `build_tetes.py`. `tools/emotions.py` refait les expressions sans recoudre les vêtements. La lumière de la peau, des yeux et des cheveux longs est dans `js/chair.js`.

Le grand sapin de Noël de la place de l'Amazone vient de `tools/build_sapin.py` (`assets/sapin.*`).

`build_engins.py`, `build_armes.py`, `build_lieux.py`, `build_saut.py`, `build_faune.py` et `build_rail.py` fabriquent les véhicules spéciaux, les armes, les lieux, le parachute, les animaux, le TGV et les dirigeables.

Après `build_vehicles.py`, `build_ville.py`, `build_engins.py`, `build_lieux.py`, `build_faune.py` ou `build_rail.py`, relance `build_lod_pack.mjs`. Termine toujours par `python3 tools/serre.py` puis `node tools/poids.mjs` : le jeu lit les `.txt` et la liste `js/poids.js`. Pour retrouver les `.bin`, lance `python3 tools/serre.py retour`.

### Fluidité
- Le décor a trois niveaux de détail (`lod`, `lod2` de `tools/build_lod_pack.mjs`). `details()` dans `js/monde.js` dessine en détail les objets proches, un par un ; le reste du secteur garde la version légère.
- Les ombres des petits objets et des personnages proches sont dessinées avec la version légère (`ombreLegere`, `porteOmbre`).
- Le bruit des sols, du ciel, de l'eau et des façades est lu dans deux petites textures (`B2`, `B3` dans `js/pack.js`). Les sols puis le ciel sont dessinés en dernier, seulement là où rien ne les cache.
- Si l'image est lente, `frame()` découpe le temps en petits pas : le jeu garde sa vitesse. `regle()` ajuste la netteté et garde le réglage trouvé.

### Chargement

`js/charge.js` télécharge d'abord ce qui sert à l'accueil (7 Mo). Les tenues de la liste `TARD` (`js/humains.js`) et les animaux arrivent pendant que le joueur est au menu ; s'il lance une partie avant la fin, l'écran de chargement revient le temps de finir. Une copie reste sur l'appareil : les visites suivantes ne retéléchargent que les fichiers changés (empreintes de `js/poids.js`).

L'écran de chargement montre l'affiche du jeu (`assets/images/affiche.webp`) et un coup de pistolet dont la balle avance jusqu'à 100 %. Le pistolet et la balle sont rendus dans Blender par `python3 tools/build_chargement.py DOSSIER`.

Voir `CREDITS.md` pour les composants tiers.

## Version en ligne avec comptes Google

Sans réglages, le jeu se joue sans compte et n'enregistre rien. Pour la version en ligne :

1. Remplir `tools/firebase.json` avec `apiKey`, `authDomain` et `projectId` du projet Firebase.
2. Coller `tools/firestore.rules` dans Firestore (onglet Règles), avec l'adresse Google de l'admin à la place de `ADRESSE_ADMIN`.
3. `node tools/site.mjs DOSSIER` prépare le site à déposer chez l'hébergeur, puis ajouter son adresse aux domaines autorisés de Firebase Authentication.

`js/compte.js` gère la connexion et envoie le temps joué toutes les deux minutes. `admin.html` affiche les joueurs, les visites et les durées. Le droit de les lire est donné par les règles Firestore, pas par la page.

## Boutons en verre

`js/verre.js` dévie l'image du jeu derrière chaque bouton (loupe, léger arc-en-ciel, ombre) ; `css/jeu.css` dessine le reflet du bord et les icônes. Un bouton ajouté dans `#tact` est pris en compte tout seul. Réglage « Rapide », ou téléphone trop lent : le verre simple du CSS prend le relais.

### iPhone
Le jeu se joue dans Safari, iOS 16.4 ou plus, sans installation. Les dessins envoyés à la carte graphique sont rendus aussitôt (`legere`, `js/pack.js`) : Safari ferme la page au-delà d'environ 384 Mo. Dans le navigateur interne d'une application (TikTok, Facebook…), Google refuse la connexion : le jeu propose de copier le lien pour Safari. Contrôlé avec un iPhone simulé, pas sur un vrai téléphone.
