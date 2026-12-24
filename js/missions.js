// Histoire originale. Chaque mission est une suite d'étapes lue par jeu.js.
export const PERSOS = {
  sedjro: { nom: 'Tonton Sèdjro', L: { sex: 'M', body: 'M2', skin: '#432619', outfit: 'chemise', top: 3, bottom: 3, accent: '#e8e2d4', shoes: 'cuir', shoeColor: '#3a2418', hair: 'ras', hat: 'beret', hatColor: '#7a1f18' } },
  akouvi: { nom: 'Akouvi', L: { sex: 'F', body: 'F1', skin: '#5a3423', outfit: 'tailleur', top: 0, bottom: 0, accent: '#f5e9cf', shoes: 'cuir', shoeColor: '#6b2a1c', hair: 'tresses', hat: 'foulard', hatColor: 0 } },
  kpakpa: { nom: 'Kpakpa', L: { sex: 'M', body: 'M1', skin: '#2f1b12', outfit: 'salopette', top: '#d9a02b', bottom: '#2b3a55', accent: '#d9a02b', shoes: 'cuir', shoeColor: '#2a1c14', hair: 'ras', hat: 'casquette', hatColor: '#26292f' } },
  boss: { nom: 'Le Baron Dossa', L: { sex: 'M', body: 'M4', skin: '#8f5236', outfit: 'debardeur', top: '#7d8087', bottom: '#17181f', accent: '#cbb58e', shoes: 'baskets', shoeColor: '#1b1b1e', hair: 'ras', barbe: 'grosse', hat: 'bandana', hatColor: '#1b204e', acc: 'baron' } },
  dame: { nom: 'Vendeuse', L: { sex: 'F', body: 'F2', skin: '#432619', outfit: 'tailleur', top: 2, bottom: 2, accent: '#fbf0d8', shoes: 'cuir', shoeColor: '#4a2418', hair: 'afro', hat: 'foulard', hatColor: 2 } },
  chef: { nom: 'Cuisinière', L: { sex: 'F', body: 'F1', skin: '#6f432c', outfit: 'tee', top: '#c9402e', bottom: '#2b3a55', accent: '#fff', shoes: 'baskets', shoeColor: '#b9b3a6', hair: 'tresses', hat: null, hatColor: '#222' } },
};
export const MISSIONS = [
  { t: 'Bonne arrivée à Cotonou', qui: 'sedjro', at: [-9, 169, 2.6], prix: 5000, steps: [
    { say: [['sedjro', 'joie', 'Te voilà enfin ! Bonne arrivée à Cotonou. Regarde qui t’accueille : l’Amazone elle-même.'], ['moi', 'joie', 'Tonton Sèdjro. Ça fait dix ans. La ville a changé.'], ['sedjro', 'tristesse', 'Oui. Et pas qu’en bien. Le Baron Dossa et ses Caïmans tiennent le port. Ils m’ont tout pris.'], ['moi', 'colere', 'Alors on va tout reprendre.'], ['sedjro', 'surprise', 'Doucement ! D’abord, va voir Akouvi au marché Tokpa. Prends le zém, là, au bord de la route.']] },
    { veh: 'zem', txt: 'Monte sur le zémidjan garé près de la place.' }, { go: [316, -60, 7], txt: 'Rejoins Akouvi au marché Tokpa.' },
    { perso: 'akouvi', at: [321.8, -60, -1.57] }, { say: [['akouvi', 'surprise', 'Mais… c’est toi ? J’ai failli ne pas te reconnaître !'], ['moi', 'joie', 'Akouvi ! Toujours les plus beaux pagnes de Tokpa.'], ['akouvi', 'joie', 'Et toujours les langues les mieux pendues. Tiens, prends ça pour t’installer. J’aurai du travail pour toi.']] }] },
  { t: 'Le colis de Tokpa', qui: 'akouvi', at: [321.8, -60, -1.57], prix: 15000, steps: [
    { say: [['akouvi', 'peur', 'Les Caïmans surveillent mes livraisons. J’ai un colis qui doit quitter le marché tout de suite.'], ['moi', 'neutre', 'Qu’est-ce qu’il y a dedans ?'], ['akouvi', 'colere', 'Leurs livres de comptes. Alors ne traîne pas : l’avion de la plage, deux minutes trente !']] },
    { take: [331.5, -134, 2.2], txt: 'Récupère le colis entre les étals.' }, { go: [-190, 178, 9], txt: 'Livre le colis à l’avion de la plage.', temps: 165 },
    { say: [['moi', 'joie', 'Colis livré. Avec ça, le Baron va très mal dormir.']] }] },
  { t: 'Zém express', qui: 'sedjro', at: [-151, 139.2, 0], prix: 20000, steps: [
    { say: [['sedjro', 'joie', 'Pour connaître une ville, il n’y a que deux métiers : policier ou zém.'], ['moi', 'degout', 'Policier, non merci.'], ['sedjro', 'joie', 'Alors mets les gaz ! Trois clients attendent. Conduis bien, ils paient mieux.']] },
    { veh: 'zem', txt: 'Trouve un zémidjan et monte dessus.' }, { client: [[-60, 139.6], [-108.6, -40]], txt: 'Prends le client' }, { client: [[-140, -8.4], [108.4, -70]], txt: 'Prends la cliente' }, { client: [[150, -8.4], [-30, 158.8]], txt: 'Prends le dernier client' }] },
  { t: 'Les Caïmans du port', qui: 'kpakpa', at: [-41, -139.6, 0], prix: 40000, steps: [
    { say: [['kpakpa', 'colere', 'Cinq Caïmans m’ont encore volé une caisse cette nuit. Au port, entre les conteneurs.'], ['moi', 'colere', 'Je vais la récupérer. Ta caisse et ta fierté.'], ['kpakpa', 'joie', 'Prends ce pistolet. Et reste à couvert : ils tirent mal, mais ils tirent souvent.']] },
    { arme: 'pistolet' }, { go: [214, 172, 14], txt: 'Va au port.' }, { ko: [[203, 192], [212, 193], [222, 193], [232, 192], [242, 206]], txt: 'Mets les Caïmans hors de combat.' }, { take: [222.5, 192, 2.4], txt: 'Récupère la caisse de Kpakpa.' }, { fuir: 1, alerte: 1, txt: 'Sème la police.' }, { say: [['moi', 'joie', 'Le port respire un peu mieux ce soir.']] }] },
  { t: 'La traversée', qui: 'akouvi', at: [44, -333.5, Math.PI], prix: 60000, steps: [
    { say: [['akouvi', 'peur', 'Le comptable du Baron se cache dans le village sur pilotis. Il veut parler.'], ['moi', 'surprise', 'En pirogue ? Tu sais que je nage comme une pierre.'], ['akouvi', 'joie', 'Alors ne tombe pas ! Suis la rivière vers l’est, jusqu’à la lagune.']] },
    { veh: 'pirogue', txt: 'Monte dans une pirogue.' }, { go: [408, -190, 9], txt: 'Rejoins le village sur pilotis.', eau: 1 }, { say: [['moi', 'neutre', 'Un sac étanche attaché au pilotis… Les preuves sont là.'], ['moi', 'joie', 'Le Baron dort ce soir près de l’avion. Dernière nuit tranquille.']] }] },
  { t: 'Le Baron', qui: 'sedjro', at: [-88, -112.5, 0], prix: 250000, steps: [
    { say: [['sedjro', 'peur', 'Le Baron est sur la plage, près de l’avion. Quatre gardes. Tu n’es pas obligé d’y aller.'], ['moi', 'colere', 'Il t’a pris dix ans, tonton. Je lui prends sa nuit.'], ['sedjro', 'tristesse', 'Reviens entier. Après, on se retrouve à l’arche de Ouidah, face à la mer.']] },
    { heure: 18.6 }, { go: [-172, 176, 13], txt: 'Va à la plage de l’avion.' }, { ko: [[-184, 190], [-192, 186], [-176, 200], [-200, 184], [-188, 198, 'boss']], txt: 'Mets le Baron et ses gardes hors de combat.' }, { fuir: 1, alerte: 3, txt: 'Les policiers corrompus arrivent. Sème-les !' }, { go: [-480, 172, 9], txt: 'Retrouve tes amis à l’arche de Ouidah.' },
    { perso: 'sedjro', at: [-483, 183, 0] }, { perso: 'akouvi', at: [-477.5, 183, 0] }, { say: [['sedjro', 'joie', 'C’est fini. Le port est libre, le marché aussi.'], ['akouvi', 'joie', 'Tokpa danse depuis une heure. Tu entends ?'], ['moi', 'joie', 'On rentre à la maison. Et cette fois, je reste.']] }, { fin: 1 }] },
];
export const CAURIS = [[0, 212], [-32, 178], [33, 206], [-214, 214], [-476, 214], [-500, 190], [-81, -150], [-100, -131], [-70, 24], [62, 66], [0, 30], [348, -270], [347, 48], [330, -10], [262, 190], [-318, 60], [-590, 168], [-262, -248], [130, -103], [90, -316]];
