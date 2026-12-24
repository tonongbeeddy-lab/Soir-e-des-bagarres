# Texte exact, minuté sur la voix -> sous_titres.json (affichage) et mots.json (lèvres)
import json
L = """0.0 1.05 Dans ce monde,|1.45 2.7 chacun naît avec une porte.|2.9 4.3 Derrière, ton pouvoir.|4.5 6.35 Les Huissiers ont pris toutes celles de ma ville.|6.6 8.45 J'ai sept jours pour les reprendre.|8.6 9.85 Elles se sont toutes envolées|9.95 10.95 vers celle-là.|11.1 12.4 La Grande Porte.|13.9 15.75 C'est pour qui, une porte aussi grande ?|16.1 16.8 Une porte,|16.95 18.15 c'est toujours à la taille|18.2 19.3 de celui qui passe.|20.1 21.4 Lui, il m'a suivi.|21.7 22.85 Il veut pas me dire son nom.|23.0 23.55 Kévin ?|23.9 24.35 Non.|24.7 25.45 Jean-Michel ?|25.7 26.2 Non.|27.6 28.15 Brigitte ?|28.5 31.0 C'est écrit dix mille, là.|31.4 33.1 D'accord, va pour Dix-Mille.|34.6 36.7 Quand quelqu'un meurt, sa porte reste.|37.0 39.1 Et quand on passe devant, on lui dit bonjour.|39.6 40.2 Bonjour.|40.5 41.2 Bonjour.|42.0 43.4 Dix-Mille, on est pressés.|43.9 45.1 Même quand on est pressé.|46.9 48.2 Bonjour, toi.|60.7 62.85 Avant l'hôtel, je me souviens de rien.|62.96 63.75 Que de cette porte,|65.5 67.65 et ça me regarde.|71.14 73.6 Pourquoi… t'es parti ?|74.5 76.4 Pour ramener tout le monde.|78.3 79.5 Plus que quatre.|89.9 91.2 Cinq cents mètres de haut.|91.3 92.8 Et accrochée dessus, une ville !|92.9 95.6 Depuis mille ans, ils essaient d'atteindre la poignée.|102.8 104.5 On monte jamais sans crochet, petit.|105.1 107.3 Barreau. Toute la ville tient sur son échelle.|109.54 111.5 Il me manque un barreau.|111.94 112.75 Un seul…|113.2 114.45 et je touche la poignée.|114.8 115.85 Pourquoi tu montes ?|116.0 116.95 Parce qu'en bas,|117.1 118.3 y a le troisième Huissier.|118.5 119.7 J'en ai battu un, moi.|119.8 120.75 Le septième ?|120.9 121.9 C'est le plus petit.|122.3 122.8 Lui…|123.04 123.95 il court jamais.|124.22 125.3 Il s'arrête jamais.|125.58 126.4 Et s'il toque…|126.6 127.2 réponds pas.|127.5 128.5 T'as répondu, toi ?|129.2 129.9 Deux fois.|130.2 131.0 Je suis poli.|131.3 132.5 Et à chaque fois,|132.7 134.8 il grave un trait rouge sur ma porte.|135.2 136.1 Et au troisième ?|136.6 137.5 Elle se ferme.|137.9 138.9 Pour toujours.|139.5 140.4 Ha ha !|140.5 142.6 Mais ici, petit, on risque rien !|143.0 144.0 Lui, il marche…|144.2 145.9 Et personne marche sur un mur !|146.4 147.75 Et si tu plantais ton crochet…|147.8 149.4 dans le trou, là-haut ?|149.6 151.1 Ça ferait le dernier barreau !|152.5 154.2 Quarante ans que je cherche,|154.5 155.8 et j'y ai jamais pensé !|158.62 159.5 C'était pas…|159.9 160.6 ma porte.|167.54 168.5 Il nous suivait…|168.92 169.7 depuis le début.|170.5 171.8 C'est pas possible…|175.18 175.85 Huis clos…|176.16 176.85 le Mur !|182.1 182.7 Barreau.|183.84 185.0 Dernière sommation.|185.9 187.1 Maintenant ou jamais !"""
S = [(float(a), float(b), t) for a, b, t in (l.split(' ', 2) for l in L.split('|'))]
if __name__ == '__main__':
    W = [(a, b, w) for w, a, b in json.load(open('whisper.json')) if any(c.isalpha() for c in w)]; M = []
    for a, b, t in S:
        m = [w for w in t.split() if any(c.isalpha() for c in w)]; n = [w for w in W if a - .12 <= w[0] < b]
        plat = lambda s: ''.join(c for c in s.lower() if c.isalpha()); full = ''.join(plat(w) for w in m); 
        if ''.join(plat(w[2]) for w in n) == full:      # mêmes lettres : on garde le minutage de chaque mot
            k = 0; pos = []; 
            for x in n:
                for c in plat(x[2]): pos.append(x[0] + (min(x[1], x[0] + .8) - x[0]) * len([1 for p in pos if p >= x[0]]) / max(1, len(plat(x[2]))))
            for w in m: L_ = len(plat(w)); M.append([round(pos[k], 2), round(min(pos[k + L_ - 1] + .06, b), 2), w]); k += L_
        else:
            s = sum(len(plat(w)) + 1 for w in m); k = a
            for w in m: d = (b - a) * (len(plat(w)) + 1) / s; M.append([round(k, 2), round(k + d * .95, 2), w]); k += d
    json.dump(M, open('mots.json', 'w'), ensure_ascii=False)
    R = [[a - .04, b + .18, t] for a, b, t in S]
    for x, y in zip(R, R[1:]): x[1] = y[0] if y[0] - x[1] < .55 else x[1] + .25
    json.dump(R, open('sous_titres.json', 'w'), ensure_ascii=False); print(len(R), len(M), M[:12], [m for m in M if m[1] <= m[0]])
