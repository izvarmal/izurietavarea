#!/usr/bin/env python3
"""Build the static site from templates/ and content/ into dist/.

    python3 build.py            preview build (placeholders shown, labeled)
    python3 build.py --release  refuses to build while any placeholder,
                                pending item or unverified contact remains

No dependencies beyond the Python standard library.
"""
import argparse, html, json, os, re, shutil, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
T = ROOT / "templates"
C = ROOT / "content"
SRC = ROOT / "src"


def esc(s):
    return html.escape(s, quote=True)


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{{" + k + "}}", str(v))
    left = re.findall(r"\{\{\w+\}\}", tpl)
    if left:
        sys.exit(f"Unfilled template slots: {sorted(set(left))}")
    return tpl


SITE_URL = "https://izurietavarea.com/"
SHARE_IMAGE = "assets/img/share-showtime-on-main-1200.jpg"


def seo(html, path):
    """Absolute canonical URL and share image for each page."""
    tags = (f'<link rel="canonical" href="{SITE_URL}{path}">\n'
            f'  <meta property="og:url" content="{SITE_URL}{path}">\n'
            f'  <meta property="og:image" content="{SITE_URL}{SHARE_IMAGE}">\n'
            f'  <meta property="og:image:alt" content="Jaime Izurieta leading a workshop with business owners in downtown Grand Rapids.">')
    marker = next(l for l in html.splitlines() if "og:image and canonical URL" in l)
    return html.replace(marker.strip(), tags).replace('content="summary"', 'content="summary_large_image"')


def asset_version(name):
    """Short content hash, appended to asset URLs so browsers never use a stale copy."""
    import hashlib
    return hashlib.sha1((ROOT / "src" / "assets" / name).read_bytes()).hexdigest()[:10]


def page(head_kw, body, footer_kw):
    head = (T / "_head.html").read_text()
    foot = (T / "_footer.html").read_text()
    # fill head and footer separately so body slots are not touched twice
    head_kw = dict(head_kw, css_v=asset_version("site.css"))
    footer_kw = dict(footer_kw, js_v=asset_version("site.js") + asset_version("motion.js")[:4])
    return fill(head, **head_kw) + "\n" + body + "\n" + fill(foot, **footer_kw)


def contact_items(site):
    out = []
    if site.get("email"):
        e = esc(site["email"])
        out.append(f'          <li><a href="mailto:{e}">{e}</a></li>')
    else:
        out.append('          <li><span>Email (pending verification)</span></li>')
    if site.get("linkedin"):
        out.append(f'          <li><a href="{esc(site["linkedin"])}" rel="me">LinkedIn</a></li>')
    else:
        out.append('          <li><span>LinkedIn (pending verification)</span></li>')
    return "\n".join(out)


def work_items(studies, prefix):
    return "\n".join(
        f'          <li><a href="{prefix}{s["slug"]}.html">{esc(s["district"])}</a></li>' for s in studies if s.get("featured", True)
    )


def title_lines(lines):
    return "\n".join(
        f'        <span class="mask-line"><span class="mask-line-inner" data-hero-line="{i}">{esc(l)}</span></span>'
        for i, l in enumerate(lines, 1)
    )


def pending_box(items, label="Pending verification"):
    if not items:
        return ""
    lis = "".join(f'<li class="placeholder-caption">{esc(p)}</li>' for p in items)
    return f'<div class="pending-note"><span class="placeholder-tag">{label}</span><ul>{lis}</ul></div>'


