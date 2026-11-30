import re, json, html, glob, os
ROOT = "/home/claude/portfolio/public_html"
SITE = "https://taimoorproject.site"
TODAY = "2026-11-30"
e = lambda s: html.escape(s, quote=False)
PID = SITE + "/#person"
BID = SITE + "/#business"
SAME = ["https://www.linkedin.com/in/taimoor-ali-8694a52ba/", "https://github.com/taimoorali-code",
        "https://www.upwork.com/freelancers/~019281523908b93a20", "https://ecomkix.com/"]
PERSON = {"@type": "Person", "@id": PID, "name": "Taimoor Ali", "url": SITE + "/about/",
          "image": SITE + "/assets/images/avatar.png", "jobTitle": "Shopify Operations Engineer",
          "description": "Freelance Shopify operations and systems engineer who builds ERP and accounting integrations, inventory sync, custom Shopify admin apps and backend automation for DTC and B2B ecommerce brands.",
          "email": "mailto:taimooralideveloper@gmail.com",
          "address": {"@type": "PostalAddress", "addressLocality": "Bahawalpur", "addressRegion": "Punjab", "addressCountry": "PK"},
          "alumniOf": {"@type": "CollegeOrUniversity", "name": "The Islamia University of Bahawalpur"},
          "knowsLanguage": ["English", "Urdu"],
          "knowsAbout": ["Shopify", "Shopify Plus", "Shopify B2B", "Shopify Admin API", "Shopify metafields", "NetSuite integration", "Odoo integration",
                         "Cin7 integration", "QuickBooks integration", "Epicor integration", "Inventory synchronization", "Order and fulfillment automation",
                         "n8n automation", "Supabase", "React admin dashboards", "Ecommerce operations"],
          "sameAs": SAME}
PREF = {"@type": "Person", "@id": PID, "name": "Taimoor Ali", "url": SITE + "/about/"}

def walk(o):
    if isinstance(o, dict):
        if o.get("@type") == "Person" and o.get("name") == "Taimoor Ali":
            return dict(PREF)
        return {k: walk(v) for k, v in o.items()}
    if isinstance(o, list):
        return [walk(x) for x in o]
    return o

def get_ld(t):
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    d = json.loads(m.group(1))
    return m, (d if isinstance(d, list) else [d])

def set_ld(t, m, data):
    return t[:m.start(1)] + json.dumps(data, ensure_ascii=False) + t[m.end(1):]

def faq_html(qs):
    return '<div class="faq">' + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in qs) + "</div>"

def faq_ld(qs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]}

# 1. one entity id everywhere
for f in glob.glob(f"{ROOT}/**/index.html", recursive=True):
    if "/taimoorali/" in f: continue
    t = open(f, encoding="utf-8").read()
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    if not m: continue
    d = json.loads(m.group(1))
    t = set_ld(t, m, walk(d))
    open(f, "w", encoding="utf-8").write(t)

