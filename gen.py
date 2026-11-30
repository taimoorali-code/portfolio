import re, json, html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from cases import CASES
ROOT = "/home/claude/portfolio/public_html"
SITE = "https://taimoorproject.site"
TODAY = "2026-11-30"
e = lambda s: html.escape(s, quote=False)
ea = lambda s: html.escape(s, quote=True)

tpl = open(f"{ROOT}/results/ink/index.html", encoding="utf-8").read()
head_end = tpl.index("</head>")
main_s, main_e = tpl.index('<main id="main">'), tpl.index("</main>") + len("</main>")
author = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', tpl).group(1))[0]["author"]

def page(c):
    url = f"{SITE}/results/{c['slug']}/"
    t = tpl
    t = re.sub(r"<title>.*?</title>", f"<title>{e(c['title'])}</title>", t, 1)
    for prop in ["og:title", "twitter:title"]:
        t = re.sub(rf'(<meta (?:property|name)="{prop}" content=")[^"]*', lambda m: m.group(1) + ea(c['title']), t, 1)
    for prop in ['name="description"', 'property="og:description"', 'name="twitter:description"']:
        t = re.sub(rf'(<meta {prop} content=")[^"]*', lambda m: m.group(1) + ea(c['meta']), t, 1)
    t = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, t, 1)
    t = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, t, 1)
    schema = [{"@context": "https://schema.org", "@type": "Article", "headline": c["h1"], "name": c["title"],
               "author": author, "publisher": {"@type": "Person", "name": "Taimoor Ali", "url": SITE + "/"},
               "datePublished": TODAY, "dateModified": TODAY, "url": url, "mainEntityOfPage": url,
               "description": c["meta"], "keywords": ", ".join(c["tags"] + [x for x in c["integrations"]]),
               "about": [{"@type": "Thing", "name": x} for x in c["tags"]]},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                  {"@type": "ListItem", "position": 2, "name": "Results", "item": SITE + "/results/"},
                  {"@type": "ListItem", "position": 3, "name": c["brand"], "item": url}]}]
    t = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False) + "</script>", t, 1)
    cells = "".join(f'\n      <div class="cell"><div class="ck">{e(k)}</div><div class="cv">{e(v)}</div></div>' for k, v in c["snapshot"])
    arch = "".join(f"<p>{e(p)}</p>" for p in c["architecture"])
    ints = "".join(f'<div class="sys-item"><span style="color:var(--accent)">▸</span>{e(x)}</div>' for x in c["integrations"])
    rel = "".join(f'<a href="{h}">{e(l)}</a>' for h, l in c["related"])
    main = f'''<main id="main"><section class="page-hero"><div class="wrap measure reveal">
    <div class="breadcrumb"><a href="/">Home</a> / <a href="/results/">Results</a> / {e(c['brand'])}</div>
    <p class="eyebrow">{e(c['brand'])} · Case study</p>
    <h1 class="h1">{e(c['h1'])}</h1>
  </div></section><section class="section--tight"><div class="wrap reveal">
    <div class="snapshot">{cells}
    </div>
  </div></section><section class="section section--tight" style="padding-top:0"><div class="wrap colset">
    <div class="prose reveal">
      <h2>Context</h2><p>{e(c['context'])}</p>
      <h2>The problem</h2><p>{e(c['problem'])}</p>
      <h2>The operational bottleneck</h2><p>{e(c['bottleneck'])}</p>
      <h2>Solution architecture</h2>{arch}
      <h2>Technical challenge</h2><p>{e(c['challenges'])}</p>
      <h2>Results</h2>
      <div class="case-result"><div class="ck">Outcome</div><p>{e(c['results'])}</p></div>
      <h2>Business impact</h2><p>{e(c['impact'])}</p>
    </div>
    <aside class="reveal"><div class="sidecard">
      <h4>Integrations involved</h4>{ints}
      <a class="btn btn--primary" href="/book/">Book a Call <span class="arw">→</span></a>
    </div></aside>
  </div></section><section class="section section--surface"><div class="wrap measure reveal"><p class="eyebrow">Keep exploring</p><h2 class="h2" style="margin:.7rem 0 0">Facing a similar problem?</h2><div class="related">{rel}</div></div></section><section class="section section--dark">
  <div class="wrap cta-band reveal">
    <p class="eyebrow">Let's talk</p>
    <h2 class="h2">Have a problem like {e(c['brand'])}'s?</h2>
    <p class="lead">Book a call. In one conversation we'll find where your back office is leaking time and money, and exactly what it takes to fix it.</p>
    <a class="btn btn--ondark btn--lg" href="/book/">Book a Call <span class="arw">→</span></a>
    <p class="cta-micro">30 minutes. No pitch, no hard sell. You'll leave with clarity either way.</p>
  </div>
</section>
</main>'''
    s, en = t.index('<main id="main">'), t.index("</main>") + len("</main>")
    t = t[:s] + main + t[en:]
    os.makedirs(f"{ROOT}/results/{c['slug']}", exist_ok=True)
    open(f"{ROOT}/results/{c['slug']}/index.html", "w", encoding="utf-8").write(t)