def render_home(site, studies):
    by_slug = {s["slug"]: s for s in studies}
    CAROUSEL = ["field-apps", "grand-rapids", "kearny", "perth-amboy", "museo-nomada",
                "merced", "rochester", "idea-factory", "panama-city"]
    CARD_IMG = {"field-apps": "field-apps-card-1600", "merced": "lovers-deli-before-after-1200", "idea-factory": "idea-factory-card-1600", "perth-amboy": "perth-amboy-card-1600", "panama-city": "panama-city-card-1600", "rochester": "rochester-card-1600"}
    cells = []
    for i, slug in enumerate(CAROUSEL):
        s = by_slug[slug]
        base = CARD_IMG.get(slug) or f'{s["image"]["base"]}-{s["image"]["sizes"][0]}'
        cells.append(f'''        <a href="work/{slug}.html" class="cv-card" data-i="{i}">
          <div class="cv-img"><img src="assets/img/{base}.jpg" alt="" loading="{'eager' if i < 3 else 'lazy'}" decoding="async"></div>
          <div class="cv-meta">
            <span class="micro-label">{esc(s["discipline"])}</span>
            <span class="cv-place">{esc(s["district"])}</span>
            <p class="cv-desc">{esc(s["card"])}</p>
            <span class="cv-read">Read the case &#8594;</span>
          </div>
        </a>''')
    dots = "".join(f'<button type="button" class="cv-dot" data-i="{i}" aria-label="Show project {i + 1}"></button>' for i in range(len(cells)))
    rows = []
    for e in site["expertise"]:
        links = " ".join(
            f'<a href="work/{w}.html">{esc(by_slug[w]["district"])}</a>' if isinstance(w, str)
            else (f'<a href="work/{w["slug"]}.html#{w["anchor"]}">{esc(w["label"])}</a>' if w.get("slug")
                  else f'<span>{esc(w["label"])}</span>')
            for w in e["work"]
        )
        rows.append(f'''        <li class="expertise-row">
          <span class="expertise-rule" aria-hidden="true"></span>
          <h3 class="expertise-title expertise-content">{esc(e["title"])}</h3>
          <div class="expertise-summary-wrap expertise-content">
            <span class="micro-label">What</span>
            <p class="expertise-summary">{esc(e["summary"])}</p>
            <div class="expertise-evidence"><span class="micro-label">See the work</span>{links}</div>
          </div>
        </li>''')
    body = fill((T / "home.html").read_text(), work_cells="\n".join(cells), work_dots=dots, expertise_rows="\n".join(rows), work_count=len(cells), work_map=(T / "partials" / "work-map.svg").read_text())
    return page(
        dict(title=esc(site["home_title"]), description=esc(site["home_description"]), og_type="website", root="", home=""),
        body,
        dict(contact_items=contact_items(site), email=esc(site["email"]), work_map=(T / "partials" / "work-map.svg").read_text(), work_items=work_items(studies, "work/"), year=site["year"], root=""),
    )


def jpeg_size(path):
    """Width and height of a JPEG, read from its header, so images reserve space before they load."""
    import struct
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return None
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        seg = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + seg
    return None


def dims(base, w):
    s = jpeg_size(ROOT / "src" / "assets" / "img" / f"{base}-{w}.jpg")
    return f' width="{s[0]}" height="{s[1]}"' if s else ""


def frame_body(s, prefix="../"):
    if s.get("frame_partial"):
        return (T / "partials" / s["frame_partial"]).read_text()
    if s.get("video"):
        v = s["video"]
        side = v.get("side")
        side_html = ""
        if side:
            steps = "".join(f"<li>{esc(x)}</li>" for x in side.get("steps", []))
            side_html = (f'<div class="video-side"><span class="micro-label">{esc(side["kicker"])}</span>'
                         f'<p class="video-title">{esc(side["title"])}</p><p class="video-text">{esc(side["body"])}</p>'
                         + (f'<ol class="video-steps">{steps}</ol>' if steps else "") + '</div>')
        return (f'<div class="video-group">{side_html}<figure class="frame-figure frame-video"><video controls playsinline preload="metadata" '
                f'poster="{prefix}assets/video/{v["poster"]}" width="{v["width"]}" height="{v["height"]}" aria-label="{esc(v["alt"])}">'
                f'<source src="{prefix}assets/video/{v["src"]}" type="video/mp4"></video>'
                + (f'<figcaption class="frame-label">{esc(v["caption"])}</figcaption>' if v.get("caption") else "") + '</figure></div>')
    img = s.get("image")
    if not img:
        return (f'<div class="frame-center-note"><p>{esc(s["frame"])}</p>'
                '<span>Frame reserved for authorized project material. Proposed designs will be labeled as proposals.</span></div>')
    srcset = ", ".join(f'{prefix}assets/img/{img["base"]}-{w}.jpg {w}w' for w in img["sizes"])
    return (f'<figure class="frame-figure"><img src="{prefix}assets/img/{img["base"]}-{img["sizes"][0]}.jpg"{dims(img["base"], img["sizes"][0])} srcset="{srcset}" '
            f'sizes="100vw" alt="{esc(img["alt"])}" loading="lazy" decoding="async"><figcaption class="frame-label">{esc(s.get("caption") or s["frame"])}</figcaption></figure>')


