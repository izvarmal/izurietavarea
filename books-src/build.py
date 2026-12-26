"""Builds the standalone /books landing page (EN, ES, ZH) into ../books. Run: python3 books-src/build.py
Copy lives in content.py. Independent of the main site: nothing here reads or writes it."""
import html, json
from pathlib import Path
from content import T, URL
OUT = Path(__file__).resolve().parent.parent / "books"
BASE = "https://izurietavarea.com/books/"
MAIL = "hello@storefrontmastery.com"
def e(s):
    """Escape, set curly apostrophes, and turn | into a chosen line break."""
    return html.escape(s.replace("'", "\u2019")).replace("|", "<br>")
ORDER = [("en", "EN", "English"), ("es", "ES", "Español"), ("zh", "中文", "中文")]
HL = {"en": "en", "es": "es", "zh": "zh-Hans"}

def scallop(a, b, n=24):
    return ('<svg class="scallop" viewBox="0 0 %d 16" preserveAspectRatio="none" aria-hidden="true">' % (n*10) + "".join(
        f'<path d="M{10*i} 0h10v11a5 5 0 0 1-10 0z" fill="{a if i % 2 == 0 else b}"/>' for i in range(n)) + "</svg>")

def shop(t):
    win = lambda x: f'<g><rect x="{x}" y="70" width="70" height="104" fill="#221d2e" stroke="#d9c9a8" stroke-width="6"/><path d="M{x+35} 70v104M{x} 122h70" stroke="#d9c9a8" stroke-width="4"/><rect class="uplight" x="{x+3}" y="73" width="64" height="98" fill="#ffc42e"/></g>'
    fl = t["flyers"]
    pos = [(92,300,66,44,-5,"#fff"),(166,292,60,58,3,"#ff9eb5"),(240,302,72,40,-2,"#fff"),(110,360,78,46,4,"#ffe9a8"),(222,356,70,54,-6,"#fff")]
    fly = "".join(f'<g transform="rotate({r} {x+w/2} {y+h/2})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/><text x="{x+w/2}" y="{y+h/2+5}" text-anchor="middle" font-size="14" font-weight="700" fill="#17130f">{e(s)}</text></g>' for (x,y,w,h,r,c),s in zip(pos, fl))
    aw = "".join(f'<path d="M{64+32*i} 262h32v44a16 13 0 0 1-32 0z" fill="{"#e8432a" if i%2==0 else "#f5f0e4"}"/>' for i in range(16))
    loaf = lambda x,y: f'<path d="M{x} {y}q0-20 24-20t24 20z" fill="#c8792b"/><path d="M{x+13} {y-15}l5 9M{x+24} {y-17}l5 10" stroke="#f3d29a" stroke-width="3"/>'
    return f'''<svg id="shop" class="shop" viewBox="0 0 640 540" role="img" aria-label="{e(t["svg_label"])}">
<rect width="640" height="540" fill="#3a3350"/><circle cx="560" cy="52" r="20" fill="#f5f0e4" opacity=".85"/>
<rect x="0" y="120" width="40" height="350" fill="#2a2438"/><rect x="600" y="96" width="40" height="374" fill="#2a2438"/>
<rect x="40" y="34" width="560" height="436" fill="#8a5a49"/><path d="M40 60h560M40 194h560" stroke="#74493b" stroke-width="3"/>
<rect x="30" y="22" width="580" height="18" fill="#d9c9a8"/>
{win(106)}{win(285)}{win(464)}
<rect x="52" y="204" width="536" height="266" fill="#2d3a36"/>
<rect x="52" y="204" width="536" height="58" fill="#46534d"/>
<g class="old-sign"><rect x="180" y="212" width="280" height="42" fill="#e9e2d0"/><text x="320" y="230" text-anchor="middle" font-size="13" font-style="italic" fill="#6d6455">{e(t["shop_old"])}</text><text x="320" y="247" text-anchor="middle" font-size="12" fill="#6d6455">{e(t["shop_tel"])}</text></g>
<g class="new-sign"><rect x="52" y="200" width="536" height="64" fill="#17130f"/><text x="320" y="249" text-anchor="middle" class="big" fill="#ffc42e">{e(t["shop"])}</text></g>
<rect x="80" y="282" width="250" height="142" fill="#15131b"/>
<rect x="374" y="282" width="180" height="188" fill="#1c1922"/>
<g class="glow"><rect x="80" y="282" width="250" height="142" fill="#ffd777"/><rect x="394" y="294" width="96" height="164" fill="#ffd777"/><rect x="510" y="294" width="34" height="164" fill="#ffd777"/></g>
<g class="goods"><path d="M80 372h250M80 420h250" stroke="#6b3f22" stroke-width="8"/>{loaf(98,368)}{loaf(154,368)}{loaf(210,368)}{loaf(266,368)}{loaf(124,416)}{loaf(184,416)}{loaf(244,416)}</g>
<rect x="80" y="282" width="250" height="142" fill="none" stroke="#d9c9a8" stroke-width="7"/>
<path d="M394 294h96v176h-96zM510 294h34v164h-34z" fill="none" stroke="#d9c9a8" stroke-width="7"/><circle cx="480" cy="390" r="5" fill="#d9c9a8"/>
<g class="flyers">{fly}<rect x="408" y="330" width="66" height="50" fill="#fff" transform="rotate(4 440 355)"/><path d="M416 344h50M416 354h44M416 364h48" stroke="#8b8378" stroke-width="3" transform="rotate(4 440 355)"/></g>
<rect y="470" width="640" height="70" fill="#8d8798"/><path d="M0 500h640M160 470l-24 70M330 470v70M500 470l24 70" stroke="#777184" stroke-width="2"/>
<path class="pool" d="M80 470h474l50 70H30z" fill="#ffd777"/>
<g class="awn"><path d="M64 262h512v8H64z" fill="#17130f"/>{aw}</g>
<g class="lamps"><path d="M150 200v-14h16M320 200v-14h16M490 200v-14h16" stroke="#17130f" stroke-width="4" fill="none"/><path d="M158 186h20l6 12h-32zM328 186h20l6 12h-32zM498 186h20l6 12h-32z" fill="#17130f"/></g>
<g class="benchg"><path d="M120 452h170M120 466h170" stroke="#e8432a" stroke-width="9" stroke-linecap="round"/><path d="M136 466v36M274 466v36M136 452v-16M274 452v-16" stroke="#17130f" stroke-width="6"/><path d="M120 436h170" stroke="#e8432a" stroke-width="9" stroke-linecap="round"/>
<g id="pl"><path d="M346 474h40l-6 38h-28z" fill="#ffc42e"/><path d="M366 474c-34-8-34-44-20-56 6 18 14 24 18 30 0-24 8-40 20-46 8 24 2 42-6 50 10-4 18-2 24 2-6 14-18 20-36 20z" fill="#2f9a6f"/></g><use href="#pl" x="214"/></g>
</svg>'''

