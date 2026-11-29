#!/usr/bin/env python3
"""Mème de tendance « grille » : 4 images en carré (2x2) sur fond noir, une légende au centre.

C'est le format des tendances TikTok du type « Je déteste Lucia / Je tolère Lucia / Je respecte Lucia /
Je suis loyal envers Lucia / J'aime Lucia » : une slide par niveau, la dernière fait la chute.

Usage : python3 outils/tendance.py posts/<dossier>/spec.json
Sortie : posts/<dossier>/slide-01.jpg … (1080x1920) et /tmp/<dossier>-planche.jpg

spec.json :
{
  "slides": [
    {"cells": ["img/a.jpg", "img/b.jpg", "img/c.jpg", "img/d.jpg"],   les 4 images, dans l'ordre haut gauche,
                                                                        haut droite, bas gauche, bas droite
     "text": "Je déteste Lucia"},                                       la légende au centre (blanc, contour noir)
    {"cells": [...], "badge": "img/badge.jpg"}                          ou une image au centre (la chute)
    {"cells": [...], "dots": true}                                      ou les trois petits points blancs cerclés de
                                                                        noir, comme dans la tendance d'origine
  ]
}
Règles : images de banque/ uniquement, sans pseudo ni texte d'origine (recadrer) ; légende courte, en français.
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hud  # noqa: E402  (polices du compte)

CSS = f"""
@font-face{{font-family:Inter;font-weight:800;src:url({hud.FONTS}/inter-latin-800-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:800;src:url({hud.FONTS}/inter-latin-ext-800-normal.woff2);unicode-range:U+0100-024F}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;background:#000;overflow:hidden}}
.brand{{position:absolute;left:0;right:0;top:300px;text-align:center;font:800 30px Inter;letter-spacing:2px;color:rgba(255,255,255,.55)}}
.grid{{position:absolute;left:0;top:420px;width:1080px;height:1080px;display:grid;grid-template-columns:1fr 1fr;gap:6px;background:#000}}
.grid img{{width:100%;height:100%;object-fit:cover;display:block}}
.cap{{position:absolute;left:40px;right:40px;top:960px;transform:translateY(-50%);text-align:center;
  font:800 76px/1.1 Inter;color:#fff;
  text-shadow:-4px -4px 0 #000,4px -4px 0 #000,-4px 4px 0 #000,4px 4px 0 #000,0 -4px 0 #000,0 4px 0 #000,-4px 0 0 #000,4px 0 0 #000,0 0 24px rgba(0,0,0,.7)}}
.dots{{position:absolute;left:50%;top:960px;transform:translate(-50%,-50%);display:flex;gap:14px}}
.dots i{{display:block;width:32px;height:32px;border-radius:50%;background:#fff;box-shadow:0 0 0 11px #000}}
.badge{{position:absolute;left:50%;top:960px;transform:translate(-50%,-50%);width:900px;border-radius:14px;
  box-shadow:0 0 0 6px #000,0 12px 50px rgba(0,0,0,.8)}}
"""


def page(s, base):
    cells = "".join(f'<img src="{(base / c).resolve().as_uri()}">' for c in s["cells"])
    if s.get("dots"):
        mid = '<div class="dots"><i></i><i></i><i></i></div>'
    elif s.get("badge"):
        mid = f'<img class="badge" src="{(base / s["badge"]).resolve().as_uri()}">'
    else:
        mid = f'<div class="cap">{hud.nbsp(s["text"])}</div>'
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="brand">GTA 6 ASTUCES FR</div><div class="grid">{cells}</div>{mid}</body></html>"""


def render(spec_path):
    spec_path = pathlib.Path(spec_path).resolve()
    base = spec_path.parent
    slides = json.loads(spec_path.read_text())["slides"]
    from playwright.sync_api import sync_playwright
    from PIL import Image
    tmp = pathlib.Path("/tmp") / f"tendance-{base.name}"
    tmp.mkdir(parents=True, exist_ok=True)
    for old in base.glob("slide-*.jpg"):
        old.unlink()
    with sync_playwright() as p:
        kw = {"args": ["--allow-file-access-from-files"]}
        if pathlib.Path("/usr/bin/google-chrome").exists():
            kw["executable_path"] = "/usr/bin/google-chrome"
        br = p.chromium.launch(**kw)
        pg = br.new_page(viewport={"width": 1080, "height": 1920})
        for k, s in enumerate(slides, 1):
            f = tmp / f"s{k}.html"
            f.write_text(page(s, base))
            pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
            png = tmp / f"s{k}.png"
            pg.screenshot(path=str(png))
            Image.open(png).convert("RGB").save(base / f"slide-{k:02d}.jpg", quality=92)
            print(f"slide {k:02d}")
        br.close()
    ims = [Image.open(base / f"slide-{k:02d}.jpg").resize((270, 480)) for k in range(1, len(slides) + 1)]
    sheet = Image.new("RGB", (len(ims) * 280 + 10, 500), "#111")
    for k, im in enumerate(ims):
        sheet.paste(im, (10 + k * 280, 10))
    sheet_path = pathlib.Path("/tmp") / f"{base.name}-planche.jpg"
    sheet.save(sheet_path, quality=88)
    print("planche :", sheet_path)
    return 0


if __name__ == "__main__":
    sys.exit(render(sys.argv[1]))