def row_figure(im, prefix):
    srcset = ", ".join(f'{prefix}assets/img/{im["base"]}-{w}.jpg {w}w' for w in im["sizes"])
    wide = im.get("wide")
    cls = "row-figure wide expertise-content" if wide else "row-figure"
    sizes = "(max-width: 1000px) 100vw, 960px" if wide else "(max-width: 760px) 100vw, 475px"
    cap = f'<figcaption class="frame-label">{esc(im["caption"])}</figcaption>' if im.get("caption") else ""
    return (f'<figure class="{cls}"><img src="{prefix}assets/img/{im["base"]}-{im["sizes"][0]}.jpg"{dims(im["base"], im["sizes"][0])} srcset="{srcset}" '
            f'sizes="{sizes}" alt="{esc(im["alt"])}" loading="lazy" decoding="async">{cap}</figure>'), bool(wide)


def viewer_html(v, prefix):
    """A page-by-page document viewer with previous/next arrows and a page counter."""
    n = len(v["pages"])
    items = []
    for k, b in enumerate(v["pages"], 1):
        srcset = ", ".join(f"{prefix}assets/img/{b}-{w}.jpg {w}w" for w in v["sizes"])
        items.append(
            f'<li class="doc-page" aria-roledescription="page" aria-label="Page {k} of {n}">'
            f'<img src="{prefix}assets/img/{b}-{v["sizes"][0]}.jpg" srcset="{srcset}" '
            f'sizes="(max-width: 760px) 86vw, 460px" alt="{esc(v["title"])}, page {k} of {n}" '
            f'width="1275" height="1650" loading="lazy" decoding="async"></li>')
    cap = f'<p class="frame-label doc-caption">{esc(v["caption"])}</p>' if v.get("caption") else ""
    return (f'<figure class="doc-viewer" aria-roledescription="document viewer" aria-label="{esc(v["title"])}">'
            f'<div class="doc-head"><span class="doc-title">{esc(v["title"])}</span>'
            f'<div class="doc-controls"><button type="button" class="ring-btn doc-prev" aria-label="Previous page">&larr;</button>'
            f'<span class="doc-count" aria-live="polite"><span class="doc-cur">1</span> / {n}</span>'
            f'<button type="button" class="ring-btn doc-next" aria-label="Next page">&rarr;</button></div></div>'
            f'<ol class="doc-track" tabindex="0">{"".join(items)}</ol>{cap}</figure>')


def viewers_block(vs, prefix):
    if not vs:
        return ""
    return f'<div class="doc-viewers expertise-content">{"".join(viewer_html(v, prefix) for v in vs)}</div>'


FEED_URL = "https://storefrontmastery.substack.com/feed"


def latest_substack(out):
    """Latest post from The Vertical Sidewalk, read at build time. Returns None if the feed is unreachable,
    so a failed fetch never breaks the build; the scheduled rebuild picks the next post up."""
    import urllib.request, xml.etree.ElementTree as ET, email.utils, html as htmlmod
    src = os.environ.get("SUBSTACK_FEED_FILE")
    try:
        if src:
            raw = Path(src).read_bytes()
        else:
            req = urllib.request.Request(FEED_URL, headers={"User-Agent": "izurietavarea.com site build"})
            raw = urllib.request.urlopen(req, timeout=15).read()
        item = ET.fromstring(raw).find("channel/item")
        if item is None:
            return None
        get = lambda tag: (item.findtext(tag) or "").strip()
        title, link, sub = get("title"), get("link"), get("description")
        if not title or not link.startswith("https://"):
            return None
        date = ""
        if get("pubDate"):
            d = email.utils.parsedate_to_datetime(get("pubDate"))
            date = f"{d.strftime('%B')} {d.day}, {d.year}"
        body = item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or ""
        paras = [htmlmod.unescape(re.sub(r"<[^>]+>", "", p)).strip() for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S)]
        paras = [p for p in paras if len(p) > 60]
        excerpt = ""
        if paras:
            excerpt = paras[0]
            if len(excerpt) > 320:
                excerpt = excerpt[:320].rsplit(" ", 1)[0].rstrip(",;:") + "\u2026"
        image = None
        enc = item.find("enclosure")
        if enc is not None and (enc.get("type") or "").startswith("image/") and not src:
            try:
                data = urllib.request.urlopen(urllib.request.Request(enc.get("url"), headers={"User-Agent": "izurietavarea.com site build"}), timeout=15).read()
                if len(data) < 3_000_000:
                    (out / "assets" / "img").mkdir(parents=True, exist_ok=True)
                    ext = ".png" if "png" in enc.get("type") else ".jpg"
                    (out / "assets" / "img" / f"substack-latest{ext}").write_bytes(data)
                    image = f"assets/img/substack-latest{ext}"
            except Exception:
                image = None
        return {"title": title, "link": link, "subtitle": sub, "date": date, "excerpt": excerpt, "image": image}
    except Exception as e:
        print(f"Substack feed unavailable ({e.__class__.__name__}); building without the latest post.")
        return None


