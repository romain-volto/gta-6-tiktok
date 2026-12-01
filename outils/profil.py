#!/usr/bin/env python3
"""Logo (photo de profil) et bannière du profil TikTok, dans le style HUD des carrousels.

Usage : python3 outils/profil.py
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

LOGO = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{hud.CSS}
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

BANNER = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{hud.CSS}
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


def main():
    from PIL import Image, ImageDraw, ImageFont
    OUT.mkdir(parents=True, exist_ok=True)
    shot(LOGO, 1080, 1080, "/tmp/logo.png")
    shot(BANNER, 1200, 600, "/tmp/banniere.png")
    logo = Image.open("/tmp/logo.png").convert("RGB"); logo.save(OUT / "logo.jpg", quality=93)
    ban = Image.open("/tmp/banniere.png").convert("RGB"); ban.save(OUT / "banniere.jpg", quality=93)

    # Aperçu : la bannière sous une imitation de l'interface du profil (largeur 1186, comme un iPhone), puis le logo à 3 tailles
    W = 1186
    prev = Image.new("RGB", (W, 900), "white")
    b = ban.resize((W, W // 2), Image.LANCZOS)
    prev.paste(b, (0, 0))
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
    for cx in (78,):
        d.ellipse((cx - 43, 182, cx + 43, 268), fill=(110, 60, 40))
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
        s = logo.resize((size, size), Image.LANCZOS)
        mk = Image.new("L", (size, size), 0); ImageDraw.Draw(mk).ellipse((0, 0, size - 1, size - 1), fill=255)
        prev.paste(s, (x, 660), mk)
        x += size + 40
    prev.save("/tmp/profil-apercu.jpg", quality=90)
    print("logo :", OUT / "logo.jpg")
    print("bannière :", OUT / "banniere.jpg")
    print("aperçu : /tmp/profil-apercu.jpg")


if __name__ == "__main__":
    main()
