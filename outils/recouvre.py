#!/usr/bin/env python3
"""Recouvre le texte anglais d'un mème par notre traduction, puis recadre l'image.

Usage : python3 outils/recouvre.py posts/<dossier>/recouvre.json
Spec : {"src": "banque/IMG_XXXX.jpeg" (chemin depuis la racine du dépôt),
        "out": "img/x.jpg" (chemin depuis le dossier du post),
        "crop": [x0, y0, x1, y1] (facultatif, coordonnées de l'image d'origine),
        "overlays": [{"x":..,"y":..,"w":..,"h":.., "text": "...", "size": 56,
                      "bg": "#fff", "color": "#111", "radius": 22, "style": "CSS en plus (facultatif)"}]}
Les overlays sont placés en coordonnées de l'image d'origine (avant recadrage).
Bulle blanche arrondie par défaut (style de nos mèmes) ; bg "#fff" et radius 0 pour un fond blanc uni.
Avec "style", un overlay sert aussi à annoter une capture (ex. cercle : text "", bg "transparent",
style "border:4px solid #FF3D8B;border-radius:50%;box-shadow:0 0 14px #FF3D8B").
Ensuite, faire le post avec meme.py (layout "contain") sur l'image produite.
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
F = (HERE / "fonts").as_uri()


def main(spec_path):
    spec_path = pathlib.Path(spec_path).resolve()
    s = json.loads(spec_path.read_text())
    from PIL import Image
    from playwright.sync_api import sync_playwright
    src = ROOT / s["src"]
    w, h = Image.open(src).size
    divs = ""
    for o in s.get("overlays", []):
        divs += (f'<div style="position:absolute;left:{o["x"]}px;top:{o["y"]}px;width:{o["w"]}px;height:{o["h"]}px;'
                 f'background:{o.get("bg", "#fff")};color:{o.get("color", "#111")};border-radius:{o.get("radius", 22)}px;'
                 f'font:800 {o.get("size", 56)}px/1.2 Inter;display:flex;align-items:center;justify-content:center;'
                 f'text-align:center;padding:0 14px;box-sizing:border-box;{o.get("style", "")}">{o["text"]}</div>')
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>'
            f'@font-face{{font-family:Inter;font-weight:800;src:url({F}/inter-latin-800-normal.woff2)}}'
            f'@font-face{{font-family:Inter;font-weight:800;src:url({F}/inter-latin-ext-800-normal.woff2);unicode-range:U+0100-024F}}'
            f'*{{margin:0;padding:0}}body{{width:{w}px;height:{h}px;position:relative;overflow:hidden}}</style></head>'
            f'<body><img src="{src.as_uri()}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px">{divs}</body></html>')
    tmp = pathlib.Path("/tmp") / f"recouvre-{spec_path.parent.name}.html"
    tmp.write_text(html)
    with sync_playwright() as p:
        kw = {"args": ["--allow-file-access-from-files"]}
        if pathlib.Path("/usr/bin/google-chrome").exists():
            kw["executable_path"] = "/usr/bin/google-chrome"
        br = p.chromium.launch(**kw)
        pg = br.new_page(viewport={"width": w, "height": h})
        pg.goto(tmp.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
        png = tmp.with_suffix(".png")
        pg.screenshot(path=str(png))
        br.close()
    im = Image.open(png).convert("RGB")
    if s.get("crop"):
        im = im.crop(tuple(s["crop"]))
    out = spec_path.parent / s["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=94)
    print("image :", out, im.size)


if __name__ == "__main__":
    main(sys.argv[1])