def latest_post_html(p):
    if not p:
        return ""
    img = (f'<img class="latest-img" src="{esc(p["image"])}" alt="" loading="lazy" decoding="async">' if p.get("image") else "")
    sub = f'<p class="latest-sub">{esc(p["subtitle"])}</p>' if p.get("subtitle") else ""
    exc = f'<p class="latest-excerpt">{esc(p["excerpt"])}</p>' if p.get("excerpt") else ""
    date = f'<span class="latest-date">{esc(p["date"])}</span>' if p.get("date") else ""
    return (f'<a class="latest-post" href="{esc(p["link"])}" rel="noopener">{img}<div class="latest-body">'
            f'<span class="micro-label">Latest essay</span>{date}<p class="latest-title">{esc(p["title"])}</p>{sub}{exc}'
            f'<span class="latest-cta">Read on The Vertical Sidewalk <span aria-hidden="true">&rarr;</span></span></div></a>')


LATEST = None


ARROW = {"prev": '<line x1="19" y1="12" x2="5" y2="12"></line><polyline points="12 19 5 12 12 5"></polyline>',
         "next": '<line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline>'}


def carousel_block(items):
    """Coverflow carousel of framework cards; each card jumps to its row below."""
    if not items:
        return ""
    btns = "".join(
        f'<button type="button" class="ring-btn {k}" aria-label="{"Previous" if k == "prev" else "Next"} system">'
        f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ARROW[k]}</svg></button>'
        for k in ("prev", "next"))
    cards = "".join(
        f'<a class="cv-card" href="#{esc(r["id"])}" data-i="{i}" data-cursor="Read more">'
        f'<div class="cv-img"><img src="assets/img/{r["card"]["img"]}.jpg" alt="{esc(r["title"])}" loading="lazy" decoding="async"></div>'
        f'<div class="cv-meta"><span class="micro-label">{esc(r["label"])}</span><span class="cv-place">{esc(r["title"])}</span>'
        f'<p class="cv-desc">{esc(r["card"]["desc"])}</p><span class="cv-read">Read more ↓</span></div></a>'
        for i, r in enumerate(items))
    dots = "".join(f'<button type="button" class="cv-dot" data-i="{i}" aria-label="Show system {i + 1}"></button>' for i in range(len(items)))
    return f'''
          <div class="cv-block" data-carousel>
            <div class="cv-controls"><div class="ring-arrows" role="group" aria-label="Systems navigation">{btns}</div><span class="section-count" aria-live="polite">1 / {len(items)}</span></div>
            <div class="cv-stage" tabindex="0" aria-roledescription="carousel" aria-label="Systems">{cards}</div>
            <div class="cv-dots">{dots}</div>
          </div>'''


