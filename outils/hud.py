#!/usr/bin/env python3
"""Rendu des carrousels TikTok GTA 6 au style « HUD · Roue des récompenses » (style choisi par Romain le 26/11).

Usage : python3 outils/hud.py posts/<dossier>/spec.json
Sortie : posts/<dossier>/slide-01.jpg ... (1080x1920, JPEG), plus /tmp/<dossier>-planche.jpg

Fond : plage de Vice City au coucher du soleil, floutée (outils/assets/plage-vice-city.svg).
Couleurs chaudes : ambre #FFB13D, orange #FF5A36, magenta #E8336D. Titres Barlow Condensed italique.
Dans tous les textes, <g>mot</g> met le mot en dégradé chaud.

Types de slides (champ "type") :
- "hook"  : accroche. Champs : label, sub (petit texte en haut à gauche), hud {plus, amount, stars} (facultatif, en haut à droite),
            chip, title, title_size, puis UN visuel au choix : wheel {left:{icon,l1,l2}, right:{icon,l1,l2}, center:[l1,l2], hint}
            | bignum {num, text} | image "img/x.jpg" (+ image_top, image_height, image_fit "cover" ou "contain",
            badge = pastille bien visible sur la miniature, ex. « Partie 2 » ; sans image, elle se met à côté du chip) | icon "nom"
            | memo {points [texte, 3 à 5], warn {title, text}} (fiche mémo : les étapes numérotées lisibles
            sur la miniature, placées juste sous le titre ; titre court conseillé, title_size 120 à 150).
            Puis pill (pastille en bas, ex. « L'ASTUCE EN 3 ÉTAPES → »).
- "look_photo" / "look_pieces" / "look_fin" : style éditorial des looks (photo plein écran avec bandeau de série
            et compteur 01/03, étiquettes en papier déchiré). look_photo : image, look, price [petit, grand], tags, credit, hint.
            look_pieces : bg, title, sub, items [{img, name, store, price}], lines [[clé, texte]], total [petit, grand].
            look_fin : bg, title, comment, rdv, credit. Champ commun : serie (« Looks de Lucia · GTA 6 »).
- "tracker" : liste à cocher (8 lignes max). Champs : tag, step, title, items [texte], stamp (« RUMEUR »), save (ligne jaune),
            note (petite ligne), next, top (470), row_size (35), row_pad (13).
- "duo" : deux infos par slide, chacune avec sa capture. Champs : tag, step, title, items [{img, num, title, text, badge}],
            top (340), image_height (330), gap (180), next.
- "affiche" : couverture plein écran pour une photo en hauteur (9:16), avec étiquettes de prix posées sur la tenue.
            Champs : image, image_offset (230), badge, title_lines, title_size (100), title_top (225), credit {text, x, y},
            tags [{x, y, name, price, side "right"/"left", dist (70), hero (grande étiquette en dégradé), rot}], pill.
- "ticket" : ticket de caisse (infographie). Champs : tag, step, title, shop, heading, lines [{k, v}], total,
            stamp [petite ligne, grand texte] (tampon), size (33), top (470), next.
- "cover" : couverture photo (vraie capture du jeu bord à bord, fond = la même capture floutée). Champs : chip, badge,
            title_lines [ligne 1, ligne 2] (title_size 112), image (recadrée au format 1080 x image_height, 700 par défaut),
            image_top (520), photo_tag (étiquette en haut à gauche de la capture), ring {x, y, r, label} (cercle sur l'objet,
            en px dans la capture affichée), rewards [« + GARAGE GRATUIT », ...] (gains façon jeu), pill.
- "steps" : étape. Champs : tag (ex. MISSION), step (ex. ÉTAPE 1/3), title, image (facultatif, capture au-dessus des points,
            image_height 380 par défaut : alors 2 points max avec un warn), points [{icon, text}] (3 max conseillé,
            le dernier est mis en avant), warn {title, text} (facultatif), next (pastille du bas, facultatif).
- "photo" : photo du jeu. Champs : tag, title, image, caption (facultatif), next (facultatif).
- "versus": deux photos. Champs : tag, title, photos [{src, label}, {src, label}], caption (facultatif).
- "rows"  : liste. Champs : tag, title, rows [{k, v}] (ex. code et effet), next (facultatif), row_size (38), row_pad (22), k_width (120), top (540).
- "cta"   : fin. Champs : title (question qui divise), comment, share, rdv (facultatif : le rendez-vous de la suite,
            ex. « Partie 2 demain à 18 h », affiché sous « Abonne-toi » ; c'est la raison de s'abonner).
- "meme"  : mème 100 % maison (sans capture). Champs : setup (bulle blanche en haut, ex. « POV : … »), setup_top (250 px par défaut ; 340 pour qu'elle reste dans la case du profil), variant :
            "echec" (gros MISSION ÉCHOUÉE + reason), "notifs" (notifs [{app, text}] façon téléphone),
            "stars" (étoiles de recherche : stars 1-5, label, reason), "wheel" (wheel comme dans hook),
            "objectif" (liste d'objectifs de mission : label, objectifs [texte], faits = nb cochés, note en dégradé
            dessous, ex. « Lucia va apprécier. »).
Icônes : moon, heli, fox, cash, smg, star, pin, car, key, eye, trophy, flame, lock, map, phone.
"""
import json, math, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
FONTS = (HERE / "fonts").as_uri()
BG = (HERE / "assets" / "plage-vice-city.svg").as_uri()
LOGO = (HERE.parent / "profil" / "logo-f.jpg").as_uri()  # logo du compte (charte du 1/12), sur la dernière slide
A, B, C = "#FFC15E", "#FF3D8B", "#B04DFF"
TEAL, NIGHT = "#19D3D1", "#12051F"  # charte du 1/12 : couleurs de GTA 6 (or, rose, violet) + turquoise de Vice City
GLASS, LINE, GLOW = "rgba(26,8,52,.55)", "rgba(255,170,230,.32)", "rgba(255,61,139,.6)"
SAFE_BOTTOM = 1500

CSS = f"""
@font-face{{font-family:Inter;font-weight:800;src:url({FONTS}/inter-latin-800-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:800;src:url({FONTS}/inter-latin-ext-800-normal.woff2);unicode-range:U+0100-024F}}
@font-face{{font-family:Inter;font-weight:900;src:url({FONTS}/inter-latin-900-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:900;src:url({FONTS}/inter-latin-ext-900-normal.woff2);unicode-range:U+0100-024F}}
@font-face{{font-family:Barlow;font-weight:900;font-style:italic;src:url({FONTS}/barlow-condensed-latin-900-italic.woff2)}}
@font-face{{font-family:Barlow;font-weight:900;font-style:italic;src:url({FONTS}/barlow-condensed-latin-ext-900-italic.woff2);unicode-range:U+0100-024F}}
@font-face{{font-family:Bebas;src:url({FONTS}/bebas-neue-latin-400-normal.woff2)}}
@font-face{{font-family:Anton;src:url({FONTS}/anton-latin-400-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#12051F}}
body{{position:relative;font-family:Inter;color:#fff;-webkit-font-smoothing:antialiased}}
.abs{{position:absolute}}
.bg{{position:absolute;inset:-40px;width:1160px;height:2000px;filter:blur(5px) hue-rotate(-42deg) saturate(1.45)}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(22,6,44,.6),rgba(22,6,44,.12) 42%,rgba(22,6,44,.38) 72%,rgba(22,6,44,.72))}}
.leak{{position:absolute;inset:0;background:radial-gradient(60% 40% at 100% 0%,rgba(255,193,94,.30),transparent 70%),radial-gradient(55% 35% at 0% 100%,rgba(25,211,209,.22),transparent 70%)}}
.vig{{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 45%,transparent 55%,rgba(14,4,30,.5))}}
.grad{{background:linear-gradient(100deg,#FFE9A8 0%,{A} 45%,#FF7A4D 100%);-webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:none;padding-right:.08em;filter:drop-shadow(2px 0 0 #2A0B4D) drop-shadow(-2px 0 0 #2A0B4D) drop-shadow(0 2px 0 #2A0B4D) drop-shadow(0 -2px 0 #2A0B4D) drop-shadow(4px 4px 0 {B}) drop-shadow(4px 4px 0 #2A0B4D) drop-shadow(0 0 18px rgba(255,61,139,.35))}}
.gbg{{background:linear-gradient(90deg,{A},{B} 50%,{C})}}
.glass{{background:{GLASS};border:2px solid {LINE};border-radius:30px;backdrop-filter:blur(16px)}}
.lab{{font:900 24px Inter;letter-spacing:5px;color:{A};text-transform:uppercase}}
.big{{font-family:Barlow;font-weight:900;font-style:italic;text-transform:uppercase;line-height:.9;letter-spacing:1px;text-shadow:3px 3px 0 {B},6px 6px 0 #2A0B4D,0 10px 40px rgba(14,4,30,.6)}}
.chip{{display:inline-flex;align-items:center;gap:14px;padding:12px 24px;border-radius:999px;background:rgba(255,235,250,.14);border:2px solid rgba(255,220,240,.35);font:900 26px Inter;letter-spacing:4px;text-transform:uppercase}}
.dot{{width:16px;height:16px;border-radius:50%;background:{B};box-shadow:0 0 12px {B}}}
b,.hl{{color:{A};font-weight:900}}
.content{{position:absolute;left:70px;right:70px}}
.bub{{display:inline;background:#fff;color:#111;font:800 52px/1.34 Inter;padding:6px 18px;border-radius:18px;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
"""