def buy(t, k, cls="btn"):
    b = t[k]
    return f'<a class="{cls}" href="{URL[k]}" rel="noopener"><span>{e(b["btn"])}</span><span class="price">{b["price"]}</span></a>'

def front(t, k):
    b = t[k]; img = t["rules_cover"] if k == "rules" else k
    w, h = {"rules": (800,1000), "guide": (800,1132), "mavericks": (771,1199)}[k]
    alt = t[{"rules":"cover_rules","guide":"cover_guide","mavericks":"cover_mav"}[k]]
    sc = {"rules": ("#e8432a","#ffffff"), "guide": ("#f2c063","#f5f0e4"), "mavericks": ("#17130f","#ffffff")}[k]
    gl = f'<p class="gloss">{e(b["gloss"])}</p>' if b.get("gloss") else ""
    en = ' lang="en"' if (t["lang"] != "en" and not (k == "rules" and t["lang"] == "es")) else ""
    lst = ""
    if b.get("list"):
        lst = f'<div class="ten"><h4>{e(b["list_h"])}</h4><ol>' + "".join(f"<li><span>{e(x)}</span></li>" for x in b["list"]) + "</ol></div>"
    return f'''<article class="front {k}" id="{k}" aria-labelledby="h-{k}">{scallop(*sc)}
<p class="sign">{e(b["sign"])}</p>
<div class="front-in"><div class="cover"><a href="{URL[k]}" rel="noopener" tabindex="-1" aria-hidden="true"><img src="{t["root"]}assets/img/{img}.webp" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async"></a></div>
<div class="txt"><p class="tag">{e(b["tag"])}</p><h3 id="h-{k}"{en}>{e(b["h"])}</h3>{gl}<p class="pitch">{e(b["pitch"])}</p>
<ul>{"".join(f"<li>{e(x)}</li>" for x in b["pts"])}</ul>{buy(t,k)}<p class="meta">{e(b["meta"])}</p></div></div>{lst}</article>'''

