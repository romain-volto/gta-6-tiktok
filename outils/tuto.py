#!/usr/bin/env python3
"""Carrousel « tuto » : une grande capture du jeu en haut, un bandeau sombre en bas, une astuce par slide.

Inspiré des tutos photo qui marchent sur TikTok (capture plein cadre, étiquette « ASTUCE 1 » penchée,
compteur 1/7, pastille de couleur, titre en deux couleurs, explication concrète, ligne de source),
avec les couleurs du compte (coucher de soleil de Vice City).

Usage : python3 outils/tuto.py posts/<dossier>/spec.json
Sortie : posts/<dossier>/slide-01.jpg … (1080x1920) et /tmp/<dossier>-planche.jpg

spec.json :
{
  "total": 7,             facultatif : nombre de slides du carrousel complet pour le compteur (par défaut : le nombre de slides)
  "source": "…",          facultatif : ligne de source en bas (par défaut : captures du jeu GTA VI, Rockstar Games)
  "slides": [
    {
      "photo": "img/x.jpg",   capture du jeu (chemin relatif au spec.json) qui correspond VRAIMENT à l'astuce ;
                              sans photo : fond plage de Vice City flouté
      "pos": "80% 50%",       cadrage de la capture (object-position), pour couper un logo ou une interface
      "sticker": "ASTUCE 1",  étiquette jaune penchée en haut à gauche (« SANS SPOIL », « ASTUCE 1 »…)
      "label": "ARGENT",      petite pastille de couleur au-dessus du titre (2 à 4 mots)
      "title": ["COFFRE DE BANQUE", "205 000 $"],  1re ligne en blanc, 2e ligne dans la couleur de la slide
      "body": "…",            2 à 4 lignes concrètes : boutons, lieux, chiffres ; <b>mot</b> pour un mot en couleur
      "color": "amber"        amber, pink ou cyan (une couleur par slide, en alternance)
    }
  ]
}
Règles : aucun @ ni pseudo sur les slides ; rien d'important sous y = 1500 (interface TikTok) ;
le titre se réduit tout seul pour tenir sur une ligne.
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hud  # noqa: E402  (polices, fond de la plage, typographie française)

COLORS = {"amber": "#FFC23D", "pink": "#FF4F9A", "cyan": "#55E6DC"}
STICKER = "#FFD84A"
BAND = "#1D0727"
SOURCE = "Source : captures du jeu GTA VI, Rockstar Games"
BRAND = "GTA 6 ASTUCES FR"

CSS = f"""
@font-face{{font-family:Inter;font-weight:800;src:url({hud.FONTS}/inter-latin-800-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:800;src:url({hud.FONTS}/inter-latin-ext-800-normal.woff2);unicode-range:U+0100-024F}}
@font-face{{font-family:Anton;src:url({hud.FONTS}/anton-latin-400-normal.woff2)}}
@font-face{{font-family:Anton;src:url({hud.FONTS}/anton-latin-ext-400-normal.woff2);unicode-range:U+0100-024F}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;background:{BAND};overflow:hidden;color:#fff;-webkit-font-smoothing:antialiased}}
.ph{{position:absolute;left:0;top:0;width:1080px;height:1260px;overflow:hidden}}
.ph img{{width:100%;height:100%;object-fit:cover;filter:saturate(1.1) contrast(1.05)}}
.ph img.bg{{filter:blur(6px) saturate(1.2);transform:scale(1.06)}}
.top{{position:absolute;left:0;right:0;top:0;height:460px;background:linear-gradient(rgba(10,2,14,.55),rgba(10,2,14,0))}}
.fade{{position:absolute;left:0;right:0;top:640px;height:640px;
  background:linear-gradient(to bottom,rgba(29,7,39,0) 0%,rgba(29,7,39,.72) 42%,{BAND} 84%)}}
.glow{{position:absolute;left:-200px;right:-200px;top:1150px;height:420px;
  background:radial-gradient(50% 50% at 50% 50%,rgba(255,90,54,.16),transparent 70%)}}
.brand{{position:absolute;left:72px;top:232px;font:800 34px Inter;letter-spacing:1px;text-shadow:0 2px 10px rgba(0,0,0,.7)}}
.sticker{{position:absolute;left:62px;top:300px;background:{STICKER};color:#14060E;font:400 80px/1 Anton;
  padding:22px 36px 16px;border-radius:16px;transform:rotate(-5deg);transform-origin:left center;
  box-shadow:0 10px 0 rgba(0,0,0,.32),0 18px 40px rgba(0,0,0,.35);letter-spacing:1px}}
.count{{position:absolute;right:70px;top:300px;background:#0C0610;color:#fff;font:400 60px/1 Anton;
  padding:18px 32px 14px;border-radius:999px;box-shadow:0 8px 30px rgba(0,0,0,.4)}}
.block{{position:absolute;left:72px;right:72px;bottom:440px;display:flex;flex-direction:column;align-items:flex-start}}
.label{{font:400 48px/1 Anton;color:#1A0520;padding:16px 26px 12px;border-radius:12px;margin-bottom:30px;letter-spacing:1px}}
.t{{font:400 176px/0.97 Anton;text-transform:uppercase;white-space:nowrap;width:100%;
  text-shadow:0 6px 28px rgba(0,0,0,.45)}}
.body{{font:800 47px/1.27 Inter,"DejaVu Sans",sans-serif;margin-top:32px;text-shadow:0 2px 14px rgba(0,0,0,.4)}}
.body b{{white-space:nowrap}}
.src{{font:800 27px Inter,sans-serif;color:rgba(255,255,255,.82);margin-top:38px}}
"""

FIT_JS = """() => {
  const ts = [...document.querySelectorAll('.t')];
  let s = parseFloat(getComputedStyle(ts[0]).fontSize), shrunk = false;
  const over = () => ts.some(e => e.scrollWidth > e.clientWidth + 1);
  while (over() && s > 70) { s -= 4; ts.forEach(e => e.style.fontSize = s + 'px'); shrunk = true; }
  const b = document.querySelector('.block').getBoundingClientRect();
  return {top: Math.round(b.top), size: s, shrunk};
}"""


def page(s, i, total, base, source):
    accent = COLORS.get(s.get("color", "amber"), COLORS["amber"])
    if s.get("photo"):
        img = f'<img src="{(base / s["photo"]).resolve().as_uri()}" style="object-position:{s.get("pos", "50% 50%")}">'
    else:
        img = f'<img class="bg" src="{hud.BG}">'
    t1, t2 = (s["title"] + [""])[:2]
    body = hud.nbsp(s.get("body", "")).replace("<b>", f'<b style="color:{accent}">')
    sticker = f'<div class="sticker">{s["sticker"]}</div>' if s.get("sticker") else ""
    label = f'<div class="label" style="background:{accent}">{s["label"]}</div>' if s.get("label") else ""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="ph">{img}</div><div class="top"></div><div class="fade"></div><div class="glow"></div>
<div class="brand">{BRAND}</div>{sticker}<div class="count">{i}/{total}</div>
<div class="block">{label}<div class="t">{hud.nbsp(t1)}</div><div class="t" style="color:{accent}">{hud.nbsp(t2)}</div>
<div class="body">{body}</div><div class="src">{source}</div></div>
</body></html>"""


def render(spec_path):
    spec_path = pathlib.Path(spec_path).resolve()
    base = spec_path.parent
    spec = json.loads(spec_path.read_text())
    slides = spec["slides"]
    total = spec.get("total", len(slides))
    source = spec.get("source", SOURCE)
    from playwright.sync_api import sync_playwright
    from PIL import Image
    tmp = pathlib.Path("/tmp") / f"tuto-{base.name}"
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
        for k, s in enumerate(slides, 1):
            n = s.get("n", k)  # numéro affiché dans le compteur
            f = tmp / f"s{k}.html"
            f.write_text(page(s, n, total, base, source))
            pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
            r = pg.evaluate(FIT_JS); pg.wait_for_timeout(100)
            if r["top"] < 470:  # le texte remonte sur l'étiquette et le compteur
                problems.append((k, r))
            png = tmp / f"s{k}.png"
            pg.screenshot(path=str(png))
            Image.open(png).convert("RGB").save(base / f"slide-{k:02d}.jpg", quality=92)
            print(f"slide {k:02d}: haut du texte={r['top']}px titre={r['size']}px réduit={r['shrunk']}")
        br.close()
    ims = [Image.open(base / f"slide-{k:02d}.jpg").resize((360, 640)) for k in range(1, len(slides) + 1)]
    cols = min(len(ims), 4)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 370 + 10, rows * 650 + 10), "#12040F")
    for k, im in enumerate(ims):
        sheet.paste(im, (10 + (k % cols) * 370, 10 + (k // cols) * 650))
    sheet_path = pathlib.Path("/tmp") / f"{base.name}-planche.jpg"
    sheet.save(sheet_path, quality=88)
    print("planche :", sheet_path)
    for k, r in problems:
        print(f"ATTENTION slide {k:02d} : texte trop long, il remonte sur l'étiquette ({r}) - raccourcis-le")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(render(sys.argv[1]))