def render_section(site, studies, data):
    rows = []
    jumps = "".join(f'<a href="#{esc(r["id"])}">{esc(r["group"])}</a>' for r in data["rows"] if "group" in r)
    grouped = any("group" in r for r in data["rows"])
    hl = "h3" if grouped else "h2"
    for r in data["rows"]:
        if "group" in r:
            rows.append(f'''        <li class="ideas-group" id="{esc(r["id"])}">
          <h2 class="ideas-group-title">{esc(r["group"])}</h2>
          <p class="ideas-group-desc">{esc(r["desc"])}</p>{carousel_block(r.get("carousel"))}
        </li>''')
            continue
        parts = [f'<span class="micro-label">{esc(r["label"])}</span>']
        wide_parts = []
        parts += [f'<p class="expertise-summary">{esc(t)}</p>' for t in r.get("body", [])]
        for im in r.get("images") or ([r["image"]] if r.get("image") else []):
            srcset = ", ".join(f'assets/img/{im["base"]}-{w}.jpg {w}w' for w in im["sizes"])
            cls = "row-figure wide expertise-content" if im.get("wide") else ("row-figure fw" if im.get("fw") else "row-figure")
            cap = f'<figcaption class="micro-label">{esc(im["caption"])}</figcaption>' if im.get("caption") else ""
            (wide_parts if im.get("wide") else parts).append(f'<figure class="{cls}"><img src="assets/img/{im["base"]}-{im["sizes"][0]}.jpg" srcset="{srcset}" '
                         f'sizes="{"(max-width: 1000px) 100vw, 960px" if im.get("wide") else ("(max-width: 760px) 90vw, 460px" if im.get("fw") else "240px")}" alt="{esc(im["alt"])}" loading="lazy" decoding="async">{cap}</figure>')
        wide_parts.append(viewers_block(r.get("viewers", []), ""))
        if r.get("latest_substack"):
            # Filled in the visitor's browser from the Substack feed, through the izv-relay Worker (see relay/)
            wide_parts.append('<div class="latest-wrap expertise-content" data-latest-feed hidden></div>')
        if r.get("flipcards"):
            cards = "".join(
                f'<button type="button" class="flip" aria-pressed="false" aria-label="{esc(c["family"])} card. Turn over">'
                f'<span class="flip-inner"><img class="flip-face flip-front" src="assets/img/storyfront-{c["name"]}-front-560.jpg" alt="{esc(c["family"])} card, front" loading="lazy" decoding="async">'
                f'<img class="flip-face flip-back" src="assets/img/storyfront-{c["name"]}-back-560.jpg" alt="{esc(c["family"])} card, back" loading="lazy" decoding="async"></span></button>'
                for c in r["flipcards"])
            note = f'<p class="flip-note micro-label">{esc(r["flip_note"])}</p>' if r.get("flip_note") else ""
            parts.append(f'<div class="flip-grid">{cards}</div>{note}')
        if r.get("block"):
            html = (T / "partials" / f'{r["block"]}.html').read_text()
            if r["block"] == "aaa":
                wide_parts.append(f'<div class="aaa-wrap expertise-content">{html}</div>')
            elif r["block"] == "ee_slider":
                wide_parts.append(f'<div class="ee-wrap expertise-content">{html}</div>')
            else:
                parts.append(html)
        if r.get("papers"):
            ps = "".join(
                f'<li class="episode"><a href="{esc(p["url"])}" rel="noopener" class="episode-title">{esc(p["title"])}</a>'
                f'<span class="episode-meta">{esc(p["meta"])}</span></li>'
                for p in r["papers"])
            parts.append(f'<ul class="episode-list paper-list">{ps}</ul>')
        if r.get("episodes"):
            eps = "".join(
                f'<li class="episode"><a href="{esc(e["url"])}" rel="noopener" class="episode-title">{esc(e["title"])}</a>'
                f'<span class="episode-meta">{esc(e["show"])} · {esc(e["host"])}</span></li>'
                for e in r["episodes"])
            wide_parts.append(f'<ul class="episode-list expertise-content">{eps}</ul>')
        if r.get("pyramid"):
            n = len(r["pyramid"])
            items = "".join(
                f'<li style="--w:{40 + 60 * k / (n - 1):.1f}%"><span class="pyr-level">{esc(lv)}</span><span class="pyr-group">{esc(g)}</span></li>'
                for k, (lv, g) in enumerate(r["pyramid"]))
            parts.append(f'<ol class="pyramid" reversed aria-label="{esc(r["title"])}, from first contact at the bottom to belonging at the top">{items}</ol>')
        if r.get("links"):
            ls = "".join(
                f'<a href="{esc(u)}"' + (' rel="noopener"' if u.startswith("http") else "") + f'>{esc(t)}</a>'
                for t, u in r["links"])
            parts.append(f'<div class="expertise-evidence">{ls}</div>')
        rid = f' id="{esc(r["id"])}"' if r.get("id") else ""
        rows.append(f'''        <li class="expertise-row"{rid}>
          <span class="expertise-rule" aria-hidden="true"></span>
          <{hl} class="expertise-title expertise-content">{esc(r["title"])}</{hl}>
          <div class="expertise-summary-wrap expertise-content">
            {"".join(parts)}
          </div>
          {"".join(wide_parts)}
        </li>''')
    f = data.get("frame")
    frame_block = ""
    if f:
        fb = frame_body({"image": f["image"], "caption": f["caption"], "frame": f["caption"]}, prefix="")
        frame_block = fill((T / "partials" / "section-frame.html").read_text(),
            top_left=esc(f["top_left"]), top_right=esc(f["top_right"]), bottom_left=esc(f["bottom_left"]),
            bottom_right=esc(f["bottom_right"]), frame_body=fb)
    body = fill((T / "section-page.html").read_text(),
        title_lines=title_lines(data["title_lines"]), role_title=esc(data["role_title"]), role_desc=esc(data["role_desc"]),
        frame_block=frame_block, nav_label=esc(data["nav"].title()), rows="\n".join(rows),
        hero_cta=(f'\n          <div class="hero-actions"><a href="#contact" class="text-cta">{esc(data["hero_cta"])}</a></div>' if data.get("hero_cta") else ""),
        jump_nav=(f'\n          <nav class="ideas-jump" aria-label="On this page">{jumps}</nav>' if jumps else ""),
        role_title_html=("" if jumps else f'\n            <span class="hero-role-title">{esc(data["role_title"])}</span>'))
    return page(
        dict(title=esc(data["title"]), description=esc(data["description"]), og_type="website", root="", home="index.html"),
        body,
        dict(contact_items=contact_items(site), email=esc(site["email"]), work_map=(T / "partials" / "work-map.svg").read_text(), work_items=work_items(studies, "work/"), year=site["year"], root=""),
    )


