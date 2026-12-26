"""Builds the standalone /books landing page (EN, ES, ZH) into ../books. Run: python3 books-src/build.py
Copy lives in content.py. Independent of the main site: nothing here reads or writes it."""
import hashlib, html, json
from pathlib import Path
from content import T, URL
OUT = Path(__file__).resolve().parent.parent / "books"
BASE = "https://izurietavarea.com/books/"
MAIL = "hello@storefrontmastery.com"
def ver(f):
    """Content hash on asset links, so an update never meets a cached old file."""
    return f + "?v=" + hashlib.md5((OUT / "assets" / f).read_bytes()).hexdigest()[:8]

def e(s):
    """Escape, set curly apostrophes, and turn | into a chosen line break."""
    return html.escape(s.replace("'", "\u2019")).replace("|", "<br>")
def link(t, k):
    """Buy link, or the English page while a language is under construction."""
    return t["root"] if t.get("soon") else URL[k]

ORDER = [("en", "EN", "English"), ("es", "ES", "Español"), ("zh", "中文", "中文")]
HL = {"en": "en", "es": "es", "zh": "zh-Hans"}

def scallop(a, b, n=24):
    return ('<svg class="scallop" viewBox="0 0 %d 16" preserveAspectRatio="none" aria-hidden="true">' % (n*10) + "".join(
        f'<path d="M{10*i} 0h10v11a5 5 0 0 1-10 0z" fill="{a if i % 2 == 0 else b}"/>' for i in range(n)) + "</svg>")

def buy(t, k, cls="btn"):
    b = t[k]; price = "" if t.get("soon") else f'<span class="price">{b["price"]}</span>'
    return f'<a class="{cls}" href="{link(t,k)}" rel="noopener"><span>{e(b["btn"])}</span>{price}</a>'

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
<div class="front-in"><div class="cover"><a href="{link(t,k)}" rel="noopener" tabindex="-1" aria-hidden="true"><img src="{t["root"]}assets/img/{img}.webp" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async"></a></div>
<div class="txt"><p class="tag">{e(b["tag"])}</p><h3 id="h-{k}"{en}>{e(b["h"])}</h3>{gl}<p class="pitch">{e(b["pitch"])}</p>
<ul>{"".join(f"<li>{e(x)}</li>" for x in b["pts"])}</ul>{buy(t,k)}<p class="meta">{e(b["meta"])}</p></div></div>{lst}</article>'''

def page(code):
    t = T[code]; books = [k for k in URL if k in t]; solo = len(books) == 1; r = t["root"]; url = BASE + t["path"]
    nav = "".join(f'<a href="{r or "./"}{T[c]["path"]}" lang="{HL[c]}" hreflang="{HL[c]}" aria-label="{full}"{" aria-current=page" if c == code else ""}>{lab}</a>' for c, lab, full in ORDER)
    alts = "".join(f'<link rel="alternate" hreflang="{HL[c]}" href="{BASE}{T[c]["path"]}">' for c, *_ in ORDER)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Book", "name": T["en"][k]["h"], "author": {"@type": "Person", "name": "Jaime J. Izurieta"}, "bookFormat": "https://schema.org/EBook",
         "inLanguage": ["en", "es"] if k == "rules" else "en", "image": f"{BASE}assets/img/{'rules-en' if k == 'rules' else k}.webp",
         "offers": {"@type": "Offer", "price": T["en"][k]["price"].strip("$"), "priceCurrency": "USD", "url": URL[k], "availability": "https://schema.org/InStock"}} for k in books]}
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in t["faq"])
    zhf = f'<link rel="stylesheet" href="{r}assets/{ver("zh.css")}">' if code == "zh" else ""
    soon = f'<p class="soon">{e(t["soon"])}</p>' if t.get("soon") else ""
    quote = f'<blockquote><p>{e(t["quote"])}</p><footer>{e(t["quote_by"])}</footer></blockquote>' if t.get("quote") else ""
    others = "" if solo else (f'<img class="f3" src="{r}assets/img/mavericks.webp" width="771" height="1199" alt="{e(t["cover_mav"])}">'
        f'<img class="f2" src="{r}assets/img/guide.webp" width="800" height="1132" alt="{e(t["cover_guide"])}">')
    pair = "" if solo else f'<div class="pair">{front(t,"guide")}{front(t,"mavericks")}</div>'
    return f'''<!doctype html>