# ------------------------------------------------------------------ icônes (blanches, viewBox 0 0 64 64)
W = "#FFF6EC"
ICONS = {
    "moon": f'<defs><mask id="mm"><rect width="64" height="64" fill="#fff"/><circle cx="44" cy="20" r="20" fill="#000"/></mask></defs><circle cx="30" cy="34" r="24" fill="{W}" mask="url(#mm)"/>',
    "heli": f'<g fill="{W}"><ellipse cx="26" cy="34" rx="18" ry="11"/><rect x="36" y="30" width="26" height="6"/><rect x="2" y="14" width="50" height="5" rx="2"/><rect x="24" y="17" width="5" height="8"/><rect x="12" y="48" width="28" height="4"/></g>',
    "fox": f'<polygon points="10,26 16,6 27,18" fill="{W}"/><polygon points="54,26 48,6 37,18" fill="{W}"/><path d="M8 24 Q 32 10 56 24 Q 50 52 32 58 Q 14 52 8 24 Z" fill="{W}"/><circle cx="23" cy="34" r="4" fill="#C2185B"/><circle cx="41" cy="34" r="4" fill="#C2185B"/>',
    "cash": f'<rect x="4" y="16" width="56" height="32" rx="6" fill="{W}"/><circle cx="32" cy="32" r="9" fill="#C2185B"/><text x="32" y="37" text-anchor="middle" font-family="Anton" font-size="15" fill="{W}">$</text>',
    "smg": f'<path d="M3 24 L 42 24 L 42 20 L 56 20 L 56 25 L 62 25 L 62 29 L 42 29 L 42 32 L 34 32 L 31 48 L 24 48 L 27 32 L 19 32 L 17 36 L 9 36 L 8 32 L 3 32 Z" fill="{W}"/><path d="M35 32 L 40 32 L 43 46 L 38 46 Z" fill="{W}"/>',
    "star": f'<polygon points="32,4 40,24 61,24 44,37 50,58 32,45 14,58 20,37 3,24 24,24" fill="{W}"/>',
    "pin": f'<path d="M32 4 C 18 4 10 14 10 26 C 10 42 32 60 32 60 C 32 60 54 42 54 26 C 54 14 46 4 32 4 Z" fill="{W}"/><circle cx="32" cy="26" r="9" fill="#C2185B"/>',
    "car": f'<path d="M6 40 L 10 26 Q 12 20 20 20 L 44 20 Q 52 20 54 26 L 58 40 L 58 48 L 6 48 Z" fill="{W}"/><circle cx="18" cy="48" r="7" fill="#C2185B" stroke="{W}" stroke-width="4"/><circle cx="46" cy="48" r="7" fill="#C2185B" stroke="{W}" stroke-width="4"/>',
    "key": f'<circle cx="20" cy="32" r="13" fill="none" stroke="{W}" stroke-width="7"/><rect x="31" y="29" width="28" height="7" fill="{W}"/><rect x="48" y="35" width="6" height="10" fill="{W}"/>',
    "eye": f'<path d="M4 32 Q 32 6 60 32 Q 32 58 4 32 Z" fill="{W}"/><circle cx="32" cy="32" r="10" fill="#C2185B"/>',
    "trophy": f'<path d="M18 8 L 46 8 L 46 24 Q 46 40 32 40 Q 18 40 18 24 Z" fill="{W}"/><rect x="28" y="40" width="8" height="10" fill="{W}"/><rect x="18" y="50" width="28" height="7" rx="3" fill="{W}"/><path d="M18 14 L 8 14 Q 8 28 20 30" stroke="{W}" stroke-width="5" fill="none"/><path d="M46 14 L 56 14 Q 56 28 44 30" stroke="{W}" stroke-width="5" fill="none"/>',
    "flame": f'<path d="M32 4 C 36 18 50 24 50 40 C 50 52 42 60 32 60 C 22 60 14 52 14 40 C 14 30 22 24 24 14 C 28 22 30 26 32 28 C 34 20 34 12 32 4 Z" fill="{W}"/>',
    "lock": f'<rect x="12" y="28" width="40" height="30" rx="6" fill="{W}"/><path d="M20 28 L 20 20 Q 20 8 32 8 Q 44 8 44 20 L 44 28" stroke="{W}" stroke-width="7" fill="none"/>',
    "map": f'<polygon points="4,12 22,6 42,12 60,6 60,52 42,58 22,52 4,58" fill="{W}"/><path d="M22 6 L 22 52 M 42 12 L 42 58" stroke="#C2185B" stroke-width="3"/>',
    "phone": f'<rect x="16" y="4" width="32" height="56" rx="7" fill="{W}"/><rect x="21" y="11" width="22" height="38" rx="2" fill="#C2185B"/>',
}


def icon(name, size=56):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 64 64">{ICONS.get(name, ICONS["star"])}</svg>'


def esc_g(t):
    return t or ""


def star_points(cx, cy, n, r1, r2, rot=-90):
    return " ".join(f"{cx + (r1 if i % 2 == 0 else r2) * math.cos(math.radians(rot + i * 180 / n)):.1f},"
                    f"{cy + (r1 if i % 2 == 0 else r2) * math.sin(math.radians(rot + i * 180 / n)):.1f}" for i in range(n * 2))


def hud_top(s):
    out = ""
    if s.get("label") or s.get("sub"):
        out += (f'<div class="abs" style="top:86px;left:70px;max-width:560px"><div class="lab">{s.get("label", "")}</div>'
                f'<div style="font:800 40px Inter;margin-top:8px;text-shadow:0 2px 10px rgba(0,0,0,.5)">{s.get("sub", "")}</div></div>')
    h = s.get("hud")
    if h:
        stars = ""
        for i in range(5):
            on = i < h.get("stars", 0)
            stars += (f'<svg width="46" height="46" viewBox="0 0 100 100" style="opacity:{1 if on else .55}"><polygon points="{star_points(50, 54, 5, 48, 20)}" '
                      f'fill="{"#FFF0F8" if on else "none"}" stroke="#FFF0F8" stroke-width="7" stroke-linejoin="round"/></svg>')
        out += (f'<div class="abs" style="top:78px;right:70px;text-align:right">'
                + (f'<div style="font:900 34px Inter;color:{A};text-shadow:0 0 16px {GLOW}">{h["plus"]}</div>' if h.get("plus") else "")
                + (f'<div style="font:900 80px/1 Barlow;font-style:italic;color:{A};-webkit-text-stroke:4px #2A0B4D;paint-order:stroke fill">{h["amount"]}</div>' if h.get("amount") else "")
                + (f'<div style="display:flex;gap:8px;justify-content:flex-end;margin-top:6px">{stars}</div>' if "stars" in h else "") + "</div>")
    return out


def sector(cx, cy, r1, r2, a0, a1):
    a0, a1 = math.radians(a0), math.radians(a1)
    p = lambda r, a: f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}"
    return f"M{p(r1, a0)} L{p(r2, a0)} A{r2},{r2} 0 0 1 {p(r2, a1)} L{p(r1, a1)} A{r1},{r1} 0 0 0 {p(r1, a0)} Z"