def section_links(links):
    if not links:
        return ""
    ls = "".join(f'<a href="{esc(u)}">{esc(label)}</a>' for label, u in links)
    return f'<div class="expertise-evidence">{ls}</div>'


def render_case(site, studies, i):
    s = studies[i]
    n = len(studies)
    prev_s, next_s = studies[(i - 1) % n], studies[(i + 1) % n]
    meta = []
    for label, value, todo in s["meta"]:
        note = f'<span class="placeholder-caption">To confirm: {esc(todo)}</span>' if todo else ""
        meta.append(
            f'            <li><span class="footer-col-label">{esc(label)}</span>'
            f'<p class="footer-name-value"><strong>{esc(value)}</strong></p>{note}</li>'
        )
    secs = []
    for sec in s["sections"]:
        paras = "".join(f'<p class="expertise-summary">{esc(p)}</p>' for p in sec["body"])
        wide_fig = ""
        if sec.get("image"):
            fig, is_wide = row_figure(sec["image"], "../")
            if is_wide: wide_fig = fig
            else: paras += fig
        wide_fig += viewers_block(sec.get("viewers", []), "../")
        sid = f' id="{esc(sec["id"])}"' if sec.get("id") else ""
        secs.append(f'''        <li class="expertise-row"{sid}>
          <span class="expertise-rule" aria-hidden="true"></span>
          <h2 class="expertise-title expertise-content">{esc(sec["title"])}</h2>
          <div class="expertise-summary-wrap expertise-content">
            <span class="micro-label evidence-tag">Evidence: <b>{esc(sec["tag"])}</b></span>
            {paras}
            {pending_box(sec.get("pending", []))}
            {section_links(sec.get("links", []))}
          </div>
          {wide_fig}
        </li>''')
    body = fill(
        (T / "case-study.html").read_text(),
        index=i + 1, total=n,
        title_lines=title_lines(s["title_lines"]),
        discipline=esc(s["discipline"]), summary=esc(s["summary"]),
        meta_items="\n".join(meta), frame=esc(s["frame"]), place=esc(s["place"]),
        frame_body=frame_body(s), frame_status=esc(s.get("frame_status") or (s["image"]["label"] if s.get("image") else "Pending authorization")),
        sections="\n".join(secs),
        prev_href=f'{prev_s["slug"]}.html', prev_place=esc(prev_s["district"]),
        next_href=f'{next_s["slug"]}.html', next_place=esc(next_s["district"]),
    )
    return page(
        dict(title=esc(f'{s["district"]} | Jaime Izurieta'),
             description=esc(s["summary"]), og_type="article", root="../", home="../index.html"),
        body,
        dict(contact_items=contact_items(site), email=esc(site["email"]), work_map=(T / "partials" / "work-map.svg").read_text(), work_items=work_items(studies, ""), year=site["year"], root="../"),
    )


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                self.refs.append(a[k])