# 2. case study summaries, FAQs, cross links
CASE_FAQ = {
 "northlane-apparel-shopify-cin7-inventory-sync": [
  ("Why do Cin7 and Shopify inventory numbers stop matching?", "Usually because of SKU-level mapping. A variant coded slightly differently in one system looks like a different product to the sync, so it is skipped or duplicated without an error. A shared SKU map plus a regular reconciliation of counts in both systems fixes it."),
  ("Can buy planning be automated from Cin7 data?", "Yes, once the stock data is reliable. In this project the buy plan reads from the same reconciled data in Supabase, so reorder suggestions match the stock the rest of the business sees.")],
 "meridian-supply-shopify-netsuite-integration": [
  ("How do you connect Shopify to NetSuite?", "Through the Shopify Admin API and the NetSuite REST API, with a field mapping that decides which system owns each piece of data, and backend sync workflows that move changes between the two."),
  ("Should Shopify or NetSuite be the source of truth?", "It depends on the data type. Usually the ERP owns products, pricing and stock, and Shopify owns orders. Deciding this per field before building is what keeps records consistent.")],
 "velora-beauty-shopify-b2b-odoo-customer-matching": [
  ("Why does a Shopify to Odoo connector attach orders to the wrong customer?", "Many connectors match customers by email. In B2B, several buyers share one company account and emails change, so email alone is unreliable. Storing the Odoo customer ID on the Shopify customer and matching on that first fixes it."),
  ("What happens to B2B orders that cannot be matched to a customer?", "They go into a hold queue for a person to review instead of being attached to a best guess, so wrong customer data never reaches the ERP or accounting."),
  ("How are Shopify SKUs linked to Odoo products?", "Each Shopify SKU is mapped to the product's Internal Reference in Odoo, so order lines land on the correct product in the ERP.")],
 "atlas-nutrition-shopify-quickbooks-tax-sync": [
  ("Why are tax codes wrong when Shopify syncs to QuickBooks?", "Many integrations pass tax amounts without the exact QuickBooks tax code the books expect, so each transaction has to be checked. Mapping Shopify tax data to the correct QuickBooks tax codes in custom integration logic fixes it at the source."),
  ("Who is this kind of fix for?", "Shopify merchants who review transactions by hand because tax information arrives inconsistent in QuickBooks, or who spend time troubleshooting their Shopify to QuickBooks sync.")],
 "forma-living-epicor-shopify-catalog-integration": [
  ("Can Epicor product data be imported into Shopify?", "Yes. Through the Epicor API, catalog data such as part numbers, descriptions, manufacturer information, images and vehicle fitment can be mapped into Shopify through a middleware layer."),
  ("Why start an Epicor to Shopify integration with a pilot?", "A pilot proves the full path on one product line, including fitment mapping and duplicate-safe updates, before committing to the whole catalog.")],
 "summit-outdoors-react-admin-netsuite": [
  ("When does a Shopify store need a custom admin?", "When the team manages a lot of structured product data, such as metafields, that the standard Shopify admin makes slow or error-prone to edit."),
  ("Can a custom Shopify admin work with NetSuite?", "Yes. In this project the React admin's backend works with Shopify product and metafield data and the NetSuite integration.")],
 "whispersheet": [
  ("Can Google Sheets and Shopify inventory stay in sync automatically?", "Yes. A sync engine with a defined source of truth, two-way updates and conflict handling keeps them aligned without manual edits. WhisperSheet did this across roughly 23,000 SKUs.")],
 "ink": [
  ("How does NFC delivery verification work with Shopify?", "Each delivery carries an NFC tag. When the customer taps it, a signed delivery record is created and linked to the Shopify order, which can be submitted as evidence if a chargeback or non-delivery claim comes in.")],
}
SUMMARY = {"whispersheet": "WhisperSheet is a Shopify and Google Sheets inventory sync SaaS that Taimoor developed for a client. It cut manual inventory work by about 80% across roughly 23,000 SKUs.",
           "ink": "INK is an NFC verified-delivery system with a warehouse PWA connected to Shopify. It cut fulfillment disputes by about 90%."}
RELATED = {"northlane-apparel-shopify-cin7-inventory-sync": ["whispersheet", "meridian-supply-shopify-netsuite-integration"],
           "meridian-supply-shopify-netsuite-integration": ["summit-outdoors-react-admin-netsuite", "forma-living-epicor-shopify-catalog-integration"],
           "velora-beauty-shopify-b2b-odoo-customer-matching": ["atlas-nutrition-shopify-quickbooks-tax-sync", "meridian-supply-shopify-netsuite-integration"],
           "atlas-nutrition-shopify-quickbooks-tax-sync": ["velora-beauty-shopify-b2b-odoo-customer-matching", "northlane-apparel-shopify-cin7-inventory-sync"],
           "forma-living-epicor-shopify-catalog-integration": ["meridian-supply-shopify-netsuite-integration", "northlane-apparel-shopify-cin7-inventory-sync"],
           "summit-outdoors-react-admin-netsuite": ["meridian-supply-shopify-netsuite-integration", "velora-beauty-shopify-b2b-odoo-customer-matching"],
           "whispersheet": ["northlane-apparel-shopify-cin7-inventory-sync", "ink"],
           "ink": ["whispersheet", "northlane-apparel-shopify-cin7-inventory-sync"]}
