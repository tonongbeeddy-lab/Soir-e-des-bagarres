/* =====================================================================
   faces.js — Expressions de visage redessinées d'après les vidéos de
   référence (style « anime Roblox » : grands yeux ovales cerclés de noir,
   paupière supérieure épaisse, petites pupilles, petite bouche, traits
   dessinés à la main, épais au milieu et fins aux extrémités).

   Zone de dessin : 512 × 512 = face avant de la tête. Fond transparent.

   API
     Faces.list                         -> noms des expressions
     Faces.svg(nom, opts)               -> chaîne SVG 512×512 transparente
     Faces.draw(ctx, nom, opts, taille) -> dessine sur un canvas 2D (synchrone)
     Faces.texture(THREE, nom, opts, taille, peau) -> { canvas, texture, set(nom, opts) }

   opts (facultatifs)
     look   : [x, y] de -1 à 1, direction du regard
     blink  : 0..1, à partir de 0.5 les yeux se ferment
     talk   : 0..1, ouverture de la bouche quand le personnage parle
     lashes : true pour ajouter des cils (personnages féminins)
     ink    : couleur des traits (défaut #141414)
   ===================================================================== */
(function (root) {
  'use strict';
  const INK = '#141414', WHITE = '#ffffff', PINK = '#ff7a9a', TEAL = '#2fd6c3', TEAL_L = '#b8fff6', TONGUE = '#b8394f';
  const ZOOM = 1.14, ZX = 256, ZY = 250;   // taille des traits sur la face
  const cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const mx = x => 512 - x;
  const ell = (cx, cy, rx, ry) => `M${cx - rx} ${cy} a${rx} ${ry} 0 1 0 ${2 * rx} 0 a${rx} ${ry} 0 1 0 ${-2 * rx} 0 Z`;
  const F = (d, fill, stroke, w) => ({ d, fill: fill || INK, stroke, w });
  const S = (d, w, stroke) => ({ d, stroke: stroke || INK, w: w || 8 });

  /* Trait « à la main » : courbe quadratique remplie, épaisse au centre,
     fine aux bouts (min = épaisseur relative aux extrémités). */
  function taper(x0, y0, cx, cy, x1, y1, w, min, col) {
    min = min == null ? 0.25 : min;
    const n = 22, A = [], B = [];
    for (let i = 0; i <= n; i++) {
      const t = i / n, u = 1 - t;
      const x = u * u * x0 + 2 * u * t * cx + t * t * x1, y = u * u * y0 + 2 * u * t * cy + t * t * y1;
      let dx = 2 * u * (cx - x0) + 2 * t * (x1 - cx), dy = 2 * u * (cy - y0) + 2 * t * (y1 - cy);
      const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l;
      const h = (w / 2) * (min + (1 - min) * Math.pow(Math.sin(Math.PI * t), 0.7));
      A.push([x - dy * h, y + dx * h]); B.push([x + dy * h, y - dx * h]);
    }
    const pts = A.concat(B.reverse()).map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1));
    return F('M' + pts.join(' L') + ' Z', col || INK);
  }
  const mirrorTaper = (x0, y0, cx, cy, x1, y1, w, min, col) => [taper(x0, y0, cx, cy, x1, y1, w, min, col), taper(mx(x0), y0, mx(cx), cy, mx(x1), y1, w, min, col)];

  /* ---------- briques d'yeux ---------- */
  // œil ovale classique : blanc, contour, paupière haute épaisse, petite pupille
  function eye(cx, cy, rx, ry, o, p) {
    p = p || {};
    const lx = cl(o.look[0] + (p.px || 0), -1, 1) * rx * 0.5, ly = cl(o.look[1] + (p.py || 0), -1, 1) * ry * 0.45;
    const out = [F(ell(cx, cy, rx, ry), WHITE, o.ink, p.outline || 10),
                 taper(cx - rx - 3, cy + 4, cx, cy - 2 * ry - 4, cx + rx + 3, cy + 4, p.lid || 16, 0.3, o.ink),
                 F(ell(cx + lx, cy + ly, p.pupil || 10, p.pupil || 10), o.ink)];
    if (o.lashes) out.push(...lash(cx, cy, rx, ry, o));
    return out;
  }
  function lash(cx, cy, rx, ry, o) {
    const s = cx < 256 ? -1 : 1, x = cx + s * rx * 0.86, y = cy - ry * 0.55;
    return [taper(x, y, x + s * 10, y - 8, x + s * 22, y - 12, 7, 0.2, o.ink), taper(x - s * 8, y - 12, x - s * 2, y - 22, x + s * 8, y - 30, 6, 0.2, o.ink)];
  }
  const shut = (cx, cy, rx, o) => taper(cx - rx, cy + 2, cx, cy + 16, cx + rx, cy + 2, 11, 0.25, o.ink);
  const blinkOr = (o, eyes, open) => o.blink >= 0.5 ? eyes.map(([cx, cy, rx]) => shut(cx, cy, rx, o)) : open();

  /* ---------- bouches pour parler (petites, comme les références) ---------- */
  const TALK = {
    round: (t, o) => [F(ell(256, 368, 13 + 8 * t, 5 + 18 * t), o.ink)],
    smile: (t, o) => [F(`M218 358 Q256 364 294 358 Q288 ${368 + 36 * t} 256 ${370 + 38 * t} Q224 ${368 + 36 * t} 218 358 Z`, o.ink),
                      F(ell(256, 362 + 30 * t, 14, 2 + 6 * t), TONGUE)],
    angry: (t, o) => [F(`M212 354 L300 354 Q300 ${366 + 36 * t} 256 ${368 + 38 * t} Q212 ${366 + 36 * t} 212 354 Z`, o.ink),
                      F(`M218 354 L294 354 L292 363 L220 363 Z`, WHITE)]
  };

  // éclair de douleur / colère turquoise (étoile irrégulière)
  function burst(cx, cy, r, rot) {
    const k = [1, .45, .92, .4, 1.05, .5, .88, .42, 1, .46, .95, .44], n = k.length, pts = [], pin = [];
    for (let i = 0; i < n; i++) {
      const a = rot + (i / n) * Math.PI * 2;
      pts.push((cx + Math.cos(a) * r * k[i]).toFixed(1) + ' ' + (cy + Math.sin(a) * r * k[i]).toFixed(1));
      pin.push((cx + Math.cos(a) * r * k[i] * .55).toFixed(1) + ' ' + (cy + Math.sin(a) * r * k[i] * .55).toFixed(1));
    }
    return [F('M' + pts.join(' L') + ' Z', TEAL, INK, 5), F('M' + pin.join(' L') + ' Z', TEAL_L)];
  }
  const blush = () => [0, 1, 2, 3].flatMap(i => {
    const x = 122 + i * 16;
    return [taper(x, 300, x + 6, 290, x + 14, 276, 7, 0.3, PINK), taper(mx(x), 300, mx(x + 6), 290, mx(x + 14), 276, 7, 0.3, PINK)];
  });

  /* ---------- LES EXPRESSIONS (une par visage des références) ---------- */
  const EXPR = {
    // visage de base
    neutre: { talk: 'round', draw: o => [
      ...blinkOr(o, [[186, 214, 50], [326, 214, 50]], () => [...eye(186, 214, 50, 40, o), ...eye(326, 214, 50, 40, o)]),
      ...(o.talk > .04 ? [] : [taper(236, 366, 256, 369, 278, 365, 9, .3, o.ink)])] },

    // garçon cheveux bruns, yeux tout noirs, petite grimace (« chassait »)
    choque: { talk: 'round', draw: o => [
      ...blinkOr(o, [[190, 212, 48], [322, 212, 48]], () => [190, 322].flatMap(cx => [
        F(ell(cx, 212, 54, 58), o.ink), S(ell(cx, 212, 44, 48), 4, WHITE),
        F(ell(cx - 14 + o.look[0] * 8, 196 + o.look[1] * 8, 9, 10), WHITE), F(ell(cx + 13, 228, 4, 4), WHITE)])),
      ...(o.talk > .04 ? [] : [F('M232 352 L284 348 Q292 348 292 356 L292 366 Q292 374 284 374 L234 376 Q226 376 226 368 L226 360 Q226 352 232 352 Z', WHITE, o.ink, 6),
        S('M228 362 L290 361', 3), S('M244 351 L244 375 M259 350 L259 375 M274 349 L274 374', 3)])] },

    // fille aux longs cheveux, très grands yeux ronds, petit « o » (« blesser »)
    surprise: { talk: 'round', draw: o => [
      ...blinkOr(o, [[196, 206, 52], [316, 206, 52]], () => [...eye(196, 206, 52, 56, o, { pupil: 8, lid: 14 }), ...eye(316, 206, 52, 56, o, { pupil: 8, lid: 14 })]),
      ...(o.talk > .04 ? [] : [F(ell(256, 372, 10, 12), WHITE, o.ink, 6)])] },

    // fille au centre, yeux plissés et sourcils froncés (méfiante)
    mefiante: { talk: 'angry', draw: o => [
      ...blinkOr(o, [[190, 218, 46], [322, 218, 46]], () => [190, 322].flatMap(cx => {
        const s = cx < 256 ? 1 : -1;
        return [F(`M${cx - 46} ${218 - 10 * s} L${cx + 46} ${218 + 10 * s} Q${cx + 44} 252 ${cx} 252 Q${cx - 46} 252 ${cx - 46} ${218 - 10 * s} Z`
                    .replace(/(\d+) (\d+)/g, '$1 $2'), WHITE, o.ink, 8),
                taper(cx - 52, 218 - 13 * s, cx, 216, cx + 52, 218 + 13 * s, 16, .35, o.ink),
                F(ell(cx + o.look[0] * 18, 232 + o.look[1] * 6, 9, 9), o.ink)];
      })),
      ...mirrorTaper(134, 150, 182, 156, 230, 176, 17, .3, o.ink),
      ...(o.talk > .04 ? [] : [taper(240, 368, 256, 366, 274, 369, 8, .3, o.ink)])] },

    // garçon cheveux noirs, grands yeux, bouche de travers (perplexe)
    perplexe: { talk: 'round', draw: o => [
      ...blinkOr(o, [[188, 208, 54], [324, 208, 54]], () => [...eye(188, 208, 54, 46, o, { pupil: 9, py: -.1, lid: 18 }), ...eye(324, 208, 54, 46, o, { pupil: 9, py: -.1, lid: 18 })]),
      ...(o.talk > .04 ? [] : [taper(236, 372, 258, 366, 282, 360, 9, .3, o.ink), taper(280, 360, 284, 364, 288, 371, 6, .3, o.ink)])] },

    // Miko : paupières mi-closes et sourire en coin (narquois)
    narquois: { talk: 'smile', draw: o => [
      ...blinkOr(o, [[188, 214, 46], [324, 214, 46]], () => [188, 324].flatMap(cx => {
        const s = cx < 256 ? 1 : -1;
        return [F(`M${cx - 44} 212 L${cx + 44} 212 A44 26 0 0 1 ${cx - 44} 212 Z`, WHITE, o.ink, 7),
                F(ell(cx + 16 + o.look[0] * 10, 222, 9, 8), o.ink),
                taper(cx - 52 * s, 220, cx, 206, cx + 50 * s, 208, 18, .35, o.ink)];
      })),
      ...(o.talk > .04 ? [] : [taper(214, 366, 258, 384, 302, 352, 11, .25, o.ink), taper(296, 346, 302, 354, 310, 364, 7, .3, o.ink)])] },

    // garçon dans la rue, regard en l'air, blasé
    blase: { talk: 'round', draw: o => [
      ...blinkOr(o, [[190, 214, 46], [322, 214, 46]], () => [190, 322].flatMap(cx => [
        F(ell(cx, 216, 46, 34), WHITE, o.ink, 8),
        F(ell(cx + o.look[0] * 16, 196 + o.look[1] * 6, 10, 10), o.ink),
        taper(cx - 52, 192, cx, 178, cx + 52, 192, 18, .4, o.ink)])),
      ...(o.talk > .04 ? [] : [taper(238, 366, 256, 367, 276, 366, 8, .3, o.ink)])] },

    // garçon cheveux gris, petits yeux ronds écarquillés, bouche en point
    etonne: { talk: 'round', draw: o => [
      ...blinkOr(o, [[204, 212, 36], [310, 212, 36]], () => [...eye(204, 212, 36, 40, o, { pupil: 7, lid: 12 }), ...eye(310, 212, 36, 40, o, { pupil: 7, lid: 12 })]),
      ...(o.talk > .04 ? [] : [F(ell(256, 370, 7, 8), o.ink)])] },

    // homme en costume : yeux tombants, rides au-dessus, cernes (inquiet)
    inquiet: { talk: 'round', draw: o => [
      ...blinkOr(o, [[184, 218, 56], [328, 218, 56]], () => [184, 328].flatMap(cx => [
        ...eye(cx, 218, 56, 34, o, { pupil: 9, lid: 14, outline: 7 }),
        taper(cx - 50, 190, cx, 146, cx + 50, 186, 8, .2, o.ink),
        taper(cx - 34, 262, cx, 274, cx + 34, 262, 5, .2, o.ink)])),
      ...mirrorTaper(138, 148, 182, 128, 228, 118, 12, .3, o.ink),
      ...(o.talk > .04 ? [] : [taper(232, 374, 256, 362, 282, 374, 8, .3, o.ink)])] },

    // femme rousse : un sourcil froncé, plis entre les sourcils (agacée)
    agacee: { talk: 'angry', draw: o => [
      ...blinkOr(o, [[186, 220, 48], [326, 214, 52]], () => [...eye(186, 220, 48, 38, o, { pupil: 10, lid: 18 }), ...eye(326, 214, 52, 46, o, { pupil: 10, lid: 15 })]),
      taper(132, 152, 182, 160, 232, 180, 16, .3, o.ink), taper(280, 150, 330, 136, 384, 146, 13, .3, o.ink),
      taper(242, 146, 244, 160, 246, 178, 5, .3, o.ink), taper(262, 144, 260, 158, 258, 174, 5, .3, o.ink),
      taper(160, 266, 186, 272, 212, 266, 5, .2, o.ink),
      ...(o.talk > .04 ? [] : [taper(236, 370, 256, 364, 278, 372, 8, .3, o.ink)])] },

    // garçon touché : éclairs turquoise sur les yeux, grimace (douleur / rage)
    rage: { talk: 'angry', draw: o => [
      ...burst(188, 212, 62, .2), ...burst(324, 212, 62, .5),
      ...mirrorTaper(130, 140, 180, 146, 228, 166, 16, .3, o.ink),
      ...(o.talk > .04 ? [] : [F('M208 362 Q230 344 256 358 Q282 344 304 362 Q282 388 256 378 Q230 388 208 362 Z', WHITE, o.ink, 7),
        S('M214 364 Q256 362 298 364', 3), S('M236 354 L236 380 M256 358 L256 378 M276 354 L276 380', 3)])] },

    // homme cheveux bruns : yeux en amande, regard de côté, grand sourire blanc
    grand_sourire: { talk: 'smile', draw: o => [
      ...blinkOr(o, [[178, 212, 62], [334, 212, 62]], () => [...eye(178, 212, 62, 34, o, { pupil: 12, px: -.6, lid: 16 }), ...eye(334, 212, 62, 34, o, { pupil: 12, px: -.6, lid: 16 })]),
      ...(o.talk > .04 ? TALK.smile(Math.max(.5, o.talk), o) : [F('M150 330 Q256 346 362 330 Q352 422 256 424 Q160 422 150 330 Z', WHITE, o.ink, 12),
        taper(178, 386, 256, 408, 334, 386, 7, .2, o.ink)])] },

    // femme au parfum : sourcils en boucle, yeux fermés, grand sourire en crochet
    fiere: { talk: 'smile', draw: o => [
      ...[1, -1].flatMap(s => {
        const X = x => s > 0 ? x : mx(x);
        return [taper(X(140), 168, X(168), 132, X(200), 150, 10, .25, o.ink), taper(X(200), 150, X(226), 166, X(228), 140, 9, .3, o.ink),
                taper(X(228), 140, X(226), 124, X(212), 130, 7, .3, o.ink)];
      }),
      taper(150, 214, 186, 238, 222, 214, 12, .25, o.ink), taper(290, 214, 326, 238, 362, 214, 12, .25, o.ink),
      ...(o.talk > .04 ? [] : [taper(172, 350, 252, 412, 338, 348, 15, .15, o.ink), taper(326, 334, 338, 348, 352, 356, 9, .25, o.ink)])] },

    // fille aux couettes : yeux ^ ^, joues roses, sourire « :3 » (aux anges)
    aux_anges: { talk: 'smile', draw: o => [
      taper(146, 230, 186, 158, 226, 230, 18, .2, o.ink), taper(286, 230, 326, 158, 366, 230, 18, .2, o.ink),
      ...blush(),
      ...(o.talk > .04 ? [] : [taper(170, 342, 256, 358, 342, 342, 12, .3, o.ink), taper(160, 326, 164, 334, 172, 344, 8, .3, o.ink),
        taper(352, 326, 348, 334, 340, 344, 8, .3, o.ink), taper(232, 356, 256, 392, 280, 356, 11, .35, o.ink)])] },

    // garçon roux : yeux plissés de colère, marque turquoise, dents serrées
    colere: { talk: 'angry', draw: o => [
      ...blinkOr(o, [[188, 222, 46], [324, 222, 46]], () => [188, 324].flatMap(cx => {
        const s = cx < 256 ? 1 : -1;
        return [F(`M${cx - 46} ${222 - 18 * s} L${cx + 46} ${222 + 8 * s} Q${cx + 40} 260 ${cx} 260 Q${cx - 48} 260 ${cx - 46} ${222 - 18 * s} Z`, WHITE, o.ink, 8),
                F(ell(cx + o.look[0] * 14, 240, 9, 9), o.ink)];
      })),
      ...mirrorTaper(124, 150, 178, 160, 232, 190, 18, .3, o.ink),
      ...burst(392, 112, 34, .1),
      ...(o.talk > .04 ? [] : [F('M204 352 L308 352 Q316 352 316 360 L316 380 Q316 388 308 388 L204 388 Q196 388 196 380 L196 360 Q196 352 204 352 Z', WHITE, o.ink, 8),
        S('M198 370 L314 370', 4), S('M222 354 L222 386 M246 354 L246 386 M270 354 L270 386 M294 354 L294 386', 3)])] },

    // garçon sous le panneau « S » : yeux en anneaux noirs, petite bouche sombre
    choc_anneaux: { talk: 'round', draw: o => [
      ...blinkOr(o, [[198, 212, 42], [314, 212, 42]], () => [198, 314].flatMap(cx => [F(ell(cx, 212, 40, 42), WHITE), S(ell(cx, 212, 40, 42), 20, o.ink)])),
      ...(o.talk > .04 ? [] : [F(ell(256, 368, 13, 8), o.ink), F(ell(252, 366, 4, 2), '#555')])] },

    // garçon au livre : yeux fermés en trait fin, bouche minuscule (calme)
    calme: { talk: 'round', draw: o => [
      taper(140, 216, 186, 226, 232, 214, 9, .2, o.ink), taper(280, 214, 326, 226, 372, 216, 9, .2, o.ink),
      ...(o.talk > .04 ? [] : [taper(244, 370, 256, 371, 268, 370, 7, .3, o.ink)])] },

    // fille aux yeux « lunettes » qui se touchent, regard en haut (ébahie)
    ebahie: { talk: 'round', draw: o => [
      ...blinkOr(o, [[206, 206, 54], [306, 206, 54]], () => [206, 306].flatMap(cx => [F(ell(cx, 206, 54, 54), WHITE, o.ink, 12)]).concat(
        [206, 306].map(cx => F(ell(cx - 18 + o.look[0] * 20, 190 + o.look[1] * 18, 11, 11), o.ink)))),
      ...(o.talk > .04 ? [] : [F(ell(256, 372, 8, 5), o.ink)])] }
  };

  function build(name, opts) {
    const e = EXPR[name] || EXPR.neutre;
    const o = Object.assign({ look: [0, 0], blink: 0, talk: 0, ink: INK, lashes: false }, opts || {});
    const prims = e.draw(o);
    if (o.talk > .04 && name !== 'grand_sourire') prims.push(...TALK[e.talk || 'round'](cl(o.talk, 0, 1), o));
    return prims;
  }

  function svg(name, opts) {
    const body = build(name, opts).map(p =>
      `<path d="${p.d}" fill="${p.fill || 'none'}"${p.stroke ? ` stroke="${p.stroke}" stroke-width="${p.w}" stroke-linecap="round" stroke-linejoin="round"` : ''}/>`).join('');
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512"><g transform="translate(${ZX} ${ZY}) scale(${ZOOM}) translate(${-ZX} ${-ZY})">${body}</g></svg>`;
  }

  function draw(ctx, name, opts, size) {
    const k = (size || 512) / 512;
    ctx.save(); ctx.scale(k, k); ctx.translate(ZX, ZY); ctx.scale(ZOOM, ZOOM); ctx.translate(-ZX, -ZY); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (const p of build(name, opts)) {
      const path = new Path2D(p.d);
      if (p.fill && p.fill !== 'none') { ctx.fillStyle = p.fill; ctx.fill(path); }
      if (p.stroke) { ctx.strokeStyle = p.stroke; ctx.lineWidth = p.w; ctx.stroke(path); }
    }
    ctx.restore();
  }

  function texture(THREE, name, opts, size, skin) {
    size = size || 512;
    const canvas = document.createElement('canvas'); canvas.width = canvas.height = size;
    const ctx = canvas.getContext('2d');
    const tex = new THREE.CanvasTexture(canvas);
    if ('colorSpace' in tex) tex.colorSpace = THREE.SRGBColorSpace; else tex.encoding = THREE.sRGBEncoding;
    tex.anisotropy = 4;
    let last = '';
    const set = (n, o) => {
      const key = n + JSON.stringify(o || {});
      if (key === last) return; last = key;
      ctx.clearRect(0, 0, size, size);
      if (skin) { ctx.fillStyle = skin; ctx.fillRect(0, 0, size, size); }
      draw(ctx, n, o, size); tex.needsUpdate = true;
    };
    set(name || 'neutre', opts);
    return { canvas, texture: tex, set };
  }

  const api = { list: Object.keys(EXPR), svg, draw, texture };
  root.Faces = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
