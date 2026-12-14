#!/usr/bin/env python3
"""Static site generator for septicownerguide.com.

Usage:  python3 build.py   -> writes the site to ./dist
- site.json            name, domain, AdSense / GA4 ids
- pages.json           one entry per page (meta, quick answer, FAQ, sources, related)
- content/<key>.html   the body of each page
- templates/calcs/     calculator widgets (logic in static/calc.js)
"""
import json, os, shutil, sys, time, re
from datetime import date
from jinja2 import Environment, FileSystemLoader, select_autoescape
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
site = json.load(open(os.path.join(ROOT, "site.json")))
pages = json.load(open(os.path.join(ROOT, "pages.json")))
env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "templates")), autoescape=select_autoescape(["html"]))
env.filters["capitalize_first"] = lambda s: s[:1].upper() + s[1:] if s else s
V = str(int(time.time()))
TODAY = date.today().isoformat()
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
           "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "CCBot"]


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def og_image(p):
    W, H = 1200, 630
    import numpy as np
    xx, yy = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H))
    grad = Image.fromarray((np.clip(xx * 0.7 + yy * 0.3, 0, 1) * 255).astype("uint8"), "L")
    top = Image.new("RGB", (W, H), "#13806c")
    im = Image.composite(top, Image.new("RGB", (W, H), "#082f2a"), grad)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 56, 128, 124], radius=16, fill="#f2a93b")
    d.text((94, 90), "SO", font=font(FONT_B, 30), fill="#2b1d05", anchor="mm")
    d.text((146, 70), site["name"], font=font(FONT_B, 38), fill="#ffffff")
    title = p.get("og_title") or p["h1"]
    size = 66 if len(title) < 26 else (56 if len(title) < 34 else 48)
    d.text((60, 190), title, font=font(FONT_B, size), fill="#ffffff")
    y = 310
    for line in p.get("og_lines", [])[:3]:
        d.rounded_rectangle([60, y + 8, 76, y + 24], radius=4, fill="#f2a93b")
        d.text((96, y - 6), line, font=font(FONT_B, 38), fill="#e4f1ed")
        y += 70
    d.text((60, 568), f"Sourced data · Updated {p.get('updated_human', site['updated'])}", font=font(FONT_R, 26), fill="#a9d3c7")
    os.makedirs(os.path.join(DIST, "img"), exist_ok=True)
    im.save(os.path.join(DIST, "img", f"{p['key']}.png"))


def write(path, html):
    out = os.path.join(DIST, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(DIST, path.strip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(html)


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": site["domain"] + p}
                                for i, (n, p) in enumerate(items)]}


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


OFFICIAL_HOSTS = ("law.cornell.edu",)
def is_official(url):
    host = re.sub(r"^https?://", "", url).split("/")[0].lower()
    return host.endswith(".gov") or host.endswith(".edu") or host.endswith(".us") or ".gov." in host or host in OFFICIAL_HOSTS


def human(d):
    y, m, dd = d.split("-")
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    return f"{months[int(m) - 1]} {int(dd)}, {y}"


SIZE_RULES = [("typical", "Typical rule (state not listed)"), ("AZ", "Arizona"), ("CA", "California"), ("CO", "Colorado"), ("FL", "Florida"),
              ("GA", "Georgia"), ("IL", "Illinois"), ("MD", "Maryland"), ("MN", "Minnesota"), ("MS", "Mississippi"), ("NE", "Nebraska"),
              ("NV", "Nevada"), ("NH", "New Hampshire"), ("NY", "New York"), ("NC", "North Carolina"), ("OH", "Ohio"), ("PA", "Pennsylvania"),
              ("SC", "South Carolina"), ("SD", "South Dakota"), ("TN", "Tennessee"), ("TX", "Texas"), ("VA", "Virginia"), ("WA", "Washington")]
CALC_TITLES = {"install": "Septic system cost calculator", "size": "Septic tank size calculator", "dfsize": "Drain field size calculator",
               "frequency": "Pumping frequency calculator", "pumping": "Pumping cost calculator", "inspection": "Inspection cost calculator",
               "drainfield": "Drain field cost calculator", "perc": "Perc test cost calculator", "alt": "Aerobic & mound cost calculator", "tanksizes": "Septic tank volume calculator"}