names = {}
for slug in CASE_FAQ:
    t = open(f"{ROOT}/results/{slug}/index.html", encoding="utf-8").read()
    names[slug] = re.search(r'<p class="eyebrow">(.*?) · Case study</p>', t).group(1)
for slug, qs in CASE_FAQ.items():
    p = f"{ROOT}/results/{slug}/index.html"
    t = open(p, encoding="utf-8").read()
    if 'class="faq"' in t: continue
    summ = SUMMARY.get(slug) or html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
    t = re.sub(r'(<h1 class="h1">.*?</h1>)', lambda m: m.group(1) + f'\n    <p class="lead">{e(summ)}</p>', t, count=1, flags=re.S)
    block = f'\n      <h2>Common questions</h2>{faq_html(qs)}\n    </div>\n    <aside class="reveal">'
    t = t.replace('\n    </div>\n    <aside class="reveal">', block, 1)
    rel = "".join(f'<a href="/results/{s}/">{names[s]} case study</a>' for s in RELATED[slug])
    t = re.sub(r'(<div class="related">.*?)(</div>)', lambda m: m.group(1) + rel + m.group(2), t, count=1, flags=re.S)
    m, data = get_ld(t)
    for d in data:
        if d.get("@type") == "Article":
            d["dateModified"] = TODAY
            d.setdefault("author", dict(PREF))
    t = set_ld(t, m, data + [faq_ld(qs)])
    open(p, "w", encoding="utf-8").write(t)

# 3. homepage: WebSite + full Person + business ids, FAQ section
HOME_FAQ = [
 ("Who is Taimoor Ali?", "Taimoor Ali is a freelance Shopify operations engineer based in Bahawalpur, Pakistan. He builds ERP and accounting integrations, inventory sync, custom Shopify admin apps and backend automation for DTC and B2B Shopify brands, working remotely with brands in the US, UK and Australia."),
 ("What does a Shopify operations engineer do?", "A Shopify operations engineer connects the store to the systems behind it, such as the ERP, inventory system, 3PL and accounting, so orders, stock, customers and invoices stay correct without manual work. The focus is the back office, not the storefront design."),
 ("Which systems do you integrate with Shopify?", "NetSuite, Odoo, Cin7, QuickBooks and Epicor, plus 3PLs, Google Sheets, Supabase and custom APIs. Automation is built with n8n or custom code, depending on the job."),
 ("Why does Shopify inventory not match my ERP or warehouse?", "The most common causes are SKUs coded differently across systems, sync jobs that fail without raising an error, and no regular reconciliation between systems. Fixing the SKU map and adding a daily count check solves most cases."),
 ("How does a project with you start?", "Most engagements start with an Operations Audit: a fixed-fee diagnosis that maps your systems and gives you a prioritized automation roadmap. Builds follow from that roadmap."),
]
p = f"{ROOT}/index.html"; t = open(p, encoding="utf-8").read()
if "Common questions" not in t:
    m, data = get_ld(t)
    biz = data[0]
    biz["@id"] = BID
    biz["founder"] = dict(PREF)
    biz["knowsAbout"] = PERSON["knowsAbout"]
    site = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Taimoor Ali", "publisher": {"@id": PID}, "inLanguage": "en"}
    person = dict(PERSON, **{"@context": "https://schema.org", "worksFor": {"@id": BID}})
    t = set_ld(t, m, [biz, site, person, faq_ld(HOME_FAQ)])
    sec = f'''<section class="section section--paper2" id="faq"><div class="wrap measure reveal">
    <p class="eyebrow">Common questions</p>
    <h2 class="h2" style="margin-top:.7rem">Common questions.</h2>
    {faq_html(HOME_FAQ)}
  </div></section>'''
    i = t.rindex('<section class="section section--dark">')
    t = t[:i] + sec + t[i:]
    open(p, "w", encoding="utf-8").write(t)

