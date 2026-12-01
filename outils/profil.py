#!/usr/bin/env python3
"""Logo (photo de profil) et bannière du profil TikTok, dans le style HUD des carrousels.

Usage : python3 outils/profil.py [a] [b] [c]   (versions a, b, c ; toutes par défaut)
Sorties :
  profil/logo.jpg      1080x1080, photo de profil (TikTok l'affiche dans un rond : tout reste au centre)
  profil/banniere.jpg  1200x600, image d'en-tête du profil
  /tmp/profil-apercu.jpg  aperçu : le logo en rond à 3 tailles et la bannière sous l'interface du profil

La bannière est un décor sans texte lisible : TikTok pose par-dessus ses boutons (en haut), le nom du compte
(à gauche) et la photo de profil (à droite), donc un texte serait caché. Le message va dans la bio.
"""
import pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hud  # noqa: E402

OUT = HERE.parent / "profil"

# Couleurs de GTA 6 : rose vif et orange corail (promo de GTA VI), violet nuit et turquoise de Vice City
PINK, CORAL, GOLD, PURPLE, NIGHT, TEAL = "#FF3D8B", "#FF7A4D", "#FFC15E", "#8E3DFF", "#1A0730", "#19D3D1"

LOGO_A = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{hud.CSS}
html,body{{width:1080px;height:1080px;background:{NIGHT}}}
.night{{position:absolute;inset:0;background:radial-gradient(70% 60% at 50% 30%,#3B0E5E 0%,#22093C 55%,{NIGHT} 100%)}}
.sun{{position:absolute;left:50%;top:500px;width:820px;height:820px;margin-left:-410px;border-radius:50%;
  background:linear-gradient(180deg,{GOLD} 0%,{CORAL} 38%,{PINK} 70%,{PURPLE} 100%);
  -webkit-mask:repeating-linear-gradient(180deg,#000 0 46px,transparent 46px 62px);mask:repeating-linear-gradient(180deg,#000 0 46px,transparent 46px 62px);
  filter:drop-shadow(0 0 50px rgba(255,61,139,.6))}}
.glowsea{{position:absolute;left:0;right:0;top:860px;height:220px;background:linear-gradient(180deg,rgba(25,211,209,.0),rgba(25,211,209,.35))}}
.ring{{position:absolute;inset:22px;border-radius:50%;padding:18px;
  background:conic-gradient(from 210deg,{PINK},{CORAL},{GOLD},{TEAL},{PURPLE},{PINK});
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}}
.gta{{font-family:Barlow;font-weight:900;font-style:italic;font-size:230px;line-height:.8;color:#fff;letter-spacing:8px;
  text-shadow:7px 7px 0 {TEAL},14px 14px 0 {PINK},0 0 40px rgba(255,61,139,.7)}}
.six{{font-family:Barlow;font-weight:900;font-style:italic;font-size:620px;line-height:.78;margin-top:4px;color:#fff;padding-right:.08em;
  text-shadow:12px 12px 0 {TEAL},24px 24px 0 {PINK},0 0 60px rgba(255,61,139,.8)}}
.pill{{padding:12px 44px;border-radius:999px;font:900 64px Inter;letter-spacing:6px;color:#fff;
  background:linear-gradient(90deg,{PINK},{PURPLE});border:5px solid #fff;box-shadow:0 0 40px rgba(255,61,139,.7)}}
</style></head><body>
<div style="position:absolute;inset:0;border-radius:50%;overflow:hidden;clip-path:circle(498px at 540px 540px)"><div class="night"></div><div class="sun"></div><div class="glowsea"></div></div><div class="ring"></div>
<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:60px">
  <div class="gta">GTA</div>
  <div class="six">6</div>
</div>
<div style="position:absolute;left:0;right:0;bottom:120px;display:flex;justify-content:center"><div class="pill">ASTUCES FR</div></div>
</body></html>"""

BANNER_A = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{hud.CSS}
html,body{{width:1200px;height:600px}}
.bgi{{position:absolute;left:-60px;top:-760px;width:1320px;height:2350px;object-fit:cover;filter:hue-rotate(-42deg) saturate(1.45) brightness(1.02)}}
.sh{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(40,8,70,.75),rgba(60,14,94,.25) 40%,rgba(0,0,0,0) 60%)}}
.teal{{position:absolute;left:0;right:0;bottom:0;height:150px;background:linear-gradient(180deg,rgba(25,211,209,0),rgba(25,211,209,.28))}}
.ghost{{position:absolute;left:0;right:0;top:150px;text-align:center;font-family:Barlow;font-weight:900;font-style:italic;font-size:300px;
  line-height:1;letter-spacing:10px;color:transparent;-webkit-text-stroke:3px rgba(25,211,209,.55);filter:drop-shadow(0 0 12px rgba(25,211,209,.5))}}
</style></head><body>
<img class="bgi" src="{hud.BG}"><div class="sh"></div><div class="teal"></div><div class="ghost">VICE CITY</div>
</body></html>"""


def shot(html, w, h, png):
    from playwright.sync_api import sync_playwright
    f = pathlib.Path(str(png) + ".html")
    f.write_text(html)
    with sync_playwright() as p:
        kw = {"args": ["--allow-file-access-from-files"]}
        if pathlib.Path("/usr/bin/google-chrome").exists():
            kw["executable_path"] = "/usr/bin/google-chrome"
        br = p.chromium.launch(**kw)
        pg = br.new_page(viewport={"width": w, "height": h})
        pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(700)
        pg.screenshot(path=str(png))
        br.close()



# ------------------------------------------------------------------ dessins communs (SVG)
import math, random


def palm(x, base, h, lean, s, fill=None, neon=None):
    """Palmier en SVG : tronc courbé + 7 palmes. fill = silhouette pleine, neon = couleur du tube néon."""
    cx, cy = x + lean, base - h
    trunk = f"M{x},{base} Q{x + lean * 0.15},{base - h * 0.55} {cx},{cy}"
    leaves = []
    for a in (-178, -150, -122, -95, -62, -32, -4):
        r = math.radians(a)
        L = (150 if a in (-95,) else 190) * s
        dx, dy = math.cos(r), math.sin(r)
        ex, ey = cx + dx * L, cy + dy * L + L * 0.62
        mx, my = cx + dx * L * 0.55, cy + dy * L * 0.55 - L * 0.05
        px, py = -dy, dx
        w = 26 * s
        leaves.append(f"M{cx:.1f},{cy:.1f} Q{mx + px * w:.1f},{my + py * w:.1f} {ex:.1f},{ey:.1f} Q{mx - px * w * 0.35:.1f},{my - py * w * 0.35:.1f} {cx:.1f},{cy:.1f} Z")
    d = " ".join(leaves)
    if neon:
        return (f'<g filter="url(#glow)"><path d="{trunk}" stroke="{neon}" stroke-width="{16 * s}" fill="none" stroke-linecap="round"/>'
                f'<path d="{d}" stroke="{neon}" stroke-width="{9 * s}" fill="none" stroke-linejoin="round"/></g>'
                f'<path d="{trunk}" stroke="#E9FFFF" stroke-width="{5 * s}" fill="none" stroke-linecap="round"/>'
                f'<path d="{d}" stroke="#E9FFFF" stroke-width="{3 * s}" fill="none" stroke-linejoin="round"/>')
    return (f'<path d="{trunk}" stroke="{fill}" stroke-width="{20 * s}" fill="none" stroke-linecap="round"/>'
            f'<path d="{d}" fill="{fill}"/>')


GLOW = '<defs><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'


def grid(w, top, bottom, color, cx=None):
    """Sol en grille rétro (synthwave) entre top (horizon) et bottom."""
    cx = w / 2 if cx is None else cx
    out = []
    for i in range(-16, 17):
        out.append(f'<line x1="{cx + i * 14:.0f}" y1="{top}" x2="{cx + i * 150:.0f}" y2="{bottom + 200}" stroke="{color}" stroke-width="3"/>')
    k = 1
    while True:
        y = top + 5 * k * k
        if y > bottom:
            break
        out.append(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="{color}" stroke-width="{2 + k * 0.35:.1f}"/>')
        k += 1
    return "".join(out)


def skyline(w, horizon, seed=6):
    """Immeubles de nuit avec fenêtres allumées (rose, turquoise, or)."""
    rnd = random.Random(seed)
    out, x = [], 0
    while x < w:
        bw, bh = rnd.randint(34, 90), rnd.randint(50, 190)
        if rnd.random() < 0.12:
            bh += rnd.randint(60, 110)
        out.append(f'<rect x="{x}" y="{horizon - bh}" width="{bw}" height="{bh}" fill="#170A30"/>')
        out.append(f'<rect x="{x}" y="{horizon - bh}" width="{bw}" height="3" fill="{PINK}" opacity=".55"/>')
        for wy in range(horizon - bh + 12, horizon - 8, 14):
            for wx in range(x + 7, x + bw - 7, 11):
                if rnd.random() < 0.22:
                    c = rnd.choice([GOLD, PINK, TEAL, GOLD])
                    out.append(f'<rect x="{wx}" y="{wy}" width="5" height="7" fill="{c}" opacity=".85"/>')
        x += bw + rnd.randint(0, 6)
    return "".join(out)


# ------------------------------------------------------------------ version B : néon de nuit
LOGO_B = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{hud.CSS}
html,body{{width:1080px;height:1080px;background:#0B0418}}
.neon{{font-family:Barlow;font-weight:900;font-style:italic;color:#FFF4FA;line-height:.9;
  text-shadow:0 0 6px #fff,0 0 16px {PINK},0 0 34px {PINK},0 0 70px {PINK},0 0 110px {PINK}}}
.neon2{{font-family:Barlow;font-weight:900;font-style:italic;color:#E9FFFF;letter-spacing:10px;
  text-shadow:0 0 6px #fff,0 0 16px {TEAL},0 0 34px {TEAL},0 0 70px {TEAL}}}
</style></head><body>
<div style="position:absolute;inset:0;clip-path:circle(520px at 540px 540px);background:radial-gradient(70% 60% at 50% 45%,#2C0B52 0%,#14072B 60%,#0B0418 100%)">
  <div style="position:absolute;left:0;right:0;top:560px;height:200px;background:linear-gradient(180deg,rgba(255,61,139,0),rgba(255,61,139,.45))"></div>
  <svg width="1080" height="1080" style="position:absolute;inset:0">{GLOW}
    <g opacity=".9" filter="url(#glow)">{grid(1080, 760, 1080, PINK)}</g>
    <rect x="0" y="752" width="1080" height="10" fill="{GOLD}" filter="url(#glow)"/>
    {palm(105, 780, 400, 18, 1.0, neon=TEAL)}{palm(980, 780, 380, -22, .95, neon=TEAL)}
  </svg>
</div>
<svg width="1080" height="1080" style="position:absolute;inset:0">{GLOW}
  <circle cx="540" cy="540" r="508" fill="none" stroke="{PINK}" stroke-width="16" filter="url(#glow)"/>
  <circle cx="540" cy="540" r="508" fill="none" stroke="#FFE3F0" stroke-width="5"/></svg>
<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:70px">
  <div class="neon" style="font-size:330px">GTA 6</div>
  <div class="neon2" style="font-size:118px;margin-top:22px">ASTUCES FR</div>
</div>
</body></html>"""

BANNER_B = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{hud.CSS}
html,body{{width:1200px;height:600px;background:#0B0418}}
.neon{{font-family:Barlow;font-weight:900;font-style:italic;color:#FFF4FA;letter-spacing:6px;
  text-shadow:0 0 6px #fff,0 0 14px {PINK},0 0 30px {PINK},0 0 60px {PINK}}}
</style></head><body>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,#0B0418 0%,#22093F 45%,#5A1466 68%,{PINK} 100%)"></div>
<svg width="1200" height="600" style="position:absolute;inset:0">{GLOW}
  {"".join(f'<circle cx="{random.Random(i).randint(0,1200)}" cy="{random.Random(i+99).randint(0,230)}" r="{random.Random(i+7).choice([1.2,1.6,2.2])}" fill="#fff" opacity=".8"/>' for i in range(70))}
  <circle cx="600" cy="420" r="190" fill="url(#sun)" opacity=".95"/>
  <defs><linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD}"/><stop offset=".5" stop-color="{CORAL}"/><stop offset="1" stop-color="{PINK}"/></linearGradient></defs>
  {skyline(1200, 430)}
  <rect x="0" y="430" width="1200" height="170" fill="#12062A"/>
  <g opacity=".85" filter="url(#glow)">{grid(1200, 430, 600, PINK)}</g>
  {palm(70, 470, 330, 35, 1.0, fill="#0B0418")}{palm(1130, 470, 310, -40, .95, fill="#0B0418")}
</svg>
<div class="neon" style="position:absolute;left:170px;top:150px;font-size:118px">VICE CITY</div>
</body></html>"""

# ------------------------------------------------------------------ version C : autocollant soleil
LOGO_C = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{hud.CSS}
html,body{{width:1080px;height:1080px;background:#fff}}
.w{{font-family:Barlow;font-weight:900;font-style:italic;color:#fff;line-height:.8}}
</style></head><body>
<div style="position:absolute;inset:0;clip-path:circle(512px at 540px 540px);background:linear-gradient(150deg,{GOLD} 0%,{CORAL} 30%,{PINK} 62%,{PURPLE} 100%)">
  <svg width="1080" height="1080" style="position:absolute;inset:0">
    {palm(120, 1120, 640, 70, 1.5, fill="#3B0E5E")}{palm(1010, 1120, 560, -60, 1.3, fill="#3B0E5E")}
  </svg>
</div>
<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:230px">
  <div class="w" style="font-size:230px;letter-spacing:8px;text-shadow:{",".join(f"{i}px {i}px 0 #3B0E5E" for i in range(1, 15))}">GTA</div>
  <div class="w" style="font-size:500px;margin-top:6px;text-shadow:{",".join(f"{i}px {i}px 0 #3B0E5E" for i in range(1, 27))}">6</div>
</div>
<div style="position:absolute;left:-40px;right:-40px;top:800px;height:140px;transform:rotate(-6deg);background:#2A0B4D;
  display:flex;align-items:center;justify-content:center;border-top:8px solid {TEAL};border-bottom:8px solid {TEAL};clip-path:none">
  <div style="font:900 96px Inter;letter-spacing:10px;color:#fff">ASTUCES <span style="color:{TEAL}">FR</span></div>
</div>
<svg width="1080" height="1080" style="position:absolute;inset:0"><defs><mask id="out"><rect width="1080" height="1080" fill="#fff"/><circle cx="540" cy="540" r="512" fill="#000"/></mask></defs>
  <rect width="1080" height="1080" fill="#fff" mask="url(#out)"/>
  <circle cx="540" cy="540" r="512" fill="none" stroke="#fff" stroke-width="22"/>
  <circle cx="540" cy="540" r="501" fill="none" stroke="#3B0E5E" stroke-width="6"/></svg>
</body></html>"""

BANNER_C = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{hud.CSS}
html,body{{width:1200px;height:600px}}
</style></head><body>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,{PURPLE} 0%,{PINK} 38%,{CORAL} 62%,{GOLD} 76%)"></div>
<svg width="1200" height="600" style="position:absolute;inset:0">
  <defs><linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TEAL}"/><stop offset="1" stop-color="#0E6F8C"/></linearGradient></defs>
  <circle cx="600" cy="460" r="200" fill="#FFE29A" opacity=".95"/>
  <rect x="0" y="455" width="1200" height="145" fill="url(#sea)"/>
  {"".join(f'<rect x="{600 - w // 2}" y="{470 + k * 18}" width="{w}" height="5" rx="2" fill="#FFE29A" opacity="{.8 - k * .1:.2f}"/>' for k, w in enumerate((300, 240, 190, 140, 100, 60)))}
  {palm(90, 520, 400, 40, 1.25, fill="#3B0E5E")}{palm(230, 540, 300, 30, .95, fill="#3B0E5E")}
  {palm(1110, 520, 380, -45, 1.2, fill="#3B0E5E")}
</svg>
<div style="position:absolute;left:150px;top:140px;font-family:Barlow;font-weight:900;font-style:italic;font-size:122px;letter-spacing:6px;
  color:transparent;-webkit-text-stroke:4px rgba(255,255,255,.8)">VICE CITY</div>
</body></html>"""

# ------------------------------------------------------------------ version D : la synthèse des bonnes pratiques
# Un seul élément fort lisible en tout petit (« GTA 6 » blanc en relief), fort contraste, aucun détail fin,
# le dégradé de GTA 6 (or, corail, rose, violet), « ASTUCES FR » en gros sur la page du profil.
# Image pleine (pas de coins blancs ni d'anneau) : TikTok trace son propre contour, et l'en-tête automatique
# du profil (photo agrandie et floutée) reste un beau dégradé.
LOGO_D = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{hud.CSS}
html,body{{width:1080px;height:1080px;background:#fff}}
.w{{font-family:Barlow;font-weight:900;font-style:italic;color:#fff;line-height:.8}}
</style></head><body>
<div style="position:absolute;inset:0;background:linear-gradient(150deg,{GOLD} 0%,{CORAL} 28%,{PINK} 62%,{PURPLE} 100%)">
  <div style="position:absolute;left:150px;top:230px;width:780px;height:780px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,232,170,.55),rgba(255,232,170,0))"></div>
</div>
<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:190px">
  <div class="w" style="font-size:250px;letter-spacing:8px;text-shadow:{",".join(f"{i}px {i}px 0 #3B0E5E" for i in range(1, 15))}">GTA</div>
  <div class="w" style="font-size:560px;margin-top:4px;text-shadow:{",".join(f"{i}px {i}px 0 #3B0E5E" for i in range(1, 27))}">6</div>
</div>
<div style="position:absolute;left:0;right:0;top:790px;display:flex;justify-content:center">
  <div style="padding:14px 46px;border-radius:999px;background:#2A0B4D;border:6px solid #fff;font:900 84px Inter;letter-spacing:8px;color:#fff;box-shadow:0 10px 0 rgba(59,14,94,.45)">ASTUCES <span style="color:{TEAL}">FR</span></div>
</div>

</body></html>"""

BANNER_D = BANNER_C

VARIANTS = {"a": (LOGO_A, BANNER_A), "b": (LOGO_B, BANNER_B), "c": (LOGO_C, BANNER_C), "d": (LOGO_D, BANNER_D)}


def apercu(logo, ban, out):
    """La bannière sous une imitation de l'interface du profil (largeur 1186, comme un iPhone), puis le logo à 3 tailles."""
    from PIL import Image, ImageDraw, ImageFont
    W = 1186
    prev = Image.new("RGB", (W, 900), "white")
    prev.paste(ban.resize((W, W // 2), Image.LANCZOS), (0, 0))
    fade = Image.new("L", (W, W // 2), 0)
    fd = ImageDraw.Draw(fade)
    for y in range(W // 2):
        t = max(0, (y - W // 2 * 0.45) / (W // 2 * 0.55))
        fd.line([(0, y), (W, y)], fill=int(255 * min(1, t) ** 1.4 * 0.85))
    prev.paste(Image.new("RGB", (W, W // 2), "white"), (0, 0), fade)
    d = ImageDraw.Draw(prev)
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 34)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    d.ellipse((35, 182, 121, 268), fill=(110, 60, 40))
    d.rounded_rectangle((770, 182, 940, 268), 43, fill=(110, 60, 40))
    for cx in (994, 1108):
        d.ellipse((cx - 43, 182, cx + 43, 268), fill=(110, 60, 40))
    d.text((44, 320), "GTA 6 Astuces & Secrets FR", font=f1, fill="black")
    d.text((44, 395), "@grand_theft_auto_6vi", font=f2, fill=(130, 130, 130))
    d.text((44, 480), "0 Suivis    75 Followers    1 913 J'aime", font=f2, fill="black")
    av = logo.resize((260, 260), Image.LANCZOS)
    m = Image.new("L", (260, 260), 0); ImageDraw.Draw(m).ellipse((0, 0, 259, 259), fill=255)
    prev.paste(av, (884, 340), m)
    x = 40
    for size in (200, 110, 56):
        sm = logo.resize((size, size), Image.LANCZOS)
        mk = Image.new("L", (size, size), 0); ImageDraw.Draw(mk).ellipse((0, 0, size - 1, size - 1), fill=255)
        prev.paste(sm, (x, 660), mk)
        x += size + 40
    prev.save(out, quality=90)


def entete_auto(logo, out):
    """Sans image d'en-tête personnalisée, TikTok remplit le haut du profil avec la photo de profil agrandie et floutée
    (vu sur la capture du profil de Romain le 1/12) : on simule cette bande pour vérifier qu'elle reste jolie."""
    from PIL import Image, ImageFilter
    W = 1186
    big = logo.resize((W, W), Image.LANCZOS).filter(ImageFilter.GaussianBlur(10))
    top = (W - W // 2) // 2
    apercu(logo, big.crop((0, top, W, top + W // 2)), out)


def main():
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = [a for a in sys.argv[1:] if a in VARIANTS] or list(VARIANTS)
    for v in wanted:
        lh, bh = VARIANTS[v]
        shot(lh, 1080, 1080, f"/tmp/logo-{v}.png")
        shot(bh, 1200, 600, f"/tmp/banniere-{v}.png")
        logo = Image.open(f"/tmp/logo-{v}.png").convert("RGB"); logo.save(OUT / f"logo-{v}.jpg", quality=93)
        ban = Image.open(f"/tmp/banniere-{v}.png").convert("RGB"); ban.save(OUT / f"banniere-{v}.jpg", quality=93)
        apercu(logo, ban, f"/tmp/profil-apercu-{v}.jpg")
        entete_auto(logo, f"/tmp/profil-entete-auto-{v}.jpg")
        print(f"version {v} : profil/logo-{v}.jpg, profil/banniere-{v}.jpg, aperçu /tmp/profil-apercu-{v}.jpg")


if __name__ == "__main__":
    main()
