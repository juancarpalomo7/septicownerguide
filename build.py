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
    im = Image.new("RGB", (W, H), "#f7f4ec")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline="#e2dac6", width=4)
    d.rounded_rectangle([60, 60, 132, 132], radius=16, fill="#2f5d50")
    d.text((96, 96), "SO", font=font(FONT_B, 32), fill="#ffffff", anchor="mm")
    d.text((150, 74), site["name"], font=font(FONT_B, 40), fill="#1b2421")
    title = p.get("og_title") or p["h1"]
    size = 64 if len(title) < 30 else 54
    d.text((60, 190), title, font=font(FONT_B, size), fill="#2f5d50")
    y = 300
    for line in p.get("og_lines", [])[:3]:
        d.rounded_rectangle([60, y + 6, 74, y + 20], radius=4, fill="#b07a2a")
        d.text((92, y - 8), line, font=font(FONT_B, 38), fill="#1b2421")
        y += 70
    d.text((60, 572), f"Sourced cost data · Updated {site['updated']}", font=font(FONT_R, 26), fill="#56605c")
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


def validate(p, body):
    errs = []
    if p["type"] == "guide":
        if not 30 <= len(p["title"]) <= 62: errs.append(f"title length {len(p['title'])}")
        if not 120 <= len(p["description"]) <= 160: errs.append(f"description length {len(p['description'])}")
        if "<h1" in body: errs.append("body must not contain h1")
        if not p.get("sources"): errs.append("needs sources")
    if errs:
        print(p["key"], "->", "; ".join(errs)); sys.exit(1)


def main():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    shutil.copytree(os.path.join(ROOT, "static"), DIST)
    by_key = {p["key"]: p for p in pages}
    for p in pages:
        p["url"] = "/" if p["key"] == "home" else f"/{p['slug']}/"
    guides = [p for p in pages if p["type"] == "guide" and p["key"] != "home"]
    common = dict(site=site, v=V, guides=guides)
    sitemap = []
    for p in pages:
        body = open(os.path.join(ROOT, "content", f"{p['key']}.html"), encoding="utf-8").read()
        validate(p, body)
        related = [by_key[k] for k in p.get("related", [])]
        schema = []
        if p["type"] == "guide":
            og_image(p)
            schema.append({"@context": "https://schema.org", "@type": "Article", "headline": p["h1"],
                           "description": p["description"], "dateModified": TODAY, "datePublished": "2026-12-11",
                           "image": site["domain"] + f"/img/{p['key']}.png", "mainEntityOfPage": site["domain"] + p["url"],
                           "author": {"@type": "Organization", "name": site["name"], "url": site["domain"] + "/about/"},
                           "publisher": {"@type": "Organization", "name": site["name"], "logo": {"@type": "ImageObject", "url": site["domain"] + "/favicon.svg"}}})
            if p.get("faqs"):
                schema.append({"@context": "https://schema.org", "@type": "FAQPage",
                               "mainEntity": [{"@type": "Question", "name": f["q"],
                                               "acceptedAnswer": {"@type": "Answer", "text": strip_tags(f["a"])}} for f in p["faqs"]]})
        if p["key"] == "home":
            schema.append({"@context": "https://schema.org", "@type": "WebSite", "name": site["name"], "url": site["domain"] + "/"})
            schema.append({"@context": "https://schema.org", "@type": "Organization", "name": site["name"], "url": site["domain"] + "/",
                           "logo": site["domain"] + "/favicon.svg", "email": site["contact_email"]})
        else:
            schema.append(crumbs([("Home", "/"), (p.get("crumb") or p["h1"], p["url"])]))
        tpl = env.get_template("home.html" if p["key"] == "home" else ("guide.html" if p["type"] == "guide" else "legal.html"))
        html = tpl.render(**common, p=p, body=body, related=related, schema=schema, path=p["url"],
                          title=p["title"], description=p["description"],
                          og_image=f"/img/{p['key']}.png" if p["type"] == "guide" else "/img/home.png")
        write(p["url"], html)
        sitemap.append((p["url"], p.get("priority", "0.8" if p["type"] == "guide" else "0.3")))
    # 404
    write("/404.html", env.get_template("legal.html").render(**common, p={"h1": "Page not found", "key": "404"},
          body='<p>That page does not exist. Try the <a href="/">home page</a> or one of the guides below.</p>',
          related=guides[:6], schema=[], path="/404.html", title="Page not found | " + site["name"],
          description="Page not found.", og_image="/img/home.png", noindex=True))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, pr in sitemap:
        xml.append(f"<url><loc>{site['domain']}{u}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>")
    xml.append("</urlset>")
    write("/sitemap.xml", "\n".join(xml))
    robots = ["User-agent: *", "Allow: /", ""] + sum([[f"User-agent: {b}", "Allow: /", ""] for b in AI_BOTS], []) + [f"Sitemap: {site['domain']}/sitemap.xml"]
    write("/robots.txt", "\n".join(robots) + "\n")
    llms = [f"# {site['name']}", "", f"> {site['tagline']}. Cost ranges are compiled from published national cost surveys and state rules, with sources on every page.", "", "## Guides"]
    llms += [f"- [{p['h1']}]({site['domain']}{p['url']}): {p['description']}" for p in guides]
    write("/llms.txt", "\n".join(llms) + "\n")
    if site.get("adsense_client"):
        write("/ads.txt", f"google.com, {site['adsense_client'].replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
    print(f"Built {len(pages)} pages -> dist/")


if __name__ == "__main__":
    main()