# 4. about: ProfilePage + full Person, quick facts
p = f"{ROOT}/about/index.html"; t = open(p, encoding="utf-8").read()
if "Quick facts" not in t:
    m, data = get_ld(t)
    data = [d for d in data if d.get("@type") != "Person"]
    prof = {"@context": "https://schema.org", "@type": "ProfilePage", "url": SITE + "/about/", "dateModified": TODAY, "mainEntity": PERSON}
    t = set_ld(t, m, [prof] + data)
    facts = '''<h2>Quick facts</h2>
        <ul><li>Role: freelance Shopify operations engineer</li><li>Based in: Bahawalpur, Pakistan, working remotely with brands in the US, UK and Australia</li><li>Systems: Shopify, Shopify Plus and B2B, NetSuite, Odoo, Cin7, QuickBooks, Epicor, Supabase, n8n</li><li>Builds: ERP and accounting integrations, inventory sync, custom admin apps, order and fulfillment automation</li><li>Education: The Islamia University of Bahawalpur</li><li>Rating: 5.0 on Upwork</li></ul>
        <div class="related">'''
    t = t.replace('<div class="related">', facts, 1)
    open(p, "w", encoding="utf-8").write(t)

# 5. robots
open(f"{ROOT}/robots.txt", "w").write("""User-agent: *
Allow: /

# AI search and assistant crawlers are welcome
User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Perplexity-User
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

User-agent: Bingbot
Allow: /

Sitemap: https://taimoorproject.site/sitemap.xml
""")

# 6. llms-full.txt from page text
def text_of(f):
    t = open(f, encoding="utf-8").read()
    mm = t[t.index('<main id="main">'):t.index("</main>")]
    mm = re.sub(r'<section class="section section--dark">.*?</section>', "", mm, flags=re.S)
    mm = re.sub(r"<(h1|h2|h3|h4|summary)[^>]*>", "\n\n## ", mm)
    mm = re.sub(r"<(p|li|div)[^>]*>", "\n", mm)
    mm = re.sub(r"<[^>]+>", "", mm)
    mm = html.unescape(mm)
    mm = re.sub(r"[ \t]+", " ", mm)
    mm = re.sub(r"\n\s*\n+", "\n\n", mm).strip()
    return mm
pages = ["about/index.html", "services/index.html"] + sorted(x.replace(ROOT + "/", "") for x in glob.glob(f"{ROOT}/services/*/index.html")) \
        + sorted(x.replace(ROOT + "/", "") for x in glob.glob(f"{ROOT}/results/*/index.html"))
out = [open(f"{ROOT}/llms.txt").read().strip(), "\n\n# Full page content\n"]
for pg in pages:
    url = SITE + "/" + pg.replace("index.html", "")
    out.append(f"\n\n---\nSource: {url}\n\n" + text_of(f"{ROOT}/{pg}"))
open(f"{ROOT}/llms-full.txt", "w", encoding="utf-8").write("".join(out) + "\n")
llms = open(f"{ROOT}/llms.txt").read()
if "llms-full.txt" not in llms:
    open(f"{ROOT}/llms.txt", "a").write("\n## Full content\n- [All pages as plain text](https://taimoorproject.site/llms-full.txt)\n")

# 7. sitemap lastmod
sm = f"{ROOT}/sitemap.xml"; t = open(sm).read()
t = re.sub(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{TODAY}</lastmod>", t)
open(sm, "w").write(t)
print("done")