def wheel(w):
    cx = cy = 380
    r1, r2 = 150, 340
    o = ['<svg width="760" height="760" viewBox="0 0 760 760" style="overflow:visible"><defs>'
         f'<linearGradient id="wg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{A}"/><stop offset=".5" stop-color="{B}"/><stop offset="1" stop-color="{C}"/></linearGradient>'
         '<filter id="gl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
         f'<circle cx="{cx}" cy="{cy}" r="{r2 + 22}" fill="none" stroke="rgba(255,230,200,.18)" stroke-width="3"/>']
    for i in range(6):
        c = i * 60
        d = sector(cx, cy, r1, r2, c - 28, c + 28)
        if i in (0, 3):
            o.append(f'<path d="{d}" fill="url(#wg)" stroke="#FFE8C8" stroke-width="4" filter="url(#gl)"/>'
                     f'<path d="{sector(cx, cy, r2 + 12, r2 + 26, c - 26, c + 26)}" fill="#FFE8C8"/>')
        else:
            mx, my = cx + 245 * math.cos(math.radians(c)), cy + 245 * math.sin(math.radians(c))
            o.append(f'<path d="{d}" fill="{GLASS}" stroke="{LINE}" stroke-width="3"/><circle cx="{mx:.0f}" cy="{my:.0f}" r="9" fill="rgba(255,240,225,.35)"/>')
    for side, sx in (("left", -245), ("right", 245)):
        it = w.get(side, {})
        o.append(f'<g transform="translate({cx + sx - 40},{cy - 88}) scale(1.25)">{ICONS.get(it.get("icon", "star"), ICONS["star"])}</g>')
        o.append(f'<text x="{cx + sx}" y="{cy + 34}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="30" fill="#fff">{it.get("l1", "")}</text>')
        o.append(f'<text x="{cx + sx}" y="{cy + 68}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="26" fill="#fff" opacity=".9">{it.get("l2", "")}</text>')
    l1, l2 = (w.get("center") or ["", ""])[:2]
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r1 - 14}" fill="rgba(34,6,10,.82)" stroke="url(#wg)" stroke-width="10"/>'
             f'<text x="{cx}" y="{cy - 22}" text-anchor="middle" font-family="Barlow" font-style="italic" font-weight="900" font-size="64" fill="#fff">{l1}</text>'
             f'<text x="{cx}" y="{cy + 40}" text-anchor="middle" font-family="Barlow" font-style="italic" font-weight="900" font-size="64" fill="url(#wg)">{l2}</text>')
    if w.get("hint"):
        o.append(f'<circle cx="{cx - 70}" cy="{cy + 84}" r="18" fill="#FFF8F0"/><text x="{cx - 70}" y="{cy + 92}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="22" fill="#1C9B3A">A</text>'
                 f'<text x="{cx - 44}" y="{cy + 91}" font-family="Inter" font-weight="800" font-size="20" fill="#FFF0F8" opacity=".85">{w["hint"]}</text>')
    return "".join(o) + "</svg>"


def img_uri(base, src):
    return (base / src).resolve().as_uri()


def pill(text, top):
    return f'<div class="abs" style="top:{top}px;left:0;right:0;text-align:center"><span class="chip" style="font-size:28px;letter-spacing:3px">{text}</span></div>' if text else ""


def head(s, top=86, size=176):
    tag = s.get("tag", "")
    step = s.get("step", "")
    out = f'<div class="content fitbox" style="top:{top}px">'
    if tag or step:
        out += ('<div style="display:flex;align-items:center;gap:18px">'
                + (f'<span class="gbg" style="color:#fff;font:900 26px Inter;letter-spacing:4px;padding:10px 18px;border-radius:10px;text-transform:uppercase">{tag}</span>' if tag else "")
                + (f'<span class="lab" style="color:#FFF0F8;opacity:.85">{step}</span>' if step else "") + "</div>")
    out += f'<div class="big fit" style="font-size:{s.get("title_size", size)}px;margin-top:22px">{s.get("title", "")}</div>'
    if step:
        out += '<div style="display:flex;gap:12px;margin-top:26px"><div class="gbg" style="width:160px;height:12px;border-radius:6px"></div><div style="width:160px;height:12px;border-radius:6px;background:rgba(255,240,225,.25)"></div></div>'
    return out + "</div>"


def warn_box(w):
    if not w:
        return ""
    return ('<div style="position:relative;margin-top:34px;border-radius:28px;overflow:hidden;background:linear-gradient(100deg,#FF3D8B,#8E3DFF);box-shadow:0 0 50px rgba(255,61,139,.45)">'
            '<div style="position:absolute;inset:0;background:repeating-linear-gradient(-45deg,rgba(255,255,255,.08) 0 18px,transparent 18px 36px)"></div>'
            '<div style="position:relative;display:flex;gap:26px;align-items:center;padding:26px 32px">'
            '<svg width="84" height="76" viewBox="0 0 92 84" style="flex:0 0 84px"><path d="M46 6 L 88 78 L 4 78 Z" fill="#FFF0F8" stroke="#FFF0F8" stroke-width="6" stroke-linejoin="round"/>'
            '<rect x="42" y="30" width="8" height="26" rx="4" fill="#C2185B"/><circle cx="46" cy="66" r="5" fill="#C2185B"/></svg>'
            f'<div><div class="big" style="font-size:56px;text-shadow:none">{w.get("title", "Attention")}</div>'
            f'<div style="font:800 34px/1.3 Inter;margin-top:8px">{w.get("text", "")}</div></div></div></div>')


def photo_box(base, src, h, label=None, first=True, fit="cover"):
    lab = ""
    if label:
        bgc = "linear-gradient(90deg,#FFC15E,#FF3D8B)" if first else "rgba(26,8,52,.85)"
        lab = f'<div style="position:absolute;left:22px;top:22px;background:{bgc};color:#fff;font:900 28px Inter;letter-spacing:3px;padding:10px 18px;border-radius:12px;text-transform:uppercase">{label}</div>'
    return (f'<div style="position:relative;height:{h}px;border-radius:30px;overflow:hidden;border:3px solid rgba(255,220,240,.55);box-shadow:0 0 50px rgba(255,61,139,.35)">'
            f'<img src="{img_uri(base, src)}" style="width:100%;height:100%;object-fit:{fit};display:block;background:rgba(20,4,8,.6)">{lab}</div>')


# --- Style « éditorial » des looks (3/12, inspiré du carrousel « Tenues de Lucia » que Romain a montré) ---
TORN = ("polygon(0 8%,3% 0,9% 5%,16% 1%,26% 6%,37% 0,49% 5%,61% 1%,72% 6%,84% 0,93% 4%,100% 1%,99% 52%,100% 97%,"
        "91% 100%,80% 95%,68% 100%,55% 96%,42% 100%,30% 95%,18% 100%,7% 96%,0 100%,1% 50%)")


def tape(inner, bg="#F5EFE4", color="#1B1636", rot=-3, strip=True, pad="20px 30px 14px"):
    """Étiquette en papier déchiré, avec un bout de scotch jaune."""
    out = (f'<span style="position:relative;display:inline-block;transform:rotate({rot}deg);filter:drop-shadow(0 9px 0 rgba(20,8,40,.9))">'
           f'<span style="display:inline-block;background:{bg};color:{color};padding:{pad};clip-path:{TORN}">{inner}</span>')
    if strip:
        out += '<span style="position:absolute;left:26%;top:-16px;width:44%;height:34px;background:rgba(255,224,120,.85);transform:rotate(-2deg)"></span>'
    return out + "</span>"


def look_header(s, n, total):
    return (f'<div class="abs" style="top:206px;left:64px;right:70px;display:flex;justify-content:space-between;align-items:center;'
            f'font:900 30px Inter;letter-spacing:6px;text-transform:uppercase;color:#FFF0F8;text-shadow:0 2px 12px rgba(0,0,0,.75)">'
            f'<span><span style="display:inline-block;width:38px;height:6px;border-radius:3px;background:{B};vertical-align:middle;margin-right:18px"></span>'
            f'{s.get("serie", "Looks de Lucia · GTA 6")}</span><span style="opacity:.75">{n:02d}/{total:02d}</span></div>')


def blur_bg(base, src):
    return (f'<img src="{img_uri(base, src)}" style="position:absolute;left:-80px;top:-80px;width:1240px;height:2080px;object-fit:cover;filter:blur(34px) brightness(.42) saturate(1.2)">'
            '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(12,6,20,.6),rgba(12,6,20,.25) 45%,rgba(12,6,20,.8))"></div>')