<html lang="{t["lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"]).replace("<br>","|")}</title><meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="{url}">{alts}<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(t["h1"])}"><meta property="og:description" content="{e(t["desc"])}"><meta property="og:url" content="{url}"><meta property="og:locale" content="{t["og_locale"]}"><meta property="og:image" content="{BASE}assets/img/og-{code}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffc42e"><link rel="icon" href="{r}assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/{ver("books.css")}">{zhf}
{"" if soon else f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'}</head>
<body><a class="skip" href="#books">{e(t["skip"])}</a>
<div class="hero">{scallop("#17130f","#f5f0e4",32)}
<header class="wrap top"><p>{e(t["brand"])}</p><nav aria-label="{e(t["langs"])}">{nav}</nav></header>
<main id="main"><section class="wrap hero-in"><div class="hero-t">{soon}<h1>{e(t["h1"])}</h1><p class="sub">{e(t["sub"])}</p>
<div class="acts"><a class="btn hero-btn" href="{link(t,"rules")}" rel="noopener">{e(t["cta"])}</a><a class="more" href="#books">{e(t["cta2"])}</a></div><p class="micro">{e(t["micro"])}</p></div>
<div class="fan{" solo" if solo else ""}">{others}<img class="f1" src="{r}assets/img/{t["rules_cover"]}.webp" width="800" height="1000" alt="{e(t["cover_rules"])}" fetchpriority="high"></div></section></div>
<section class="pick" id="books"><div class="wrap"><h2>{e(t["pick_h"])}</h2><p class="lead">{e(t["pick_p"])}</p>{front(t,"rules")}{pair}</div></section>
<section class="proof"><div class="wrap"><div class="proof-t"><h2>{e(t["proof_h"])}</h2><p>{e(t["proof_p"])}</p></div>
<div class="ba"><figure><img src="{r}assets/img/deli-before.webp" width="824" height="824" loading="lazy" alt="{e(t["before_alt"])}"><figcaption>{e(t["before"])}</figcaption></figure><figure><img src="{r}assets/img/deli-after.webp" width="824" height="824" loading="lazy" alt="{e(t["after_alt"])}"><figcaption>{e(t["after"])}</figcaption></figure></div></div></section>
<section class="who"><div class="wrap who-in"><img src="{r}assets/img/jaime.webp" width="640" height="728" loading="lazy" alt="{e(t["who_alt"])}"><div><h2>{e(t["who_h"])}</h2>{"".join(f"<p>{e(p)}</p>" for p in t["who_p"])}{quote}</div></div></section>
<section class="faq"><div class="wrap faq-in"><h2>{e(t["faq_h"])}</h2><div>{faq}</div></div></section>
<section class="end"><div class="wrap"><h2>{e(t["end_h"])}</h2><p>{e(t["end_p"])}</p><div class="acts"><a class="btn" href="{link(t,"rules")}" rel="noopener">{e(t["cta"])}</a><a class="more" href="#books">{e(t["cta2"])}</a></div></div></section></main>
<footer class="foot"><div class="wrap"><p>{e(t["foot"])}</p><p>{e(t["contact"])} <a href="mailto:{MAIL}">{MAIL}</a></p></div></footer>
<div class="bar" inert><span>{e(t["bar"])}</span><a class="btn" href="{link(t,"rules")}" rel="noopener">{e(t["bar_btn"])}</a></div>
<script src="{r}assets/{ver("books.js")}" defer></script></body></html>
'''

for c in T:
    d = OUT / T[c]["path"]; d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page(c), encoding="utf-8")
print("built", list(T))
