# septicownerguide.com

Static site: `python3 build.py` writes `dist/` (committed; Cloudflare Pages deploys `dist` on push to main).

- `site.json` – name, domain, AdSense / GA4 ids
- `tools/make_pages.py` – page registry (titles, quick answers, FAQs, sources) → `pages.json`
- `content/<key>.html` – page bodies
- `templates/` – Jinja2 templates; `templates/calcs/` calculator widgets
- `static/calc.js` – calculator logic (data and assumptions documented inline)