def body(s, base, n, total):
    t = s.get("type", "steps")
    out = (f'<img class="bg" src="{BG}"><div class="shade"></div><div class="leak"></div><div class="vig"></div>'
           '<div style="position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.07) 2px,transparent 2.6px);background-size:16px 16px"></div>')
    if t == "look_photo":
        # Photo plein écran du look : bandeau de série + compteur, étiquette « Look N », prix en étiquette rose, étiquettes de prix, crédit.
        out = (f'<img src="{img_uri(base, s["image"])}" style="position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover;'
               f'object-position:{s.get("pos", "50% 50%")};filter:brightness(1.04) contrast(1.05) saturate(1.1)">'
               '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(12,6,20,.92) 0,rgba(12,6,20,.5) 300px,rgba(12,6,20,0) 560px,'
               'rgba(12,6,20,0) 1240px,rgba(12,6,20,.6) 1480px,rgba(12,6,20,.95) 1700px)"></div>')
        out += look_header(s, n, total)
        out += f'<div class="abs" style="top:292px;left:62px">{tape(f"<span style=\'font:400 66px/1 Anton;text-transform:uppercase\'>{s.get("look", "Look 1")}</span>")}</div>'
        if s.get("price"):
            k, v = s["price"]
            out += (f'<div class="abs" style="top:{s.get("price_top", 420)}px;left:58px">'
                    + tape(f'<span style="display:block;font:900 24px Inter;letter-spacing:4px;text-transform:uppercase">{k}</span>'
                           f'<span style="display:block;font:400 104px/1.05 Anton">{v}</span>', bg=B, color="#fff", rot=2, strip=False, pad="18px 30px 16px")
                    + "</div>")
        if s.get("note"):
            # petite étiquette crème sous le prix (ex. « dont 1 720 $ de bottes »)
            out += (f'<div class="abs" style="top:{s.get("note_top", 610)}px;left:70px">'
                    + tape(f'<span style="font:400 46px/1 Anton;text-transform:uppercase">{s["note"]}</span>', rot=-2, strip=False, pad="12px 22px 10px") + "</div>")
        for tg in s.get("tags", []):
            x, y, d = tg["x"], tg["y"], tg.get("dist", 70)
            right = tg.get("side", "right") == "right"
            out += (f'<div style="position:absolute;left:{x if right else x - d}px;top:{y - 2}px;width:{d}px;height:5px;background:#FFF0F8;box-shadow:0 0 10px rgba(0,0,0,.7)"></div>'
                    f'<div style="position:absolute;left:{x - 15}px;top:{y - 15}px;width:30px;height:30px;border-radius:50%;background:#FFF0F8;border:7px solid {B};box-sizing:border-box;box-shadow:0 0 18px {B}"></div>')
            pos = f"left:{x + d}px" if right else f"right:{1080 - (x - d)}px"
            out += (f'<div class="abs" style="{pos};top:{y}px;transform:translateY(-50%)">'
                    + tape(f'<span style="display:block;font:900 22px Inter;letter-spacing:3px;text-transform:uppercase;opacity:.75">{tg["name"]}</span>'
                           f'<span style="display:block;font:400 60px/1.05 Anton">{tg["price"]}</span>', rot=tg.get("rot", -2), strip=False, pad="12px 22px 10px")
                    + "</div>")
        if s.get("credit"):
            out += (f'<div class="abs" style="top:{s.get("credit_top", 1440)}px;left:66px;font:800 34px Inter;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.9)">'
                    f'<span style="opacity:.8">Look :</span> <b style="font-weight:900">{s["credit"]}</b></div>')
        if s.get("hint"):
            out += (f'<div class="abs" style="top:{s.get("hint_top", 1376)}px;left:66px;font:900 28px Inter;letter-spacing:3px;text-transform:uppercase;color:{A};'
                    f'text-shadow:0 2px 12px rgba(0,0,0,.9)">{s["hint"]}</div>')
    elif t == "look_pieces":
        # Les pièces du look : vignette + nom + magasin (jaune) + prix, lignes en plus (coiffure, bijoux), total en étiquette.
        out = blur_bg(base, s["bg"]) + look_header(s, n, total)
        out += (f'<div class="content" style="top:262px"><div style="font:400 {s.get("title_size", 96)}px/1 Anton;text-transform:uppercase;color:#fff;'
                f'text-shadow:0 7px 0 rgba(42,11,77,.95)">{s.get("title", "")}</div>'
                f'<div style="font:800 30px Inter;color:rgba(255,240,248,.78);margin-top:16px">{s.get("sub", "")}</div></div>')
        out += f'<div class="content fitbox" style="top:{s.get("top", 440)}px">'
        for it in s.get("items", []):
            out += ('<div style="display:flex;align-items:center;gap:26px;margin-bottom:16px">'
                    f'<div style="flex:0 0 138px;height:138px;border-radius:20px;overflow:hidden;background:#1B1D27;border:2px solid rgba(255,240,248,.16)">'
                    f'<img src="{img_uri(base, it["img"])}" style="width:100%;height:100%;object-fit:cover"></div>'
                    f'<div style="flex:1;min-width:0"><div style="font:800 37px/1.15 Inter;color:#fff">{it["name"]}</div>'
                    f'<div style="font:800 30px/1.3 Inter;color:#FFC93C;margin-top:4px">{it["store"]}</div></div>'
                    f'<div style="font:400 54px/1 Anton;color:#fff;white-space:nowrap">{it["price"]}</div></div>')
        for k, v in s.get("lines", []):
            out += f'<div style="font:800 31px/1.35 Inter;color:#fff;margin-top:10px"><span style="opacity:.65">{k} :</span> {v}</div>'
        out += "</div>"
        if s.get("total"):
            k, v = s["total"]
            out += (f'<div class="abs" style="top:{s.get("total_top", 1350)}px;right:70px">'
                    + tape(f'<span style="font:900 26px Inter;letter-spacing:4px;text-transform:uppercase;vertical-align:middle">{k}</span>'
                           f'<span style="font:400 80px/1 Anton;vertical-align:middle;margin-left:18px">{v}</span>', bg=B, color="#fff", rot=-2, strip=True, pad="16px 30px 12px")
                    + "</div>")
    elif t == "look_fin":
        out = blur_bg(base, s["bg"]) + look_header(s, n, total)
        out += (f'<div class="content" style="top:330px;text-align:center">{tape("<span style=\'font:400 54px/1 Anton;text-transform:uppercase\'>Ton avis</span>")}'
                f'<div style="font:400 132px/1.02 Anton;text-transform:uppercase;color:#fff;margin-top:46px;text-shadow:0 8px 0 rgba(42,11,77,.95)">{s.get("title", "")}</div>')
        chips = "".join(f'<div style="flex:1;height:86px;border-radius:16px;display:flex;align-items:center;justify-content:center;font:400 46px Anton;'
                        f'{"background:" + B + ";color:#fff;box-shadow:0 0 26px " + GLOW if i >= 8 else "background:rgba(255,240,248,.12);color:#FFF0F8;border:2px solid rgba(255,240,248,.22)"}">{i + 1}</div>'
                        for i in range(10))
        out += (f'<div style="display:flex;gap:10px;margin-top:50px">{chips}</div>'
                f'<div style="font:800 40px/1.3 Inter;color:#fff;margin-top:34px">{s.get("comment", "")}</div>'
                '<div style="display:flex;gap:22px;margin-top:50px">'
                f'<div style="flex:1;padding:26px;border-radius:22px;background:rgba(255,240,248,.12);border:2px solid rgba(255,240,248,.25);font:900 36px Inter;color:#fff">Enregistre</div>'
                f'<div style="flex:1;padding:26px;border-radius:22px;background:{B};font:900 36px Inter;color:#fff;box-shadow:0 0 30px {GLOW}">Abonne-toi</div></div>'
                f'<div style="font:900 32px Inter;letter-spacing:2px;color:{A};margin-top:34px">{s.get("rdv", "")}</div>'
                f'<div style="font:800 28px Inter;color:rgba(255,240,248,.7);margin-top:26px">{s.get("credit", "")}</div></div>')
    elif t == "tracker":
        # Liste à cocher (le format qui se fait enregistrer) : cases + numéros + texte, tampon, lignes d'info dessous.
        out += head(s, size=s.get("title_size", 130))
        rows = ""
        for k, it in enumerate(s.get("items", [])):
            sep = "border-top:2px solid rgba(255,220,240,.14);" if k else ""
            rows += (f'<div style="display:flex;align-items:center;gap:22px;padding:{s.get("row_pad", 13)}px 0;{sep}">'
                     f'<div style="flex:0 0 52px;height:52px;border-radius:12px;border:4px solid {A};box-shadow:0 0 14px rgba(255,193,94,.35)"></div>'
                     f'<div style="flex:0 0 40px;font:900 italic 52px/1 Barlow;color:{A}">{k + 1}</div>'
                     f'<div style="font:800 {s.get("row_size", 35)}px/1.2 Inter">{it}</div></div>')
        out += (f'<div class="content fitbox" style="top:{s.get("top", 470)}px"><div style="position:relative">'
                f'<div class="glass" style="padding:8px 34px">{rows}</div>')
        if s.get("stamp"):
            out += (f'<div style="position:absolute;right:-18px;top:-96px;transform:rotate(8deg);border:6px solid {B};border-radius:16px;color:{B};'
                    f'background:rgba(18,5,31,.85);padding:6px 20px 2px;font:900 italic 60px/1 Barlow;box-shadow:0 0 24px {GLOW}">{s["stamp"]}</div>')
        out += "</div>"
        if s.get("save"):
            out += f'<div style="font:900 34px/1.3 Inter;color:{A};margin-top:24px">{s["save"]}</div>'
        if s.get("note"):
            out += f'<div style="font:800 26px/1.35 Inter;color:rgba(255,240,248,.75);margin-top:10px">{s["note"]}</div>'
        out += "</div>" + pill(s.get("next"), 1430)
    elif t == "duo":
        # Deux infos par slide, chacune avec sa capture (numéro en contour + étiquette RUMEUR), titre et texte.
        out += head(s, size=s.get("title_size", 120))
        y = s.get("top", 340)
        hh = s.get("image_height", 330)
        for it in s.get("items", [])[:2]:
            vis = f'<img src="{img_uri(base, it["img"])}" style="width:100%;height:100%;object-fit:cover;display:block;filter:brightness(1.04) saturate(1.1)">'
            out += (f'<div class="abs" style="top:{y}px;left:70px;right:70px">'
                    f'<div style="position:relative;height:{hh}px;border-radius:26px;overflow:hidden;border:3px solid rgba(255,240,248,.25);box-shadow:0 14px 40px rgba(20,4,30,.55)">{vis}'
                    '<div style="position:absolute;inset:0;background:linear-gradient(160deg,rgba(18,5,31,.7) 0,rgba(18,5,31,0) 42%)"></div>'
                    '<div style="position:absolute;left:22px;top:14px;display:flex;gap:14px;align-items:center">'
                    f'<span style="font:900 italic 78px/1 Barlow;color:transparent;-webkit-text-stroke:3px {A}">{it["num"]}</span>'
                    f'<span class="gbg" style="font:900 22px Inter;letter-spacing:3px;padding:7px 12px;border-radius:8px;color:#fff">{it.get("badge", "RUMEUR")}</span></div></div>'
                    f'<div style="font:900 40px/1.15 Inter;margin-top:18px">{it["title"]}</div>'
                    f'<div style="font:800 31px/1.3 Inter;color:rgba(255,240,248,.86);margin-top:8px">{it["text"]}</div></div>')
            y += hh + s.get("gap", 180)
        out += pill(s.get("next"), 1430)
    elif t == "affiche":
        # Affiche plein écran (photo en hauteur) avec étiquettes de prix posées sur la tenue, façon « shop the look ».
        img = img_uri(base, s["image"])
        off = s.get("image_offset", 230)
        ih = round(1080 * s.get("image_ratio", 2048 / 1152))
        out = (f'<img src="{img}" style="position:absolute;left:-80px;top:-80px;width:1240px;height:2080px;object-fit:cover;filter:blur(30px) brightness(.45) saturate(1.3)">'
               f'<img src="{img}" style="position:absolute;left:0;top:{off}px;width:1080px;height:{ih}px;object-fit:cover;filter:brightness(1.05) contrast(1.05) saturate(1.12)">'
               f'<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(18,5,31,.97) 0px,rgba(18,5,31,.9) {off - 20}px,rgba(18,5,31,0) {off + 230}px,'
               f'rgba(18,5,31,0) 1250px,rgba(18,5,31,.7) 1480px,rgba(18,5,31,.96) 1640px)"></div>')
        if s.get("badge"):
            out += (f'<div class="abs" style="top:{s.get("badge_top", 130)}px;left:0;right:0;text-align:center"><span style="display:inline-block;transform:rotate(-4deg);background:#FFF0F8;color:#2A0608;'
                    f'font:900 italic 58px/1 Barlow;text-transform:uppercase;padding:10px 24px 6px;border-radius:16px;box-shadow:0 7px 0 #2A0B4D,0 0 34px {GLOW}">{s["badge"]}</span></div>')
        out += (f'<div class="content fitbox" style="top:{s.get("title_top", 225)}px;text-align:center">'
                + "".join(f'<div class="big fit" style="font-size:{s.get("title_size", 100)}px;white-space:nowrap;margin-top:{4 if k else 0}px">{line}</div>'
                          for k, line in enumerate(s.get("title_lines", []))) + "</div>")
        if s.get("credit"):
            c = s["credit"]
            out += (f'<div class="abs" style="left:{c.get("x", 40)}px;top:{c.get("y", 470)}px;background:rgba(18,5,31,.8);border:2px solid {LINE};color:#FFF0F8;'
                    f'font:900 24px Inter;letter-spacing:3px;padding:9px 16px;border-radius:12px;text-transform:uppercase">{c["text"]}</div>')
        for tg in s.get("tags", []):
            x, y, d = tg["x"], tg["y"], tg.get("dist", 70)
            right = tg.get("side", "right") == "right"
            hero = tg.get("hero")
            out += (f'<div style="position:absolute;left:{x if right else x - d}px;top:{y - 2}px;width:{d}px;height:5px;background:#FFF0F8;box-shadow:0 0 10px rgba(0,0,0,.7)"></div>'
                    f'<div style="position:absolute;left:{x - 15}px;top:{y - 15}px;width:30px;height:30px;border-radius:50%;background:#FFF0F8;border:7px solid {B};box-sizing:border-box;box-shadow:0 0 18px {B}"></div>')
            pos = f"left:{x + d}px" if right else f"right:{1080 - (x - d)}px"
            if hero:
                box = (f'background:linear-gradient(100deg,{A},{B});color:#fff;border-radius:20px;padding:12px 24px 8px;box-shadow:0 8px 0 #2A0B4D,0 0 40px {GLOW}">'
                       f'<div style="font:900 26px Inter;letter-spacing:3px;text-transform:uppercase">{tg["name"]}</div>'
                       f'<div style="font:900 italic 84px/1 Barlow;text-shadow:3px 3px 0 #2A0B4D">{tg["price"]}</div>')
            else:
                box = (f'background:rgba(18,5,31,.86);border:3px solid {A};color:#FFF0F8;border-radius:16px;padding:8px 18px 4px;box-shadow:0 0 24px rgba(255,193,94,.35)">'
                       f'<div style="font:900 22px Inter;letter-spacing:3px;text-transform:uppercase">{tg["name"]}</div>'
                       f'<div style="font:900 italic 54px/1 Barlow;color:{A};text-shadow:2px 2px 0 #2A0B4D">{tg["price"]}</div>')
            out += (f'<div class="abs" style="{pos};top:{y}px;transform:translateY(-50%) rotate({tg.get("rot", -2)}deg);white-space:nowrap;{box}</div>')
        out += pill(s.get("pill"), 1430)
    elif t == "ticket":
        # Ticket de caisse (infographie) : lignes article / prix, total, tampon.
        out += head(s, size=s.get("title_size", 150))
        PAPER, INK = "#FFF8EE", "#1C0A22"
        zig_top = f'<div style="height:20px;background:conic-gradient(from 135deg at top,{PAPER} 90deg,transparent 0) 50% / 40px 100%"></div>'
        zig_bot = f'<div style="height:20px;background:conic-gradient(from -45deg at bottom,{PAPER} 90deg,transparent 0) 50% / 40px 100%"></div>'
        rows = "".join(f'<div style="display:flex;justify-content:space-between;gap:20px;padding:6px 0"><span>{r["k"]}</span><span style="white-space:nowrap">{r["v"]}</span></div>'
                       for r in s.get("lines", []))
        out += (f'<div class="abs" style="left:110px;right:110px;top:{s.get("top", 470)}px;transform:rotate(-1.5deg);filter:drop-shadow(0 30px 50px rgba(0,0,0,.55))">'
                f'{zig_top}<div style="background:{PAPER};color:{INK};padding:18px 44px 30px;font:bold {s.get("size", 33)}px/1.35 \'DejaVu Sans Mono\',monospace">'
                f'<div style="text-align:center;font-size:.8em;letter-spacing:4px;opacity:.7">{s.get("shop", "")}</div>'
                f'<div style="text-align:center;font:900 italic 64px/1.1 Barlow;text-transform:uppercase;margin:6px 0 10px">{s.get("heading", "")}</div>'
                f'<div style="border-top:4px dashed {INK};opacity:.5;margin:8px 0 10px"></div>{rows}'
                f'<div style="border-top:4px dashed {INK};opacity:.5;margin:14px 0 12px"></div>'
                f'<div style="display:flex;justify-content:space-between;align-items:baseline;font:900 italic 76px/1 Barlow;text-transform:uppercase">'
                f'<span>Total</span><span style="color:{B}">{s.get("total", "")}</span></div>'
                f'<div style="height:64px;margin-top:22px;background:repeating-linear-gradient(90deg,{INK} 0 4px,transparent 4px 7px,{INK} 7px 9px,transparent 9px 15px,{INK} 15px 21px,transparent 21px 24px);opacity:.85"></div>'
                f'</div>{zig_bot}')
        if s.get("stamp"):
            out += (f'<div style="position:absolute;right:-30px;bottom:150px;transform:rotate(-12deg);border:7px solid {B};border-radius:18px;color:{B};'
                    f'padding:8px 22px 4px;text-align:center;background:rgba(255,248,238,.88);box-shadow:0 0 0 4px rgba(255,61,139,.25)">'
                    f'<div style="font:900 24px Inter;letter-spacing:3px;text-transform:uppercase">{s["stamp"][0]}</div>'
                    f'<div style="font:900 italic 66px/1 Barlow">{s["stamp"][1]}</div></div>')
        out += "</div>" + pill(s.get("next"), 1430)
    elif t == "cover":
        # Couverture photo (3/12) : la recette des posts qui ont le plus de vues (une vraie capture du jeu en grand,
        # lisible en une demi-seconde) + ce qui fait s'abonner (série « Partie N », gains bien visibles, suite en slide 2).
        img = img_uri(base, s["image"])
        top, h = s.get("image_top", 520), s.get("image_height", 700)
        out = (f'<img src="{img}" style="position:absolute;left:-80px;top:-80px;width:1240px;height:2080px;object-fit:cover;filter:blur(30px) brightness(.55) saturate(1.35)">'
               '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(26,8,52,.92) 0%,rgba(26,8,52,.55) 26%,rgba(26,8,52,.35) 55%,rgba(26,8,52,.88) 78%,rgba(18,5,31,.96))"></div>'
               '<div style="position:absolute;inset:0;background:radial-gradient(60% 30% at 100% 0%,rgba(255,193,94,.25),transparent 70%),radial-gradient(55% 30% at 0% 100%,rgba(25,211,209,.18),transparent 70%)"></div>'
               '<div style="position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.06) 2px,transparent 2.6px);background-size:16px 16px"></div>')
        # série + badge
        out += ('<div class="abs" style="top:170px;left:0;right:0;text-align:center">'
                + (f'<div class="chip" style="vertical-align:middle"><span class="dot"></span>{s["chip"]}</div>' if s.get("chip") else "")
                + (f'<span style="display:inline-block;margin-left:22px;vertical-align:middle;transform:rotate(-4deg);background:#FFF0F8;color:#2A0608;'
                   f'font:900 italic 64px/1 Barlow;text-transform:uppercase;padding:12px 26px 8px;border-radius:18px;'
                   f'box-shadow:0 8px 0 #2A0B4D,0 0 36px {GLOW}">{s["badge"]}</span>' if s.get("badge") else "") + "</div>")
        out += (f'<div class="content fitbox" style="top:{s.get("title_top", 290)}px;text-align:center">'
                + "".join(f'<div class="big fit" style="font-size:{s.get("title_size", 112)}px;white-space:nowrap;margin-top:{6 if k else 0}px">{line}</div>'
                          for k, line in enumerate(s.get("title_lines", [])))
                + "</div>")
        # la capture, bord à bord, avec un cercle sur l'objet à repérer
        ring = ""
        if s.get("ring"):
            r = s["ring"]
            ring = (f'<div style="position:absolute;left:{r["x"] - r["r"]}px;top:{r["y"] - r["r"]}px;width:{2 * r["r"]}px;height:{2 * r["r"]}px;border-radius:50%;'
                    f'border:9px solid {B};box-shadow:0 0 26px {B},inset 0 0 22px rgba(255,61,139,.55)"></div>')
            if r.get("label"):
                ring += (f'<div style="position:absolute;left:{r["x"] + r["r"] - 60}px;top:{r["y"] - r["r"] - 8}px;transform:rotate(-3deg);'
                         f'background:linear-gradient(90deg,{A},{B});color:#fff;font:900 40px Inter;letter-spacing:1px;padding:12px 22px;border-radius:16px;'
                         f'white-space:nowrap;box-shadow:0 6px 0 #2A0B4D,0 0 30px {GLOW};text-transform:uppercase">{r["label"]}</div>')
        tag = (f'<div style="position:absolute;left:24px;top:22px;background:rgba(18,5,31,.82);border:2px solid {LINE};color:#FFF0F8;'
               f'font:900 28px Inter;letter-spacing:3px;padding:10px 18px;border-radius:12px;text-transform:uppercase">{s["photo_tag"]}</div>' if s.get("photo_tag") else "")
        out += (f'<div class="abs" style="top:{top}px;left:0;width:1080px;height:{h}px;overflow:visible">'
                f'<div style="position:absolute;inset:0;overflow:hidden;border-top:6px solid {A};border-bottom:6px solid {B};box-shadow:0 0 60px rgba(255,61,139,.45)">'
                f'<img src="{img}" style="width:100%;height:100%;object-fit:cover;display:block;filter:{s.get("image_filter", "brightness(1.1) contrast(1.06) saturate(1.25)")}">{tag}</div>{ring}</div>')
        # les gains, façon récompenses du jeu
        if s.get("rewards"):
            rtop = top + h - 104 if s.get("rewards_inside") else top + h + 34  # rewards_inside : posées en bas de la photo (photos en hauteur)
            out += (f'<div class="abs" style="top:{rtop}px;left:70px;right:70px;display:flex;gap:18px;justify-content:center">'
                    + "".join(f'<div style="background:rgba(18,5,31,.78);border:3px solid {A};border-radius:18px;padding:10px 22px 6px;'
                              f'font:900 italic {s.get("reward_size", 54)}px/1 Barlow;color:{A};text-transform:uppercase;white-space:nowrap;'
                              f'text-shadow:3px 3px 0 #2A0B4D;box-shadow:0 0 28px rgba(255,193,94,.35)">{rw}</div>' for rw in s["rewards"])
                    + "</div>")
        out += pill(s.get("pill"), 1420)
    elif t == "hook":
        out += hud_top(s)
        memo_html = ""
        if s.get("memo"):
            # Fiche mémo : toutes les infos utiles sur la miniature (étapes numérotées + alerte), sous le titre
            m = s["memo"]
            memo_html = '<div class="glass" style="margin-top:44px;padding:10px 34px 14px;text-align:left">'
            for k, p in enumerate(m.get("points", [])[:5]):
                sep = "border-top:2px solid rgba(255,220,240,.14);" if k else ""
                memo_html += (f'<div style="display:flex;gap:24px;align-items:center;padding:18px 0;{sep}">'
                              f'<div class="gbg" style="flex:0 0 60px;height:60px;border-radius:50%;display:flex;align-items:center;justify-content:center;'
                              f'font:900 34px Inter;color:#fff;box-shadow:0 0 24px {GLOW}">{k + 1}</div>'
                              f'<div style="font:800 40px/1.25 Inter">{p}</div></div>')
            memo_html += "</div>" + warn_box(m.get("warn"))
        out += (f'<div class="content fitbox" style="top:{s.get("title_top", 300 if memo_html else 330)}px;text-align:center">'
                + (f'<div class="chip"><span class="dot"></span>{s["chip"]}</div>' if s.get("chip") else "")
                + (f'<span style="display:inline-block;margin-left:22px;vertical-align:middle;transform:rotate(-4deg);background:#FFF0F8;color:#2A0608;'
                   f'font:900 italic 64px/1 Barlow;text-transform:uppercase;padding:12px 26px 8px;border-radius:18px;'
                   f'box-shadow:0 8px 0 #2A0B4D,0 0 36px {GLOW}">{s["badge"]}</span>' if s.get("badge") and not s.get("image") else "")
                + f'<div class="big fit" style="font-size:{s.get("title_size", 168)}px;margin-top:30px">{s.get("title", "")}</div>'
                + memo_html + "</div>")
        if s.get("wheel"):
            out += f'<div class="abs" style="top:690px;left:160px">{wheel(s["wheel"])}</div>' + pill(s.get("pill"), 1430)
        elif s.get("image"):
            top, h = s.get("image_top", 740), s.get("image_height", 620)
            out += f'<div class="content" style="top:{top}px">{photo_box(base, s["image"], h, fit=s.get("image_fit", "cover"))}</div>'
            if s.get("badge"):
                # Pastille bien visible sur la miniature (ex. « Partie 2 » d'une série)
                out += (f'<div class="abs" style="top:{top - 46}px;right:84px;transform:rotate(-4deg);background:#FFF0F8;color:#2A0608;'
                        f'font:900 italic 74px/1 Barlow;text-transform:uppercase;padding:14px 30px 10px;border-radius:20px;'
                        f'box-shadow:0 10px 0 #2A0B4D,0 0 40px {GLOW}">{s["badge"]}</div>')
            out += pill(s.get("pill"), 1410) if top + h <= 1390 else ""
        elif s.get("memo"):
            out += pill(s.get("pill"), 1420)  # pastille sous la fiche mémo (ex. « LA CARTE EN SLIDE 2 → »)
        elif s.get("bignum"):
            bn = s["bignum"]
            out += (f'<div class="content" style="top:800px;display:flex;align-items:center;justify-content:center;gap:34px">'
                    f'<div class="big" style="font-size:400px;line-height:.8"><span class="grad">{bn["num"]}</span></div>'
                    f'<div class="big" style="font-size:96px;text-align:left">{bn.get("text", "")}</div></div>' + pill(s.get("pill"), 1330))
        else:
            out += (f'<div class="abs" style="top:820px;left:390px;width:300px;height:300px;border-radius:50%;background:linear-gradient(135deg,{A},{B} 55%,{C});'
                    f'display:flex;align-items:center;justify-content:center;box-shadow:0 0 80px {GLOW};border:6px solid #FFF0F8">{icon(s.get("icon", "star"), 170)}</div>'
                    + pill(s.get("pill"), 1250))
    elif t == "steps":
        out += head(s)
        pts = s.get("points", [])
        top = 620
        if s.get("image"):
            # Capture du jeu au-dessus des points (image_height px, 380 par défaut)
            h = s.get("image_height", 380)
            out += f'<div class="content" style="top:500px">{photo_box(base, s["image"], h)}</div>'
            top = 500 + h + 36
        out += f'<div class="content fitbox" style="top:{top}px"><div style="position:relative">'
        if len(pts) > 1:
            out += '<div class="abs" style="left:44px;top:60px;bottom:60px;width:8px;background:repeating-linear-gradient(180deg,#FFF0F8 0 22px,transparent 22px 40px);opacity:.75"></div>'
        for k, p in enumerate(pts):
            last = k == len(pts) - 1 and len(pts) > 1
            border = f"border-color:{A};box-shadow:0 0 34px {GLOW}" if last else ""
            out += (f'<div style="display:flex;gap:30px;align-items:center;margin-bottom:26px">'
                    f'<div style="flex:0 0 96px;height:96px;border-radius:50%;background:linear-gradient(135deg,{A},{B} 55%,{C});border:5px solid #FFF0F8;display:flex;align-items:center;justify-content:center;box-shadow:0 0 30px {GLOW};position:relative;z-index:2">{icon(p.get("icon", "pin"), 54)}</div>'
                    f'<div class="glass" style="flex:1;padding:24px 30px;font:800 40px/1.25 Inter;{border}">{p.get("text", "")}</div></div>')
        out += "</div>" + warn_box(s.get("warn")) + "</div>"
        out += pill(s.get("next"), 1430)
    elif t == "photo":
        out += head(s, size=150)
        out += f'<div class="content" style="top:520px">{photo_box(base, s["image"], 760)}'
        if s.get("caption"):
            out += f'<div class="glass" style="margin-top:26px;padding:24px 30px;font:800 38px/1.3 Inter">{s["caption"]}</div>'
        out += "</div>" + pill(s.get("next"), 1430)
    elif t == "versus":
        out += head(s, size=150)
        ph = s.get("photos", [])[:2]
        h = s.get("photo_height", 400)
        out += '<div class="content" style="top:500px">'
        for k, p in enumerate(ph):
            out += f'<div style="margin-top:{0 if k == 0 else 24}px">{photo_box(base, p["src"], h, p.get("label"), k == 0)}</div>'
        if s.get("caption"):
            out += f'<div class="glass" style="margin-top:24px;padding:22px 30px;font:800 36px/1.3 Inter">{s["caption"]}</div>'
        out += "</div>"
    elif t == "rows":
        out += head(s, size=150)
        out += f'<div class="content glass fitbox" style="top:{s.get("top", 540)}px;padding:16px 36px">'
        for k, r in enumerate(s.get("rows", [])):
            sep = "border-top:2px solid rgba(255,220,240,.14);" if k else ""
            out += (f'<div style="display:flex;gap:24px;align-items:center;padding:{s.get("row_pad", 22)}px 0;{sep}">'
                    f'<div class="gbg" style="flex:0 0 auto;min-width:{s.get("k_width", 120)}px;text-align:center;font:900 {s.get("row_size", 38) - 4}px Inter;padding:12px 18px;border-radius:14px;white-space:nowrap">{r.get("k", "")}</div>'
                    f'<div style="font:800 {s.get("row_size", 38)}px/1.25 Inter">{r.get("v", "")}</div></div>')
        out += "</div>" + pill(s.get("next"), 1430)
    elif t == "cta":
        out += (f'<div class="content" style="top:300px;text-align:center"><div class="chip"><span class="dot"></span>À GARDER</div>'
                f'<div class="big fit" style="font-size:{s.get("title_size", 150)}px;margin-top:34px">{s.get("title", "")}</div>'
                '<div style="margin-top:60px;text-align:left">'
                f'<div class="glass" style="display:flex;gap:24px;align-items:center;padding:30px 34px">{icon("phone", 64)}<div style="font:800 40px/1.3 Inter">{s.get("comment", "Dis-moi en commentaire ce que tu en penses.")}</div></div>'
                f'<div class="gbg" style="display:flex;gap:24px;align-items:center;padding:30px 34px;border-radius:30px;margin-top:26px;box-shadow:0 0 50px {GLOW}">'
                '<svg width="60" height="60" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2 11 13"/><path d="M22 2 15 22 11 13 2 9z"/></svg>'
                f'<div style="font:900 42px/1.25 Inter">{s.get("share", "Envoie-le à ton pote qui joue à GTA 6")}</div></div>'
                '<div style="display:flex;gap:24px;margin-top:26px"><div class="glass" style="flex:1;text-align:center;padding:26px;font:900 38px Inter">Enregistre</div>'
                f'<div class="glass" style="flex:1;display:flex;align-items:center;justify-content:center;gap:16px;padding:16px;font:900 38px Inter;border-color:{TEAL};box-shadow:0 0 30px rgba(25,211,209,.35)">'
                f'<img src="{LOGO}" style="width:66px;height:66px;border-radius:50%;border:3px solid #fff">Abonne-toi</div></div>')
        if s.get("rdv"):
            # Rendez-vous de la suite : donne une raison précise de s'abonner (« Partie 2 demain à 18 h »)
            out += (f'<div class="glass" style="display:flex;gap:22px;align-items:center;justify-content:center;margin-top:26px;padding:24px 30px;border-color:{A}">'
                    f'{icon("pin", 52)}<div style="font:900 38px/1.25 Inter;color:{A}">{s["rdv"]}</div></div>')
        out += '</div></div>'
    elif t == "meme":
        out += f'<div class="content fitbox" style="top:{s.get("setup_top", 250)}px;text-align:center"><span class="bub">{s.get("setup", "")}</span></div>'
        v = s.get("variant", "echec")
        if v == "echec":
            out += ('<div class="content" style="top:820px;text-align:center">'
                    '<div style="height:10px;background:linear-gradient(90deg,transparent,#FF5A36,transparent)"></div>'
                    '<div class="big fit" style="font-size:150px;margin:40px 0 30px;color:#FF3D8B;-webkit-text-stroke:5px #2A0B4D;paint-order:stroke fill">Mission échouée</div>'
                    f'<div style="font:800 52px/1.3 Inter;text-shadow:0 3px 14px rgba(0,0,0,.6)">{s.get("reason", "")}</div>'
                    '<div style="height:10px;margin-top:40px;background:linear-gradient(90deg,transparent,#FF5A36,transparent)"></div></div>')
        elif v == "notifs":
            out += '<div class="content" style="top:720px">'
            for k, nt in enumerate(s.get("notifs", [])[:4]):
                out += ('<div style="display:flex;gap:22px;align-items:center;padding:24px 26px;border-radius:30px;background:rgba(255,246,238,.92);color:#2A0E08;margin-bottom:22px;box-shadow:0 14px 40px rgba(40,6,0,.35)">'
                        f'<div class="gbg" style="flex:0 0 76px;height:76px;border-radius:20px;display:flex;align-items:center;justify-content:center">{icon(nt.get("icon", "phone"), 46)}</div>'
                        f'<div style="flex:1"><div style="display:flex;justify-content:space-between;font:900 22px Inter;letter-spacing:2px;opacity:.6;text-transform:uppercase"><span>{nt.get("app", "")}</span><span>maintenant</span></div>'
                        f'<div style="font:800 36px/1.25 Inter;margin-top:6px">{nt.get("text", "")}</div></div></div>')
            out += "</div>"
        elif v == "stars":
            n = s.get("stars", 5)
            st = "".join(f'<svg width="150" height="150" viewBox="0 0 100 100" style="{"filter:drop-shadow(0 0 22px rgba(255,220,170,.9))" if i < n else "opacity:.4"}"><polygon points="{star_points(50, 54, 5, 48, 20)}" fill="{"#FFF0F8" if i < n else "none"}" stroke="#FFF0F8" stroke-width="6" stroke-linejoin="round"/></svg>' for i in range(5))
            out += (f'<div class="content" style="top:820px;text-align:center"><div class="lab" style="font-size:34px">{s.get("label", "Niveau de recherche")}</div>'
                    f'<div style="display:flex;justify-content:center;gap:16px;margin-top:30px">{st}</div>'
                    f'<div style="font:800 50px/1.3 Inter;margin-top:44px;text-shadow:0 3px 14px rgba(0,0,0,.6)">{s.get("reason", "")}</div></div>')
        elif v == "wheel" and s.get("wheel"):
            out += f'<div class="abs" style="top:700px;left:160px">{wheel(s["wheel"])}</div>'
        elif v == "objectif":
            # Écran d'objectifs de mission (format « Lucia va apprécier »)
            out += ('<div class="content" style="top:640px"><div class="chip"><span class="dot"></span>'
                    f'{s.get("label", "Nouvel objectif")}</div><div class="glass" style="margin-top:28px;padding:16px 38px 30px">')
            for k, o in enumerate(s.get("objectifs", [])[:4]):
                done = k < s.get("faits", 0)
                box = ('<div class="gbg" style="flex:0 0 54px;height:54px;border-radius:12px;display:flex;align-items:center;justify-content:center">'
                       '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12l5 5L20 6"/></svg></div>'
                       if done else '<div style="flex:0 0 54px;height:54px;border-radius:12px;border:4px solid rgba(255,240,225,.75)"></div>')
                sep = "border-top:2px solid rgba(255,220,240,.14);" if k else ""
                deco = "text-decoration:line-through;text-decoration-thickness:4px;opacity:.85;" if done else ""
                out += (f'<div style="display:flex;gap:26px;align-items:center;padding:24px 0;{sep}">{box}'
                        f'<div style="font:800 42px/1.25 Inter;{deco}">{o}</div></div>')
            out += "</div>"
            if s.get("note"):
                out += (f'<div class="big fit" style="font-size:{s.get("note_size", 96)}px;margin-top:40px;text-align:center">'
                        f'<span class="gbg" style="display:inline-block;padding:8px 40px 14px;border-radius:28px;color:#fff;box-shadow:0 0 50px {GLOW}">{s["note"]}</span></div>')
            out += "</div>"
    # points de progression (pas pour le style éditorial des looks, qui a son compteur 01/03)
    if t.startswith("look_"):
        return out
    dots = "".join(f'<div style="flex:1;height:8px;border-radius:4px;{"background:linear-gradient(90deg,#FFC15E,#FF3D8B)" if i < n else "background:rgba(255,240,225,.25)"}"></div>' for i in range(total))
    out += f'<div class="abs" style="top:1520px;left:70px;right:70px;display:flex;gap:10px">{dots}</div>'
    return out