def page(code):
    t = T[code]; r = t["root"]; url = BASE + t["path"]
    nav = "".join(f'<a href="{r or "./"}{T[c]["path"]}" lang="{HL[c]}" hreflang="{HL[c]}" aria-label="{full}"{" aria-current=page" if c == code else ""}>{lab}</a>' for c, lab, full in ORDER)
    alts = "".join(f'<link rel="alternate" hreflang="{HL[c]}" href="{BASE}{T[c]["path"]}">' for c, *_ in ORDER)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Book", "name": T["en"][k]["h"], "author": {"@type": "Person", "name": "Jaime J. Izurieta"}, "bookFormat": "https://schema.org/EBook",
         "inLanguage": ["en", "es"] if k == "rules" else "en", "image": f"{BASE}assets/img/{'rules-en' if k == 'rules' else k}.webp",
         "offers": {"@type": "Offer", "price": T["en"][k]["price"].strip("$"), "priceCurrency": "USD", "url": URL[k], "availability": "https://schema.org/InStock"}} for k in URL]}
    fixes = "".join(f'<button type="button" data-fix="{k}" data-tip="{e(tip)}" aria-pressed="false"><i aria-hidden="true"></i>{e(l)}</button>' for k, l, tip in t["fixes"])
    msg = json.dumps(dict(start=t["fix_start"], count=t["fix_count"], done=t["fix_done"]), ensure_ascii=False)
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in t["faq"])
    zhf = f'<link rel="stylesheet" href="{r}assets/zh.css">' if code == "zh" else ""
    note = f'<p class="qnote">{e(t["quote_note"])}</p>' if t["quote_note"] else ""
    return f'''<!doctype html>
<html lang="{t["lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"]).replace("<br>","|")}</title><meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="{url}">{alts}<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(t["h1"])}"><meta property="og:description" content="{e(t["desc"])}"><meta property="og:url" content="{url}"><meta property="og:locale" content="{t["og_locale"]}"><meta property="og:image" content="{BASE}assets/img/og-{code}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffc42e"><link rel="icon" href="{r}assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/books.css">{zhf}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head>
<body><a class="skip" href="#books">{e(t["skip"])}</a>
<div class="hero">{scallop("#17130f","#f5f0e4",32)}
<header class="wrap top"><p>{e(t["brand"])}</p><nav aria-label="{e(t["langs"])}">{nav}</nav></header>
<main id="main"><section class="wrap hero-in"><div class="hero-t"><h1>{e(t["h1"])}</h1><p class="sub">{e(t["sub"])}</p>
<div class="acts"><a class="btn hero-btn" href="{URL["rules"]}" rel="noopener">{e(t["cta"])}</a><a class="more" href="#books">{e(t["cta2"])}</a></div><p class="micro">{e(t["micro"])}</p></div>
<div class="fan"><img class="f3" src="{r}assets/img/mavericks.webp" width="771" height="1199" alt="{e(t["cover_mav"])}"><img class="f2" src="{r}assets/img/guide.webp" width="800" height="1132" alt="{e(t["cover_guide"])}"><img class="f1" src="{r}assets/img/{t["rules_cover"]}.webp" width="800" height="1000" alt="{e(t["cover_rules"])}" fetchpriority="high"></div></section></div>
<section class="test"><div class="wrap test-in"><div class="test-t"><h2>{e(t["test_h"])}</h2><p>{e(t["test_p"])}</p><div class="fixes">{fixes}</div>
<p class="status" role="status" aria-live="polite"><b>{e(t["fix_start"])}</b> <span></span></p><button type="button" class="reset" hidden>{e(t["fix_reset"])}</button><p class="after">{e(t["fix_after"])}</p></div>
<div class="stage">{shop(t)}</div></div></section>
<section class="pick" id="books"><div class="wrap"><h2>{e(t["pick_h"])}</h2><p class="lead">{e(t["pick_p"])}</p>{front(t,"rules")}<div class="pair">{front(t,"guide")}{front(t,"mavericks")}</div></div></section>
<section class="proof"><div class="wrap"><div class="proof-t"><h2>{e(t["proof_h"])}</h2><p>{e(t["proof_p"])}</p></div>
<div class="ba"><figure><img src="{r}assets/img/deli-before.webp" width="824" height="824" loading="lazy" alt="{e(t["before_alt"])}"><figcaption>{e(t["before"])}</figcaption></figure><figure><img src="{r}assets/img/deli-after.webp" width="824" height="824" loading="lazy" alt="{e(t["after_alt"])}"><figcaption>{e(t["after"])}</figcaption></figure></div></div></section>
<section class="who"><div class="wrap who-in"><img src="{r}assets/img/jaime.webp" width="640" height="728" loading="lazy" alt="{e(t["who_alt"])}"><div><h2>{e(t["who_h"])}</h2>{"".join(f"<p>{e(p)}</p>" for p in t["who_p"])}
<blockquote><p>{e(t["quote"])}</p><footer>{e(t["quote_by"])}</footer>{note}</blockquote></div></div></section>
<section class="faq"><div class="wrap faq-in"><h2>{e(t["faq_h"])}</h2><div>{faq}</div></div></section>
<section class="end"><div class="wrap"><h2>{e(t["end_h"])}</h2><p>{e(t["end_p"])}</p><div class="acts"><a class="btn" href="{URL["rules"]}" rel="noopener">{e(t["cta"])}</a><a class="more" href="#books">{e(t["cta2"])}</a></div></div></section></main>
<footer class="foot"><div class="wrap"><p>{e(t["foot"])}</p><p>{e(t["contact"])} <a href="mailto:{MAIL}">{MAIL}</a></p></div></footer>
<div class="bar" inert><span>{e(t["bar"])}</span><a class="btn" href="{URL["rules"]}" rel="noopener">{e(t["bar_btn"])}</a></div>
<script>window.BOOKS={msg}</script><script src="{r}assets/books.js" defer></script></body></html>
'''

for c in T:
    d = OUT / T[c]["path"]; d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page(c), encoding="utf-8")
print("built", list(T))