def validate(p, body):
    errs = []
    if p["type"] in ("guide", "state", "hub", "home"):
        if not 30 <= len(p["title"]) <= 62: errs.append(f"title length {len(p['title'])}")
        if not 120 <= len(p["description"]) <= 160: errs.append(f"description length {len(p['description'])}")
        if "<h1" in body: errs.append("body must not contain h1")
        if not p.get("sources") and p["type"] in ("guide", "state"): errs.append("needs sources")
    if errs:
        print(p["key"], "->", "; ".join(errs)); sys.exit(1)


def main():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    shutil.copytree(os.path.join(ROOT, "static"), DIST)
    sys.path.insert(0, os.path.join(ROOT, "data"))
    import states as SD
    by_key = {p["key"]: p for p in pages}
    for p in pages:
        p["url"] = "/" if p["key"] == "home" else f"/{p['slug']}/"
        p["updated_human"] = human(p["updated"])
        for x in p.get("sources", []):
            x["official"] = is_official(x["url"])
    guides = [p for p in pages if p["type"] == "guide"]
    state_pages = [p for p in pages if p["type"] == "state"]
    ICONS = {"install": "$", "size": "gal", "dfsize": "ft²", "frequency": "yrs", "pumping": "$", "inspection": "✓", "drainfield": "$", "perc": "min", "alt": "$", "tanksizes": "ft³"}
    calc_pages = [dict(p, calc_title=CALC_TITLES[p["key"]], icon=ICONS[p["key"]]) for p in pages if p["key"] in CALC_TITLES]
    order = list(CALC_TITLES)
    calc_pages.sort(key=lambda c: order.index(c["key"]))
    by_code = {p["state_code"]: p for p in state_pages}
    MIN3_RULE = {"AZ": "1,000 gal", "CA": "1,000 gal", "CO": "1,000 gal", "IL": "1,000 gal", "MD": "1,000 gal", "MN": "1,000 gal",
                 "MS": "900 gal", "NE": "1,000 gal", "NV": "1,000 gal", "NH": "1,250 gal", "SD": "1,000 gal"}
    all_states = []
    for code, (name, agency, phone) in sorted(SD.AGENCIES.items(), key=lambda kv: kv[1][0]):
        sp = by_code.get(code)
        all_states.append(dict(code=code, name=name, agency=agency, phone=phone, url=sp["url"] if sp else None, min3=(sp["st"]["min3"].split(" (")[0].replace("gallons", "gal") if sp else MIN3_RULE.get(code))))
    featured = [by_key[k] for k in ["install", "howitworks", "maintenance", "failure", "types", "buying", "drainfield", "alt", "replacement"] if k in by_key]
    common = dict(site=site, v=V, guides=guides, featured=featured, size_rules=SIZE_RULES, size_codes=[c for c, _ in SIZE_RULES], calc_pages=calc_pages,
                  all_states=all_states)
    sitemap = []
    org = {"@type": "Organization", "name": site["name"], "url": site["domain"] + "/"}
    author = ({"@type": "Person", "name": site["author"]["name"], "url": site["domain"] + "/about/#" + site["author"]["id"],
               "jobTitle": site["author"].get("role"), "sameAs": site["author"].get("sameAs", [])}
              if site.get("author") else dict(org, url=site["domain"] + "/about/"))
    for p in pages:
        path = os.path.join(ROOT, "content", f"{p['key']}.html")
        body = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
        validate(p, body)
        related = [by_key[k] for k in p.get("related", [])]
        schema = []
        if p["type"] in ("guide", "state", "hub", "home"):
            og_image(p)
        if p["type"] in ("guide", "state"):
            schema.append({"@context": "https://schema.org", "@type": "Article", "headline": p["h1"],
                           "description": p["description"], "datePublished": p["published"], "dateModified": p["updated"],
                           "image": site["domain"] + f"/img/{p['key']}.png", "mainEntityOfPage": site["domain"] + p["url"],
                           "author": author, "publisher": dict(org, logo={"@type": "ImageObject", "url": site["domain"] + "/img/logo-512.png"})})
        if p.get("faqs") and p["type"] != "home":
            schema.append({"@context": "https://schema.org", "@type": "FAQPage",
                           "mainEntity": [{"@type": "Question", "name": f["q"],
                                           "acceptedAnswer": {"@type": "Answer", "text": strip_tags(f["a"])}} for f in p["faqs"]]})
        if p["key"] == "home":
            schema.append({"@context": "https://schema.org", "@type": "WebSite", "name": site["name"], "url": site["domain"] + "/"})
            schema.append(dict({"@context": "https://schema.org"}, **org, logo=site["domain"] + "/img/logo-512.png", email=site["contact_email"]))
        else:
            trail = [("Home", "/")]
            if p["type"] == "state":
                trail.append(("Septic rules by state", "/states/"))
            elif p.get("section"):
                trail.append(tuple(p["section"]))
            trail.append((p.get("crumb") or p["h1"], p["url"]))
            schema.append(crumbs(trail))
        if p["key"] == "home":
            tpl = "home.html"
        else:
            tpl = {"guide": "guide.html", "state": "state.html", "hub": "hub.html"}.get(p["type"], "legal.html")
        extra = {}
        if p["type"] == "state":
            extra["st"] = p["st"]
            extra["other_states"] = [o for o in state_pages if o["key"] != p["key"]]
        html = env.get_template(tpl).render(**common, **extra, p=p, body=body, related=related, schema=schema, path=p["url"],
                          title=p["title"], description=p["description"], og_type="website" if p["key"] == "home" else "article",
                          og_image=f"/img/{p['key']}.png" if p["type"] in ("guide", "state", "hub", "home") else "/img/home.png")
        write(p["url"], html)
        sitemap.append((p["url"], p.get("priority", "0.8" if p["type"] == "guide" else "0.3"), p["updated"]))
    # 404
    write("/404.html", env.get_template("legal.html").render(**common, p={"h1": "Page not found", "key": "404"},
          body='<p>That page does not exist. Try the <a href="/">home page</a> or one of the guides below.</p>',
          related=guides[:6], schema=[], path="/404.html", title="Page not found | " + site["name"],
          description="Page not found.", og_image="/img/home.png", noindex=True))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, pr, lm in sitemap:
        xml.append(f"<url><loc>{site['domain']}{u}</loc><lastmod>{lm}</lastmod><priority>{pr}</priority></url>")
    xml.append("</urlset>")
    write("/sitemap.xml", "\n".join(xml))
    robots = ["User-agent: *", "Allow: /", ""] + sum([[f"User-agent: {b}", "Allow: /", ""] for b in AI_BOTS], []) + [f"Sitemap: {site['domain']}/sitemap.xml"]
    write("/robots.txt", "\n".join(robots) + "\n")
    llms = [f"# {site['name']}", "", f"> {site['tagline']}. Cost ranges are compiled from published national cost surveys and state rules, with sources on every page.", "", "## Guides"]
    llms += [f"- [{p['h1']}]({site['domain']}{p['url']}): {p['description']}" for p in guides]
    llms += ["", "## Septic rules by state"] + [f"- [{p['h1']}]({site['domain']}{p['url']}): {p['description']}" for p in state_pages]
    write("/llms.txt", "\n".join(llms) + "\n")
    if site.get("adsense_client"):
        write("/ads.txt", f"google.com, {site['adsense_client'].replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
    write("/_headers", "/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n/img/*\n  Cache-Control: public, max-age=604800\n/*.css\n  Cache-Control: public, max-age=31536000, immutable\n/*.js\n  Cache-Control: public, max-age=31536000, immutable\n")
    logo = Image.new("RGB", (512, 512), "#2f5d50"); dl = ImageDraw.Draw(logo)
    dl.text((256, 256), "SO", font=font(FONT_B, 220), fill="#ffffff", anchor="mm"); logo.save(os.path.join(DIST, "img", "logo-512.png"))
    print(f"Built {len(pages)} pages -> dist/")


if __name__ == "__main__":
    main()
