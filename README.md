# Jaime Izurieta, personal site

Static site for GitHub Pages. No framework, no dependencies, no analytics, no third-party forms. Python 3 standard library only.

## Layout

```
content/
  site.json            contact details, page metadata, expertise rows (+ which case studies support each)
  case-studies.json    all case-study copy, one object per study
templates/             HTML shells: _head, _footer, home, case-study
src/assets/            site.css (design system) and site.js (motion + arrow controls)
internal/              evidence register and fees. Git-ignored: never commit it to a public repo
build.py               renders dist/ and checks links and placeholders
dist/                  build output (the only folder that gets deployed)
```

## Local development

```
python3 build.py                     # preview build into dist/
python3 -m http.server -d dist 8000  # open http://localhost:8000
```

The build fails on any broken internal link or missing anchor.

## Editing content

- **Case studies:** edit `content/case-studies.json`. Each section has `title`, `tag` (Documented, Reported, Observed, Inferred, Proposed or Pending), `body` (paragraphs) and optional `pending` (items still to verify). Pending items render as gray "Pending verification" boxes in preview builds.
- **Add a case study:** add an object to `studies`; the home grid, footer and previous/next links update themselves. The home grid is designed for four.
- **Contact:** set `email` and `linkedin` in `content/site.json` once verified. Until then they show as pending.
- **Expertise:** edit `expertise` in `site.json`; `work` lists the slugs of supporting case studies.
- Copy rules: American English, sentence case, no em-dashes, first person, no outcomes beyond what the evidence register supports.

## Images

There are no images yet. Every image slot is a labeled placeholder frame. To add authorized material:

1. Put originals in `src/assets/img/` (JPEG or WebP; 2400 px wide max). Produce a 1200 px version too.
2. Replace the frame's `.frame-center-note` with `<img src="..." srcset="... 1200w, ... 2400w" sizes="100vw" alt="what it shows and why it matters" loading="lazy">`, styled `width:100%;height:100%;object-fit:cover` inside `.full-bleed-frame`.
3. Label proposed designs as proposals in the caption. Record source and permission in `internal/evidence-register.md`.

## Release

```
python3 build.py --release
```

Refuses to build while any placeholder, pending item or unverified contact remains. Before the first public deploy, also add `og:image` and a canonical URL in `templates/_head.html` once the domain is chosen.

## Deploy (only after Jaime's explicit approval)

Push the repository and publish `dist/` with GitHub Pages (a GitHub Actions workflow that runs `python3 build.py --release` and uploads `dist/`, or a `gh-pages` branch). For a custom domain, add a `CNAME` file to `dist/` via `src/` and a DNS CNAME record. Do not reuse the storefrontmastery.com subdomains without deciding that deliberately.

## Design source

Visual direction from a Juice generation, ported 1:1 (see the header comment in `src/assets/site.css`). Section 1 of the stylesheet is that system unchanged; section 2 adds only case-page and accessibility rules built from its values. Typography: Inter 300/400 from Google Fonts. Palette: near-black ground `#121111`, ink `#f5f5f5`, two greys, one copper accent `#d7a582` used only for focus, hover and evidence tags.