FIT_JS = """() => {
  let shrunk = 0;
  document.querySelectorAll('.fit').forEach(el => {
    let fs = parseFloat(getComputedStyle(el).fontSize);
    const max = el.parentElement.clientWidth;
    while ((el.scrollWidth > max + 2) && fs > 60) { fs -= 4; el.style.fontSize = fs + 'px'; shrunk++; }
  });
  let bottom = 0, right = 0;
  document.querySelectorAll('.content, .abs').forEach(el => {
    if (el.classList.contains('bg') || el.classList.contains('shade') || el.classList.contains('leak') || el.classList.contains('vig')) return;
    const r = el.getBoundingClientRect();
    if (r.top < 1500 && r.bottom > bottom && r.height < 1500) bottom = r.bottom;
    if (r.right > right && r.width < 1080) right = r.right;
  });
  return {bottom: Math.round(bottom), right: Math.round(right), shrunk, limit: %d};
}""" % SAFE_BOTTOM


def nbsp(t):
    """Typographie française : pas de retour à la ligne dans « 205 000 $ », « 18 h », « 5 min » ni avant « ? ! : $ % »."""
    t = re.sub(r"(\d) (?=\d{3}\b)", "\\1&nbsp;", t)
    t = re.sub(r"(\d) (?=(?:h|min|s)\b)", "\\1&nbsp;", t)
    t = re.sub(r" (?=[?!:;$%€»])", "&nbsp;", t)
    return re.sub(r"(«) ", "\\1&nbsp;", t)