for c in CASES:
    page(c)

# results index: new cards first, then existing
ri = f"{ROOT}/results/index.html"
t = open(ri, encoding="utf-8").read()
new = "".join(f'''<a class="res-card reveal" href="/results/{c['slug']}/">
        <span class="res-brand">{e(c['brand'])}</span>
        <h3>{e(c['h1'])}</h3>
        <p>{e(c['snapshot'][2][1])}</p>
        <span class="textlink" style="margin-top:1rem">Read the case study <span class="arw">→</span></span></a>''' for c in CASES)
marker = '<div class="results-grid" style="margin-top:0">'
assert marker in t and "summit-outdoors" not in t
t = t.replace(marker, marker + new, 1)
# put WhisperSheet + INK first (they have numbers), new ones, then Neesh
cards = re.findall(r'<a class="res-card reveal" href="[^"]*">.*?</a>', t[t.index(marker):], re.S)
order = lambda h: (0 if "whispersheet" in h else 1 if "/ink/" in h else 3 if "neesh" in h else 2)
grid_s = t.index(marker) + len(marker)
grid_e = t.index("</div></div></section>", grid_s)
t = t[:grid_s] + "".join(sorted(cards, key=order)) + t[grid_e:]
items = [("WhisperSheet", "/results/whispersheet/"), ("INK", "/results/ink/")] + [(c["brand"], f"/results/{c['slug']}/") for c in CASES] + [("Neesh", "/results/neesh/")]
itemlist = {"@context": "https://schema.org", "@type": "ItemList", "name": "Shopify operations and integration case studies by Taimoor Ali",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "url": SITE + u} for i, (n, u) in enumerate(items)]}
m = re.search(r'<script type="application/ld\+json">(.*?)</script>', t)
data = json.loads(m.group(1))
data = data if isinstance(data, list) else [data]
data = [d for d in data if d.get("@type") != "ItemList"] + [itemlist]
t = t[:m.start(1)] + json.dumps(data, ensure_ascii=False) + t[m.end(1):]
open(ri, "w", encoding="utf-8").write(t)

# homepage: WhisperSheet, INK + 4 new
hp = f"{ROOT}/index.html"
t = open(hp, encoding="utf-8").read()
s = t.index('<div class="results-grid">', t.index('id="results"'))
en = t.index('<div class="mt-sm"><a class="textlink" href="/results/">', s)
block = t[s:en]
keep = re.findall(r'\s*<a class="res-card reveal" href="/results/(?:whispersheet|ink)/">.*?</a>', block, re.S)
feat = [c for c in CASES if c["slug"].split("-")[0] in ("velora", "summit", "northlane", "meridian")]
newc = "".join(f'''
      <a class="res-card reveal" href="/results/{c['slug']}/">
        <span class="res-brand">{e(c['brand'])}</span>
        <h3>{e(c['h1'])}</h3>
        <p>{e(c['card'])}</p>
        <div class="res-tags">{''.join(f'<span>{e(x)}</span>' for x in c['tags'])}</div>
        <span class="textlink">Read the case study <span class="arw">→</span></span>
      </a>''' for c in feat)
t = t[:s] + '<div class="results-grid">' + "".join(keep) + newc + "\n    </div>\n    " + t[en:]
open(hp, "w", encoding="utf-8").write(t)

# proof links
PROOF = {"services/erp-integrations/index.html": ("/results/velora-beauty-shopify-b2b-odoo-customer-matching/", "Proof: Velora Beauty, Shopify B2B and Odoo customer matching"),
         "services/shopify-apps/index.html": ("/results/summit-outdoors-react-admin-netsuite/", "Proof: Summit Outdoors, custom React admin across 50+ pages")}
for f, (h, l) in PROOF.items():
    p = f"{ROOT}/{f}"; t = open(p, encoding="utf-8").read()
    t, n = re.subn(r'(<a class="textlink proof-link" href=")[^"]*(">)Proof:[^<]*', lambda m: m.group(1) + h + m.group(2) + l + " ", t, 1)
    assert n == 1, f
    open(p, "w", encoding="utf-8").write(t)

# sitemap
sm = f"{ROOT}/sitemap.xml"; t = open(sm, encoding="utf-8").read()
for u in ["/", "/results/"] + [f"/results/{c['slug']}/" for c in CASES] + ["/results/whispersheet/", "/results/ink/", "/services/erp-integrations/", "/services/shopify-apps/"]:
    loc = f"<loc>{SITE}{u}</loc>"
    if loc in t:
        t = re.sub(re.escape(loc) + r"<lastmod>[^<]*</lastmod>", loc + f"<lastmod>{TODAY}</lastmod>", t)
    else:
        t = t.replace("</urlset>", f"<url>{loc}<lastmod>{TODAY}</lastmod></url></urlset>")
open(sm, "w", encoding="utf-8").write(t)
print("ok")
