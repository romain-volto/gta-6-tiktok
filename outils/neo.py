#!/usr/bin/env python3
"""Nouveaux designs de carrousels (maquettes du 11/12/2026, en test : hud.py reste le rendu par défaut).

Pourquoi : du 3 au 10/12, 17 posts sur 26 sont restés sous 1 000 vues avec les couvertures violettes de hud.py,
alors que nos posts à 68-122 K vues ont une image du jeu presque brute et peu de texte (voir STYLE.md, « Analyse du 11/12 »).

Usage : python3 outils/neo.py posts/<dossier>/spec.json
Spec : {"skin": "choc" | "quiz" | "recherche", "slides": [...]}

- skin "choc" (une de magazine, noir et jaune) : image en haut, très gros titre en bas.
    slide : image, pos (object-position, "50% 50%"), kickers [étiquette rouge, étiquette contour], num ("1"),
            title [lignes ; une ligne entre crochets = surlignée en jaune], sub (texte, <b> = jaune), size (150), brand (true/false),
            justify (true : chaque ligne du titre remplit la largeur, effet affiche), image_height (1200), fade (520 : hauteur du fondu noir)
- skin "quiz" (vrai ou faux, la réponse est sur la slide suivante) :
    question : kind "question", label, image, text, hint
    réponse  : kind "reponse", verdict "VRAI" ou "FAUX", image, text, next ("Question 2")
    fin      : kind "fin", stick ("TON SCORE ?"), image (fond), text, max (3), comment, rdv
- skin "recherche" (une barre de recherche avec la question que les joueurs tapent, la réponse dessous) :
    slide : query, image, pos, answer [lignes, crochets = surligné], sub, ring {x, y, r, label} (cercle sur la capture, en px affichés)
Le skin "natif" (astuce au format mème) se fait avec outils/meme.py.
Règles inchangées : français, pas d'emoji, pas de @, infos vérifiées dans 2 sources, rien d'important sous 1 500 px.
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
F = (HERE / "fonts").as_uri()
LOGO = (HERE.parent / "profil" / "logo-f.jpg").as_uri()
Y, R, G, INK = "#FFD21F", "#FF2D46", "#19C96B", "#08080A"

CSS = """
@font-face{font-family:Inter;font-weight:800;src:url(%F%/inter-latin-800-normal.woff2)}
@font-face{font-family:Inter;font-weight:800;src:url(%F%/inter-latin-ext-800-normal.woff2);unicode-range:U+0100-024F}
@font-face{font-family:Inter;font-weight:900;src:url(%F%/inter-latin-900-normal.woff2)}
@font-face{font-family:Inter;font-weight:900;src:url(%F%/inter-latin-ext-900-normal.woff2);unicode-range:U+0100-024F}
@font-face{font-family:Anton;src:url(%F%/anton-latin-400-normal.woff2)}
@font-face{font-family:Anton;src:url(%F%/anton-latin-ext-400-normal.woff2);unicode-range:U+0100-024F}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#08080A;color:#fff;font-family:Inter}
.abs{position:absolute}
.bg{position:absolute;left:-70px;top:-70px;width:1220px;height:2060px;object-fit:cover;filter:blur(36px) brightness(.42) saturate(1.25)}
.ln{white-space:nowrap}
.ln+.ln{margin-top:22px}
.hl{background:#FFD21F;color:#0B0B0D;padding:2px 20px 0;display:inline-block}
.tag{font:900 26px Inter;letter-spacing:3px;padding:10px 16px 9px;border-radius:8px;text-transform:uppercase;white-space:nowrap}
.tag.red{background:#FF2D46;color:#fff}
.tag.line{background:rgba(8,8,10,.62);color:#fff;border:2px solid rgba(255,255,255,.85)}
.num{font:400 230px/.86 Anton;color:transparent;-webkit-text-stroke:5px #FFD21F;margin-bottom:12px}
.sub{font:800 42px/1.3 Inter;margin-top:26px}
.sub b{color:#FFD21F;font-weight:900}
.brand{display:flex;align-items:center;gap:14px;margin-top:28px;font:800 26px Inter;color:rgba(255,255,255,.78)}
.brand img{width:52px;height:52px;border-radius:50%;border:2px solid #fff}
.stick{display:inline-block;font:400 112px/1 Anton;padding:20px 36px 12px;background:linear-gradient(100deg,#FFC15E,#FF3D8B 55%,#9B5CFF);color:#fff;
       border-radius:22px;transform:rotate(-3deg);box-shadow:0 12px 0 rgba(0,0,0,.55);text-shadow:0 4px 0 rgba(0,0,0,.25)}
.frame{position:absolute;left:60px;width:960px;border-radius:34px;overflow:hidden;border:6px solid #fff;box-shadow:0 24px 60px rgba(0,0,0,.6)}
.frame img{width:100%;height:100%;object-fit:cover;display:block}
.qtxt{position:absolute;left:70px;right:70px;text-align:center;font:900 60px/1.2 Inter;text-shadow:0 3px 14px rgba(0,0,0,.6)}
.qtxt b{color:#FFD21F}
.qtxt,.sub{text-wrap:balance}
.btn{flex:1;height:124px;border-radius:30px;display:flex;align-items:center;justify-content:center;font:400 74px/1 Anton;letter-spacing:2px;padding-top:6px}
.btn.v{border:6px solid #2BE27A;color:#2BE27A;background:rgba(43,226,122,.14)}
.btn.f{border:6px solid #FF5A6A;color:#FF5A6A;background:rgba(255,90,106,.14)}
.hint{position:absolute;left:0;right:0;text-align:center;font:900 30px Inter;letter-spacing:3px;text-transform:uppercase;color:#FFD21F}
.stamp{position:absolute;font:400 190px/1 Anton;background:#fff;border-radius:26px;padding:16px 44px 0;transform:rotate(-9deg);box-shadow:0 16px 40px rgba(0,0,0,.55)}
.pill{position:absolute;left:60px;width:960px;height:124px;border-radius:62px;background:#fff;display:flex;align-items:center;gap:22px;padding:0 40px;
      box-shadow:0 16px 40px rgba(0,0,0,.5)}
.pill span{font:800 46px Inter;color:#111;white-space:nowrap}
.pill svg,.pill .caret{flex:none}
.fin{flex:1;padding:26px;border-radius:24px;font:900 38px Inter;text-align:center}
.caret{width:5px;height:58px;background:#FF3D8B;margin-left:-12px}
.shot{position:absolute;left:0;width:1080px;object-fit:cover;border-top:6px solid #fff;border-bottom:6px solid #fff}
.ring{position:absolute;border-radius:50%;border:9px solid #FF3D8B;box-shadow:0 0 26px #FF3D8B,inset 0 0 22px rgba(255,61,139,.55)}
""".replace("%F%", F)

LOUPE = ('<svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="2.6" stroke-linecap="round">'
         '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>')

FIT = """() => {
  let shrunk = 0;
  for (const box of document.querySelectorAll('.fit')) {
    const max = box.clientWidth; let fs = parseFloat(getComputedStyle(box).fontSize); let g = 0;
    if (box.dataset.j === '1') {
      for (const l of box.querySelectorAll('.ln')) { let f = fs; l.style.fontSize = f + 'px'; while (l.scrollWidth > max + 1 && f > 40) { f -= 2; l.style.fontSize = f + 'px'; } }
      continue;
    }
    while (g++ < 90 && [...box.querySelectorAll('.ln')].some(l => l.scrollWidth > max + 1)) { fs -= 2; box.style.fontSize = fs + 'px'; shrunk++; }
  }
  for (const pl of document.querySelectorAll('.pill')) { const sp = pl.querySelector('span'); let f = 46; while (pl.scrollWidth > pl.clientWidth + 1 && f > 30) { f -= 1; sp.style.fontSize = f + 'px'; } }
  let bottom = 0;
  for (const e of document.querySelectorAll('.chk')) bottom = Math.max(bottom, Math.round(e.getBoundingClientRect().bottom));
  return {bottom, shrunk};
}"""


def typo(o):
    """Espace insécable avant : ; ? ! et →, pour qu'une ligne ne commence jamais par un signe de ponctuation."""
    if isinstance(o, str):
        for c in ":;?!→":
            o = o.replace(" " + c, "\u00a0" + c)
        return o
    if isinstance(o, list):
        return [typo(x) for x in o]
    if isinstance(o, dict):
        return {k: (v if k in ("image", "pos") else typo(v)) for k, v in o.items()}
    return o


def uri(base, src):
    return (base / src).resolve().as_uri()


def lines(ls):
    return "".join(f'<div class="ln">{("<span class=hl>" + l[1:-1] + "</span>") if l.startswith("[") and l.endswith("]") else l}</div>' for l in ls)


def ring(s, top):
    r = s.get("ring")
    if not r:
        return ""
    out = f'<div class="ring" style="left:{r["x"] - r["r"]}px;top:{top + r["y"] - r["r"]}px;width:{2 * r["r"]}px;height:{2 * r["r"]}px"></div>'
    if r.get("label"):
        out += (f'<div style="position:absolute;left:{r["x"] + r["r"] - 30}px;top:{top + r["y"] - r["r"] - 18}px;transform:rotate(-3deg);background:#FF3D8B;color:#fff;'
                f'font:900 34px Inter;letter-spacing:1px;padding:10px 18px;border-radius:14px;white-space:nowrap;text-transform:uppercase;'
                f'box-shadow:0 6px 0 rgba(0,0,0,.5)">{r["label"]}</div>')
    return out


def choc(s, i, total, base):
    k = s.get("kickers", [])
    kick = ""
    if k:
        kick = ('<div class="abs" style="left:60px;top:186px;display:flex;gap:14px;align-items:center">'
                f'<span class="tag red">{k[0]}</span>' + (f'<span class="tag line">{k[1]}</span>' if len(k) > 1 else "") + "</div>")
    count = (f'<div class="abs" style="right:60px;top:194px;font:900 30px Inter;letter-spacing:5px;text-shadow:0 2px 10px rgba(0,0,0,.85)">'
             f'{i:02d}/{total:02d}</div>')
    num = f'<div class="num">{s["num"]}</div>' if s.get("num") else ""
    sub = f'<div class="sub">{s["sub"]}</div>' if s.get("sub") else ""
    brand = (f'<div class="brand"><img src="{LOGO}">GTA 6 Astuces &amp; Secrets FR</div>' if s.get("brand", i == 1) else "")
    h = s.get("image_height", 1200)
    return (f'<img src="{uri(base, s["image"])}" style="position:absolute;left:0;top:0;width:1080px;height:{h}px;object-fit:cover;'
            f'object-position:{s.get("pos", "50% 50%")};filter:contrast(1.06) saturate(1.14) brightness(1.05)">'
            f'<div style="position:absolute;left:0;top:0;width:1080px;height:{h + 10}px;background:linear-gradient(180deg,rgba(8,8,10,.8) 0,rgba(8,8,10,.28) 200px,'
            f'rgba(8,8,10,0) 400px,rgba(8,8,10,0) {h - s.get("fade", 520)}px,rgba(8,8,10,.86) {h - 90}px,{INK} {h}px)"></div>'
            + kick + count +
            f'<div class="abs chk" style="left:60px;right:120px;bottom:{1920 - s.get("bottom", 1490)}px">{num}'
            f'<div class="fit" data-j="{1 if s.get("justify") else 0}" style="font:400 {s.get("size", 150)}px/1.05 Anton;text-transform:uppercase;text-shadow:0 5px 0 rgba(0,0,0,.35)">{lines(s.get("title", []))}</div>'
            f'{sub}{brand}</div>')


def quiz(s, i, total, base):
    img = uri(base, s["image"])
    out = f'<img class="bg" src="{img}">'
    out += (f'<div class="abs" style="left:0;right:0;top:176px;text-align:center"><span class="tag line">{s.get("label", "Quiz GTA 6")}</span></div>'
            f'<div class="abs" style="left:0;right:0;top:256px;text-align:center"><span class="stick">{s.get("stick", "VRAI OU FAUX ?")}</span></div>')
    if s.get("kind") == "fin":
        chips = "".join(f'<div style="flex:1;height:150px;border-radius:26px;display:flex;align-items:center;justify-content:center;font:400 96px/1 Anton;padding-top:8px;'
                        f'{"background:" + Y + ";color:#0B0B0D" if k == s.get("max", 3) else "background:rgba(255,255,255,.12);border:4px solid rgba(255,255,255,.4)"}">{k}</div>'
                        for k in range(s.get("max", 3) + 1))
        return out + (f'<div class="qtxt" style="top:520px">{s.get("text", "")}</div>'
                      f'<div class="abs" style="left:90px;right:90px;top:740px;display:flex;gap:22px">{chips}</div>'
                      f'<div class="qtxt" style="top:960px;font-size:50px">{s.get("comment", "")}</div>'
                      '<div class="abs" style="left:90px;right:90px;top:1150px;display:flex;gap:22px">'
                      '<div class="fin" style="background:rgba(255,255,255,.12);border:3px solid rgba(255,255,255,.35)">Enregistre</div>'
                      '<div class="fin" style="background:#FF3D8B;box-shadow:0 0 30px rgba(255,61,139,.6)">Abonne-toi</div></div>'
                      f'<div class="hint chk" style="top:1350px">{s.get("rdv", "")}</div>')
    out += f'<div class="frame" style="top:470px;height:520px"><img src="{img}" style="object-position:{s.get("pos", "50% 50%")}"></div>'
    if s.get("kind") == "reponse":
        col = G if s.get("verdict", "FAUX").upper() == "VRAI" else R
        out += (f'<div class="stamp" style="right:50px;top:850px;color:{col};border:12px solid {col}">{s.get("verdict", "FAUX")}</div>'
                f'<div class="qtxt chk" style="top:1130px;font-size:54px">{s.get("text", "")}</div>')
        if s.get("next"):
            out += (f'<div class="abs chk" style="left:0;right:0;top:1380px;text-align:center"><span style="display:inline-block;background:{Y};color:#0B0B0D;'
                    f'font:900 36px Inter;letter-spacing:2px;padding:20px 34px;border-radius:50px;text-transform:uppercase">{s["next"]} →</span></div>')
    else:
        out += (f'<div class="qtxt" style="top:1040px">{s.get("text", "")}</div>'
                '<div class="abs" style="left:70px;right:70px;top:1290px;display:flex;gap:26px"><div class="btn v">VRAI</div><div class="btn f">FAUX</div></div>'
                f'<div class="hint chk" style="top:1444px">{s.get("hint", "Choisis, puis glisse pour la réponse →")}</div>')
    return out


def recherche(s, i, total, base):
    img = uri(base, s["image"])
    top, h = s.get("shot_top", 404), s.get("shot_height", 560)
    sub = f'<div class="sub" style="margin-top:18px">{s["sub"]}</div>' if s.get("sub") else ""
    return (f'<img class="bg" src="{img}">'
            f'<div class="pill" style="top:{s.get("pill_top", 236)}px">{LOUPE}<span>{s.get("query", "")}</span><div class="caret"></div></div>'
            f'<img class="shot" src="{img}" style="top:{top}px;height:{h}px;object-position:{s.get("pos", "50% 50%")}">' + ring(s, top) +
            f'<div class="abs chk" style="left:60px;right:120px;top:{top + h + 44}px">'
            f'<div class="fit" style="font:400 {s.get("size", 150)}px/1.05 Anton;text-transform:uppercase;text-shadow:0 5px 0 rgba(0,0,0,.35)">{lines(s.get("answer", []))}</div>'
            f'{sub}</div>')


SKINS = {"choc": choc, "quiz": quiz, "recherche": recherche}


def render(spec_path):
    spec_path = pathlib.Path(spec_path).resolve()
    base = spec_path.parent
    spec = json.loads(spec_path.read_text())
    slides, skin = [typo(x) for x in spec["slides"]], SKINS[spec.get("skin", "choc")]
    from playwright.sync_api import sync_playwright
    from PIL import Image
    tmp = pathlib.Path("/tmp") / f"neo-{base.name}"
    tmp.mkdir(parents=True, exist_ok=True)
    for old in base.glob("slide-*.jpg"):
        old.unlink()
    bad = []
    with sync_playwright() as p:
        kw = {"args": ["--allow-file-access-from-files"]}
        if pathlib.Path("/usr/bin/google-chrome").exists():
            kw["executable_path"] = "/usr/bin/google-chrome"
        br = p.chromium.launch(**kw)
        pg = br.new_page(viewport={"width": 1080, "height": 1920})
        for i, s in enumerate(slides, 1):
            f = tmp / f"s{i}.html"
            f.write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{skin(s, i, len(slides), base)}</body></html>')
            pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
            r = pg.evaluate(FIT); pg.wait_for_timeout(80)
            pg.screenshot(path=str(tmp / f"s{i}.png"))
            Image.open(tmp / f"s{i}.png").convert("RGB").save(base / f"slide-{i:02d}.jpg", quality=92)
            print(f"slide {i:02d}: bas={r['bottom']}px réduit={r['shrunk']}")
            if r["bottom"] > 1500:
                bad.append(i)
        br.close()
    ims = [Image.open(base / f"slide-{i:02d}.jpg").resize((360, 640)) for i in range(1, len(slides) + 1)]
    sheet = Image.new("RGB", (len(ims) * 370 + 10, 660), "#111")
    for k, im in enumerate(ims):
        sheet.paste(im, (10 + k * 370, 10))
    out = pathlib.Path("/tmp") / f"{base.name}-planche.jpg"
    sheet.save(out, quality=90)
    print("planche :", out)
    for i in bad:
        print(f"ATTENTION slide {i:02d} : contenu sous 1 500 px, raccourcis le texte")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(render(sys.argv[1]))