def grad_tags(v):
    if isinstance(v, str):
        return nbsp(v).replace("<g>", '<span class="grad">').replace("</g>", "</span>")
    if isinstance(v, list):
        return [grad_tags(x) for x in v]
    if isinstance(v, dict):
        return {k: grad_tags(x) for k, x in v.items()}
    return v


def page(s, n, total, base):
    html = body(grad_tags(s), base, n, total)
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{html}</body></html>'


def render(spec_path):
    spec_path = pathlib.Path(spec_path).resolve()
    base = spec_path.parent
    slides = json.loads(spec_path.read_text())["slides"]
    total = len(slides)
    from playwright.sync_api import sync_playwright
    from PIL import Image
    tmp = pathlib.Path("/tmp") / f"hud-{base.name}"
    tmp.mkdir(parents=True, exist_ok=True)
    for old in base.glob("slide-*.jpg"):
        old.unlink()
    problems = []
    with sync_playwright() as p:
        kw = {"args": ["--allow-file-access-from-files"]}
        if pathlib.Path("/usr/bin/google-chrome").exists():
            kw["executable_path"] = "/usr/bin/google-chrome"
        br = p.chromium.launch(**kw)
        pg = br.new_page(viewport={"width": 1080, "height": 1920})
        for i, s in enumerate(slides, 1):
            f = tmp / f"s{i}.html"
            f.write_text(page(s, i, total, base))
            pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
            r = pg.evaluate(FIT_JS); pg.wait_for_timeout(100)
            if r["bottom"] > r["limit"] or r["right"] > 1012:
                problems.append((i, r))
            png = tmp / f"s{i}.png"
            pg.screenshot(path=str(png))
            Image.open(png).convert("RGB").save(base / f"slide-{i:02d}.jpg", quality=92)
            print(f"slide {i:02d}: bas={r['bottom']}px droite={r['right']}px réduit={r['shrunk']}")
        br.close()
    from PIL import Image
    ims = [Image.open(base / f"slide-{i:02d}.jpg").resize((360, 640)) for i in range(1, total + 1)]
    cols = min(total, 4)
    rows = (total + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 370 + 10, rows * 650 + 10), "#160806")
    for k, im in enumerate(ims):
        sheet.paste(im, (10 + (k % cols) * 370, 10 + (k // cols) * 650))
    sheet_path = pathlib.Path("/tmp") / f"{base.name}-planche.jpg"
    sheet.save(sheet_path, quality=88)
    print("planche :", sheet_path)
    for i, r in problems:
        print(f"ATTENTION slide {i:02d} : contenu trop bas ou trop à droite ({r}) - raccourcis le texte")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(render(sys.argv[1]))