def check_links(out):
    pages, errors = {}, []
    for f in out.rglob("*.html"):
        p = Links(); p.feed(f.read_text()); pages[f.resolve()] = p
    for f, p in pages.items():
        for r in p.refs:
            if re.match(r"^(https?:|mailto:|tel:)", r):
                continue
            path, _, frag = r.partition("#")
            path = path.partition("?")[0]
            if path.startswith("/"):
                target = (out / path.lstrip("/")).resolve()
                target = target / "index.html" if target.is_dir() else target
            else:
                target = (f.parent / path).resolve() if path else f
            if not target.exists():
                errors.append(f"{f.relative_to(out.resolve())}: missing {r}")
            elif frag and target.suffix == ".html" and frag not in pages[target].ids:
                errors.append(f"{f.relative_to(out.resolve())}: missing anchor {r}")
    return errors


def main():
    global LATEST
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", action="store_true")
    ap.add_argument("--out", default="dist")
    args = ap.parse_args()

    site = json.loads((C / "site.json").read_text())
    studies = json.loads((C / "case-studies.json").read_text())["studies"]
    out = ROOT / args.out
    if out.exists():
        shutil.rmtree(out)
    (out / "work").mkdir(parents=True)
    shutil.copytree(SRC / "assets", out / "assets")
    for extra in ("CNAME",):
        if (SRC / extra).exists():
            shutil.copy(SRC / extra, out / extra)
    (out / ".nojekyll").write_text("")

    (out / "index.html").write_text(seo(render_home(site, studies), ""))
    for i, s in enumerate(studies):
        (out / "work" / f'{s["slug"]}.html').write_text(seo(render_case(site, studies, i), f'work/{s["slug"]}.html'))
    # Ideas: systems, frameworks, writing and conversations on one page
    sy = json.loads((C / "systems.json").read_text())
    fw = json.loads((C / "frameworks.json").read_text())
    ideas = json.loads((C / "ideas.json").read_text())
    writing = [r for r in ideas["rows"] if r.get("id") != "conversations"]
    convo = [r for r in ideas["rows"] if r.get("id") == "conversations"]
    for r in convo:
        r.pop("id")
    ideas["rows"] = ([dict(group="Systems", id="systems", desc=sy["role_desc"], carousel=[r for r in sy["rows"] if r.get("card")])] + sy["rows"]
        + [dict(group="Frameworks", id="frameworks", desc=fw["role_desc"])] + fw["rows"]
        + [dict(group="Writing", id="writing", desc="Books, essays, papers and reports, written to work out what the field work is telling me.")] + writing
        + [dict(group="Conversations", id="conversations", desc="Podcast hosts who work on towns, buildings and local business have asked me onto their shows.")] + convo)
    (out / "ideas.html").write_text(seo(render_section(site, studies, ideas), "ideas.html"))
    for old, anchor in (("frameworks", "systems"), ("writing", "writing")):
        (out / f"{old}.html").write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Ideas | Jaime Izurieta</title>'
            f'<link rel="canonical" href="https://izurietavarea.com/ideas.html"><meta http-equiv="refresh" content="0; url=ideas.html#{anchor}">'
            f'</head><body><a href="ideas.html#{anchor}">This page moved to Ideas.</a></body></html>')

    (out / "404.html").write_text(page(
        dict(title="Page not found | Jaime Izurieta", description="This page does not exist.", og_type="website", root="/", home="/index.html"),
        (T / "404.html").read_text(),
        dict(contact_items=contact_items(site), email=esc(site["email"]), work_map=(T / "partials" / "work-map.svg").read_text(),
             work_items=work_items(studies, "/work/"), year=site["year"], root="/")))

    errors = check_links(out)
    for e in errors:
        print("LINK ERROR", e)

    flagged = []
    for f in sorted(out.rglob("*.html")):
        t = f.read_text()
        for word in ("Placeholder", "Pending verification", "pending verification", "To confirm"):
            c = t.count(word)
            if c:
                flagged.append(f"{f.relative_to(out)}: {c} x '{word}'")
    print(f"Built {len(list(out.rglob('*.html')))} pages into {out.relative_to(ROOT)}/")
    if flagged:
        print("Unresolved placeholders (fine for preview, blocked for release):")
        for x in flagged:
            print("  ", x)
    if errors or (args.release and flagged):
        sys.exit("Release blocked." if args.release else "Build has link errors.")


if __name__ == "__main__":
    main()
