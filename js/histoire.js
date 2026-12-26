// Mode histoire : chapitres, scène du bar et répliques de prison. Le dernier champ d'une réplique est le numéro de sa voix (voix/<numéro>.mp3).
export const PERSOS_H = {
  afi: { nom: 'Afi', L: { sex: 'F', body: 'F3', skin: '#8f532f', outfit: 'camo', top: '#1b1b1f', bottom: 50, accent: '#eeeae2', shoes: 'claquettes', shoeColor: '#7d7f63', hair: 'ras', hat: 'bonnet', hatColor: '#a9abb0', acc: 'actrice' } },
  naya: { nom: 'Naya', L: { sex: 'F', body: 'F2', skin: '#5a3423', outfit: 'robe_soir', top: '#8a1226', bottom: '#8a1226', accent: '#e8c46a', shoes: 'cuir', shoeColor: '#1a1214', hair: 'afro', hat: null, hatColor: '#222' } },
  commissaire: { nom: 'Commissaire Houéto', L: { sex: 'M', body: 'M2', skin: '#432619', outfit: 'costume', top: '#23303f', bottom: '#23303f', accent: '#c9a24a', shoes: 'cuir', shoeColor: '#15120f', hair: 'ras', hat: null, hatColor: '#222' } },
  detenu: { nom: 'Le Vieux', L: { sex: 'M', body: 'M1', skin: '#3a2116', outfit: 'tee', top: '#d9702a', bottom: '#d9702a', accent: '#fff', shoes: 'baskets', shoeColor: '#ddd', hair: 'ras', hat: null, hatColor: '#222' } },
};
// Ouverture du mode histoire : une réplique par plan (js/intro.js)
export const INTRO = [
  ['moi', 'neutre', 'Cotonou. Dix ans que je n’ai pas revu ma ville.', 'i01'],
  ['moi', 'colere', 'On m’a tout pris : mes amis, mon argent, mon nom. Aujourd’hui, je reviens.', 'i02'],
  ['commissaire', 'peur', 'Patron, il est revenu. Mes hommes l’ont vu à l’aéroport.', 'i03'],
  ['boss', 'colere', 'Dix ans, et il ose remettre les pieds dans ma ville ?', 'i04'],
  ['boss', 'colere', 'Mets sa tête à prix, Houéto. Je le veux avant demain matin.', 'i05'],
  ['commissaire', 'joie', 'Ce sera fait, Baron.', 'i06'],
  ['moi', 'neutre', 'Le Baron croit que cette ville est à lui. Il a oublié d’où je viens.', 'i07'],
  ['zem', 'joie', 'Voilà, chef. Place de l’Amazone ! Garde la moto, on m’a dit de te la laisser.', 'i08', 'Le zémidjan'],
  ['moi', 'joie', 'Afi. Elle m’a attendu tout ce temps.', 'i09'],
];
// La poursuite (js/poursuite.js) : ce qui se dit avant et après
export const POURSUITE = {
  bandit: ['bandit', 'colere', 'C’est lui ! Sa tête vaut cinquante millions. Attrapez-le !', 'i10', 'Un bandit'],
  moi: ['moi', 'peur', 'Les hommes du Baron ! Il faut que je rejoigne Afi, vite !', 'i11'],
  cache: ['bandit', 'colere', 'Il a disparu ! Fouillez toutes les rues !', 'i12', 'Un bandit'],
};
// Ce que crient les hommes du Baron pendant la poursuite et les bagarres. Les deux premières phrases sont dites par leur chef.
/** Les apprentis des tokpa-tokpa (js/tokpa.js). */
export const APPRENTI = [['apprenti', 'joie', 'Hé ! Tu vas où ?', 't01'], ['apprenti', 'joie', 'Calavi ! Calavi ! Calavi !', 't02'], ['apprenti', 'joie', 'Glo ! Glo ! Glo-Djigbé !', 't03'], ['apprenti', 'joie', 'Vous allez où ?', 't04'], ['apprenti', 'joie', 'Calavi ou Glo ? Monte, on part !', 't05'], ['apprenti', 'joie', 'Une place ! Une place, on bouge !', 't06'], ['apprenti', 'joie', 'Tokpa ! Tokpa ! Tokpa !', 't07'], ['apprenti', 'joie', 'Akpakpa ! Akpakpa, on y va !', 't08'], ['apprenti', 'joie', 'C’est bon chauffeur, avance !', 't09']];
export const CRIS = [
  ['bandit', 'colere', 'Il est là ! Barrez-lui la route !', 'g01'], ['bandit', 'colere', 'Cinquante millions !', 'g02'],
  ['bandit', 'colere', 'Arrête-toi !', 'g03'], ['bandit', 'colere', 'Tu es mort !', 'g04'], ['bandit', 'colere', 'Par là, par là !', 'g05'],
  ['bandit', 'colere', 'C’est lui !', 'g06'], ['bandit', 'colere', 'Dégage de notre port !', 'g07'], ['bandit', 'colere', 'Tu vas le regretter !', 'g08'],
];
export const CACHETTE = [-160, 103, 0];
export const HISTOIRE = [
  { t: 'Le retour', qui: 'afi', at: CACHETTE, prix: 10000, steps: [
    { poursuite: 1, but: 'Afi', txt: 'Cours ! Rejoins Afi.' },
    { say: [['afi', 'joie', 'Mon chéri ! Tu es enfin revenu. Cotonou n’était pas pareille sans toi.', 'h01'], ['moi', 'joie', 'Afi. Je t’avais promis de revenir. Et je suis revenu pour devenir quelqu’un.', 'h02'], ['afi', 'peur', 'Fais attention. Le commissaire Houéto a mis ta tête à prix. Il paie tout le monde pour te trouver.', 'h03'], ['moi', 'neutre', 'Il me faut un contact. On m’a parlé d’un bar, ce soir.', 'h04'], ['afi', 'colere', 'Alors vas-y, écoute, et ne fais confiance à personne. Surtout pas aux jolis sourires.', 'h05']] },
    { attend: 'bar', lieu: 'club', pres: [40, -12], heure: 21, but: 'Le bar', txt: 'Va au bar et entre.' }, { fuir: 1, txt: 'Sème la police.' },
    { say: [['moi', 'colere', 'Afi, c’était un piège. La fille du bar m’a vendu à la police.', 'h06'], ['afi', 'colere', 'Je t’avais prévenu ! Bon, tu es vivant, c’est tout ce qui compte. Va voir Kpakpa, il a un plan.', 'h07']] }] },
  { t: 'La banque du Golfe', qui: 'kpakpa', at: [-41, -139.6, 0], prix: 40000, steps: [
    { say: [['kpakpa', 'joie', 'Voilà l’homme que toute la police cherche ! J’ai un coup énorme. La banque du Golfe.', 'h08'], ['moi', 'surprise', 'Une banque ? En plein jour ?', 'h09'], ['kpakpa', 'neutre', 'Trois minutes, pas une de plus. Tu fais lever les mains, tu vides les caisses, et le coffre si tu as du courage.', 'h10'], ['moi', 'joie', 'Du courage, j’en ai. Prépare la voiture.', 'h11']] },
    { arme: 'pistolet' }, { attend: 'banque', lieu: 'banque', txt: 'Braque la banque du Golfe.' }, { fuir: 1, txt: 'Sème la police avec le butin.' }, { say: [['moi', 'joie', 'Kpakpa, le sac est plein. On est riches, mon frère !', 'h12']] }] },
  { t: 'Le Grand Prix', qui: 'sedjro', at: [-151, 139.2, 0], prix: 50000, steps: [
    { say: [['sedjro', 'joie', 'Petit, les hommes du Baron ne respectent qu’une chose : la vitesse.', 'h13'], ['moi', 'joie', 'Alors ils vont me respecter. Où est la ligne de départ ?', 'h14'], ['sedjro', 'neutre', 'Sur l’avenue. Finis sur le podium, et le Baron voudra te rencontrer.', 'h15']] },
    { attend: 'course', at: [104, 149, 7], txt: 'Va à la ligne de départ et finis sur le podium.' }, { say: [['moi', 'joie', 'Ils ont mangé ma poussière. Le Baron sait qui je suis, maintenant.', 'h16']] }] },
  { t: 'Vingt mètres sous la mer', qui: 'akouvi', at: [321.8, -60, -1.57], prix: 60000, steps: [
    { say: [['akouvi', 'peur', 'Le Baron a coulé un bateau avec toutes ses archives. Il croit que personne n’ira les chercher.', 'h17'], ['moi', 'surprise', 'Au fond de l’océan ? Avec les requins ?', 'h18'], ['akouvi', 'joie', 'J’ai un ami qui prête un sous-marin. Regarde bien les coraux, c’est magnifique là-dessous.', 'h19']] },
    { veh: 'sousmarin', txt: 'Monte dans le sous-marin, au ponton.' }, { attend: 'epave', epave: 1, txt: 'Descends jusqu’à l’épave et récupère les archives.' }, { say: [['moi', 'neutre', 'J’ai les archives. Tous les noms y sont, même celui du commissaire Houéto.', 'h20']] }] },
  { t: 'La base', qui: 'afi', at: CACHETTE, prix: 80000, steps: [
    { say: [['afi', 'peur', 'Donne ces archives à la presse, ce soir, près du jardin de Mathieu. Mais je sens que ça va mal tourner.', 'h21'], ['moi', 'neutre', 'Si je ne reviens pas, tu sais où me chercher.', 'h22'], ['afi', 'tristesse', 'Je viendrai. Même s’il faut casser les murs.', 'h23']] },
    { go: [-60, 158, 6], txt: 'Va au rendez-vous.' }, { perso: 'commissaire', at: [-60, 163.5, 3.14] },
    { say: [['commissaire', 'joie', 'Bonsoir. La presse ne viendra pas. Moi, par contre, je t’attendais.', 'h24'], ['moi', 'colere', 'Houéto. Combien le Baron te paie pour trahir ton pays ?', 'h25'], ['commissaire', 'colere', 'Assez pour que tu finisses ta vie à la base militaire. Emmenez-le !', 'h26']] },
    { prison: 1 }, { attend: 'evade', txt: 'Tiens bon : Afi prépare quelque chose.' }, { fuir: 1, txt: 'Sème l’armée et la police.' }, { say: [['moi', 'joie', 'Tu as vraiment cassé les murs pour moi.', 'h27'], ['afi', 'joie', 'Je te l’avais dit. Maintenant, on va chercher le Baron.', 'h28']] }] },
  { t: 'Le dernier Caïman', qui: 'sedjro', at: [-88, -112.5, 0], prix: 250000, steps: [
    { say: [['sedjro', 'peur', 'Le Baron est au port avec toute sa garde. C’est ce soir ou jamais.', 'h29'], ['moi', 'colere', 'Alors c’est ce soir. Il va payer pour tout ce qu’il a pris.', 'h30']] },
    { arme: 'ak47' }, { go: [214, 172, 14], txt: 'Va au port.' }, { ko: [[203, 192], [212, 193], [222, 193], [232, 192], [242, 206], [226, 200, 'boss']], txt: 'Mets le Baron et sa garde hors de combat.' }, { fuir: 1, alerte: 3, txt: 'Sème la police.' }, { say: [['moi', 'joie', 'C’est fini, Afi. Cotonou est à nous.', 'h31'], ['afi', 'joie', 'Cotonou ? Et pourquoi pas la Lune, pendant que tu y es ?', 'h32']] }] },
  { t: 'Plus haut que tout le monde', qui: 'afi', at: CACHETTE, prix: 500000, steps: [
    { say: [['moi', 'joie', 'Tu parlais de la Lune, l’autre soir. J’ai loué la fusée.', 'h33'], ['afi', 'surprise', 'Tu es complètement fou ! Alors plante notre drapeau là-haut, et reviens vite.', 'h34']] },
    { attend: 'lune', lieu: 'fusee', txt: 'Prends la fusée et marche sur la Lune.' }, { say: [['moi', 'joie', 'Un petit pas pour moi, un grand pas pour Cotonou.', 'h35'], ['afi', 'joie', 'Je te vois d’ici, mon gangster. Rentre à la maison.', 'h36']] }, { fin: 1 }] },
];
// Scène du bar : q = réplique, r = réponses [texte, suite, voix], auto = suite si le joueur ne répond pas
export const BAR = {
  a: { q: ['naya', 'joie', 'Bonsoir. Je ne t’ai jamais vu ici. Moi, c’est Naya. Tu m’offres un verre ?', 'b01'], r: [['Avec plaisir, assieds-toi.', 'b', 'b02'], ['Je cherche quelqu’un, pas un verre.', 'c', 'b03']], auto: 'b' },
  b: { q: ['naya', 'joie', 'Un vrai gentleman. C’est rare à Cotonou. Tu travailles dans quoi ?', 'b04'], r: [['Les affaires. Un peu de tout.', 'd', 'b05'], ['Je préfère ne pas en parler.', 'd', 'b06']], auto: 'd' },
  c: { q: ['naya', 'surprise', 'Tout le monde cherche quelqu’un, ici. Tu l’as peut-être déjà trouvé.', 'b07'], r: [['Peut-être bien.', 'b', 'b08'], ['Tu connais du monde, toi ?', 'd', 'b09']], auto: 'd' },
  d: { q: ['naya', 'neutre', 'Tu sais, on parle beaucoup de toi en ville. On dit que tu n’as peur de rien.', 'b10'], r: [['Qui dit ça ?', 'e', 'b11'], ['Les gens parlent trop.', 'e', 'b12']], auto: 'e' },
  e: { q: ['naya', 'joie', 'Des amis à moi. Ils sont curieux. Moi aussi, je suis curieuse.', 'b13'], r: [['Et qu’est-ce que tu veux savoir ?', 'f', 'b14'], ['Tes amis, ils sont où ce soir ?', 'g', 'b15']], auto: 'f' },
  f: { q: ['naya', 'joie', 'Écoute cette musique. J’adore cette chanson. Tu restes longtemps en ville ?', 'b16'], r: [['Le temps qu’il faudra.', 'h', 'b17'], ['Ça dépend de toi.', 'h', 'b18']], auto: 'h' },
  g: { q: ['naya', 'peur', 'Pas loin. Ne regarde pas la porte comme ça, tu vas me rendre nerveuse.', 'b19'], r: [['Tu as l’air nerveuse, oui.', 'h', 'b20'], ['Pardon. Continue.', 'f', 'b21']], auto: 'h' },
  h: { elan: 1, q: ['naya', 'joie', 'Il y a trop de bruit ici. Viens, on passe la nuit ensemble.', 'b22'], r: [['D’accord, je te suis.', 'oui', 'b23'], ['Non merci. Je rentre.', 'non', 'b24']], auto: 'h2' },
  h2: { q: ['naya', 'neutre', 'Alors ? Tu ne dis rien ? Je ne vais pas attendre toute la nuit.', 'b25'], r: [['D’accord, je te suis.', 'oui', 'b23'], ['Non merci. Je rentre.', 'non', 'b24']], auto: 'h' },
  oui: { q: ['naya', 'joie', 'Désolée, mon beau. Ta tête valait trop cher. Commissaire, il est à vous !', 'b26'], fin: 'police' },
  non: { q: ['naya', 'colere', 'Dommage. On me paie aussi si tu es mort.', 'b27'], fin: 'pistolet' },
  dehors: { q: ['moi', 'colere', 'Personne ne bouge ! Reculez, ou ça va mal finir !', 'b28'], fin: 'otage' },
};
// Bavardage dans les bars et boîtes, hors de l'histoire
export const BAVARDE = {
  a: { q: ['naya', 'joie', 'Salut ! La musique est bonne ce soir, non ?', 'c01'], r: [['Excellente. Tu viens souvent ?', 'b', 'c02'], ['Je préférais le DJ d’hier.', 'c', 'c03']], auto: 'b' },
  b: { q: ['naya', 'joie', 'Tous les vendredis. Le reste du temps, je vends des pagnes à Dantokpa.', 'c04'], r: [['Le plus grand marché du pays !', 'd', 'c05'], ['Et les affaires marchent ?', 'd', 'c06']], auto: 'd' },
  c: { q: ['naya', 'surprise', 'Toi, tu as du goût. Ou alors tu n’en as pas du tout.', 'c07'], r: [['On verra bien.', 'b', 'c08']], auto: 'b' },
  d: { q: ['naya', 'neutre', 'On dit qu’il y a un sous-marin au ponton, et des coraux magnifiques au large.', 'c09'], r: [['J’irai voir ça.', 'e', 'c10'], ['Et les requins ?', 'e', 'c11']], auto: 'e' },
  e: { q: ['naya', 'joie', 'Fais attention à toi. Et reviens me raconter !', 'c12'], r: [['Promis.', 'a2', 'c13']], auto: 'a2' },
  a2: { elan: 1, q: ['naya', 'joie', 'Allez, encore un jus de bissap. C’est ma tournée.', 'c14'], r: [['Merci !', 'b', 'c15']], auto: 'b' },
};
export const REPLIQUES = {
  prison: ['commissaire', 'joie', 'Bienvenue à la base. Ici, on paie pour sortir, ou on ne sort pas.', 'p01'], vieux: ['detenu', 'neutre', 'Les gars de la cour ont de l’argent caché sur eux. Si tu sais te battre, tu sortiras vite.', 'p02'], libre: ['commissaire', 'joie', 'Le compte est bon. Tu es libre. Mais on se reverra.', 'p03'], raid: ['afi', 'colere', 'Mon amour, baisse-toi ! On fait sauter la porte !', 'p04'], monte: ['afi', 'joie', 'Vite, monte dans la voiture ! On rentre à la maison !', 'p05'],
  braquage: ['moi', 'colere', 'Tout le monde les mains en l’air ! C’est un braquage !', 'k01'], caisse: ['dame', 'peur', 'Ne tirez pas, je vous en supplie ! Prenez tout !', 'k02'], alarme: ['moi', 'peur', 'L’alarme ! Il faut filer, vite !', 'k03'], coach: ['kpakpa', 'joie', 'Allez, encore une ! Pas d’excuses !', 'k04'], depart: ['sedjro', 'joie', 'À vos marques… Trois, deux, un, partez !', 'k05'], gagne: ['sedjro', 'joie', 'Victoire ! Quel pilote, mesdames et messieurs !', 'k06'], trou: ['moi', 'peur', 'Non… Il m’attire… Je n’arrive plus à remonter !', 'k07'], soleil: ['moi', 'peur', 'Il fait trop chaud ! La coque est en train de fondre !', 'k08'], lune: ['moi', 'joie', 'C’est magnifique. On voit toute la Terre d’ici.', 'k09'],
};
