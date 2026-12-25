"""Builds /blog/ and blog posts from the results/ink page chrome. Run: python3 gen_blog.py"""
import re, json, html, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public_html")
SITE = "https://taimoorproject.site"
e = lambda s: html.escape(s, quote=False)
ea = lambda s: html.escape(s, quote=True)

tpl = open(f"{ROOT}/results/ink/index.html", encoding="utf-8").read()
author = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', tpl).group(1))[0]["author"]

EXTRA_CSS = """<style>
.prose ol{margin:1rem 0 1.4rem;padding-left:1.3rem}
.prose ol li{margin:.55rem 0;color:var(--ink-soft)}
.prose h3{font-size:1.15rem;margin:1.6rem 0 .6rem}
.prose a{color:var(--ink);text-decoration:underline;text-underline-offset:3px}
.post-table{width:100%;border-collapse:collapse;margin:1.2rem 0 1.6rem;font-size:.95rem}
.post-table th,.post-table td{border-bottom:1px solid var(--line);padding:.7rem .6rem;text-align:left;vertical-align:top;color:var(--ink-soft)}
.post-table th{font-family:'IBM Plex Mono',monospace;font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;color:var(--ink)}
.formula{font-family:'IBM Plex Mono',monospace;background:var(--surface,#efefef);border:1px solid var(--line);border-radius:10px;padding:1rem 1.1rem;margin:1rem 0 1.4rem;font-size:.92rem;line-height:1.6}
.post-video{width:min(1040px,calc(100vw - 2rem));position:relative;left:50%;transform:translateX(-50%);margin:2rem 0 2.4rem}
.post-video video{width:100%;aspect-ratio:16/9;border-radius:18px;display:block;background:#0a0a0d;box-shadow:0 24px 60px rgba(0,0,0,.18)}
.post-video figcaption{text-align:center;font-family:'IBM Plex Mono',monospace;font-size:.78rem;color:var(--ink-soft);margin-top:.8rem}
@media (max-width:640px){.post-video video{border-radius:12px}}
.post-meta{font-family:'IBM Plex Mono',monospace;font-size:.8rem;color:var(--ink-soft);margin-top:1rem}
.post-card{display:block;border:1px solid var(--line);border-radius:14px;padding:1.4rem 1.5rem;margin:1rem 0;text-decoration:none;color:inherit}
.post-card:hover{border-color:var(--ink)}
.post-card h2{font-size:1.35rem;margin:.4rem 0 .5rem}
.post-card p{color:var(--ink-soft);margin:0}
</style>"""


def build(path, title, meta, schema, main, og_type="article", image=None):
    url = f"{SITE}{path}"
    t = tpl
    t = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", t, 1)
    for prop in ["og:title", "twitter:title"]:
        t = re.sub(rf'(<meta (?:property|name)="{prop}" content=")[^"]*', lambda m: m.group(1) + ea(title), t, 1)
    for prop in ['name="description"', 'property="og:description"', 'name="twitter:description"']:
        t = re.sub(rf'(<meta {prop} content=")[^"]*', lambda m: m.group(1) + ea(meta), t, 1)
    t = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, t, 1)
    t = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, t, 1)
    t = re.sub(r'(<meta property="og:type" content=")[^"]*', lambda m: m.group(1) + og_type, t, 1)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False) + "</script>", t, 1)
    if image:
        for prop in ['property="og:image"', 'name="twitter:image"']:
            t = re.sub(rf'(<meta {prop} content=")[^"]*', lambda m: m.group(1) + image, t, count=1)
        t = re.sub(r'(<meta property="og:image:width" content=")[^"]*', lambda m: m.group(1) + "1920", t, count=1)
        t = re.sub(r'(<meta property="og:image:height" content=")[^"]*', lambda m: m.group(1) + "1080", t, count=1)
    t = t.replace("</head>", EXTRA_CSS + "\n</head>", 1)
    s, en = t.index('<main id="main">'), t.index("</main>") + len("</main>")
    t = t[:s] + main + t[en:]
    os.makedirs(f"{ROOT}{path}", exist_ok=True)
    open(f"{ROOT}{path}index.html", "w", encoding="utf-8").write(t)


CTA = '''<section class="section section--dark">
  <div class="wrap cta-band reveal">
    <p class="eyebrow">Let's talk</p>
    <h2 class="h2">Want to see your real number?</h2>
    <p class="lead">Send me last month's orders. I'll show you where money is leaking between order and cash, on whatever platform you sell on.</p>
    <a class="btn btn--ondark btn--lg" href="https://wa.me/923196355093" rel="noopener">WhatsApp me <span class="arw">→</span></a>
    <p class="cta-micro">Or <a href="/book/" style="color:inherit;text-decoration:underline">book a call</a>. No pitch, you leave with your number either way.</p>
  </div>
</section>
</main>'''

POSTS = []

# ---------------------------------------------------------------------------
# Post 1: COD returns / RTO
# ---------------------------------------------------------------------------
P1 = {
    "slug": "cod-returns-rto-cost",
    "date": "2026-12-24",
    "title": "The Real Cost of COD Returns for Online Sellers (RTO Explained)",
    "h1": "The real cost of COD returns",
    "meta": "A returned COD parcel costs far more than one lost sale. See every hidden cost of RTO, how to calculate yours, and how to cut it.",
    "lead": "A returned COD parcel is never just one lost sale. Here is every cost hiding inside it, how to work out your own number, and how to bring it down.",
    "keywords": ["COD returns", "RTO cost", "return to origin", "fake COD orders", "courier remittance", "COD order confirmation", "ecommerce operations", "COD sellers"],
    "faq": [
        ("What is RTO in ecommerce?", "RTO means Return to Origin: a parcel that was shipped but came back to the seller instead of being delivered and paid for."),
        ("Why are COD returns so high?", "Because the customer pays nothing upfront, ordering and refusing both cost them nothing. Fake orders, changed minds, wrong addresses and slow delivery all turn into returns."),
        ("How much does one returned COD parcel cost?", "At minimum, the courier charge both ways plus the ad cost of getting that order. Add packing, damaged stock and team time on top. Use the formula in this article with your own rates."),
        ("How long do couriers hold COD cash?", "It depends on the courier and your contract. Published cycles range from several days to over a week, and one delivery-company founder put the typical wait at around 20 days."),
        ("How can I reduce fake COD orders?", "Confirm every order before shipping, verify addresses and phone numbers, keep a list of repeat refusers, and ask for advance payment on risky orders."),
        ("Does this apply if I don't use Shopify?", "Yes. RTO and courier cash delays happen on Shopify, WooCommerce, Daraz, Instagram and WhatsApp orders alike. The fix is in your order process, not your platform."),
    ],
}
SM = "https://www.muzamilhasan.com/podcast/thought-behind-things/delivery-riders-are-barely-surviving-ft-umer-munawar-494-tbt"
TRAX = "https://www.muzamilhasan.com/podcast/thought-behind-things/hassan-khan-ceo-trax-iba-3-7-mil-funding-e-commerce-cashless-payments-315-tbt"
FIT = "https://muzamilhasan.com/podcast/thought-behind-things/why-pakistans-western-wear-market-is-the-next-5b-prize-458-tbt/"
CMP = "https://trackmyorder.pk/blog/comparisons/pakistan-s-top-5-courier-services-compared"
TCS = "https://deployers.pk/blogs/news/ecommerce-case-study-on-tcs-in-pakistan-tranzum-courier-service-a-complete-operating-and-market-analysis-of-tcs"
FBR = "https://blog.connectedpakistan.pk/pakistan-online-seller-tax-fbr-registration-guide"
L = lambda href, text: f'<a href="{href}" rel="noopener" target="_blank">{text}</a>'

P1["body"] = f'''
<p>When a COD parcel comes back, most sellers count it as one sale that didn't happen. That number is wrong, and usually by a lot.</p>
<p>A return costs you courier fees in both directions. It burns the ad money you spent to get that order. It ties up stock, packing material and your team's time. And the parcels that do get delivered leave your cash sitting with the courier for days or weeks before it reaches your account.</p>
<figure class="post-video"><video controls playsinline preload="none" poster="/assets/video/cod-returns-rto-thumbnail.jpg"><source src="/assets/video/cod-returns-rto-explained.mp4" type="video/mp4"></video><figcaption>Watch the full breakdown · 2 min 32 s</figcaption></figure>

<h2>What RTO means, and why COD makes it worse</h2>
<p>RTO stands for Return to Origin. It is any parcel that leaves your warehouse but comes back to you instead of being delivered and paid for.</p>
<p>For most online sellers, a big share of orders is still cash on delivery. The customer commits nothing upfront, so ordering costs them nothing and refusing costs them nothing. That is why RTO comes from a few repeat sources:</p>
<ul>
<li>Fake or prank orders placed with no intent to buy</li>
<li>Customers who change their mind by the time the rider arrives</li>
<li>Wrong or incomplete addresses and phone numbers that can't be reached</li>
<li>Repeat refusers who order again and again and refuse every parcel</li>
<li>Slow delivery, where the customer has already bought elsewhere</li>
</ul>
<p>The founder of a delivery company described a case where a single buyer placed 20 to 25 orders and refused every one ({L(SM, "SmartLane founder on Thought Behind Things")}). Without a system that flags that number, every one of those parcels gets shipped.</p>

<h2>The four costs inside every return</h2>
<table class="post-table">
<thead><tr><th>Cost</th><th>What you actually lose</th><th>Recoverable?</th></tr></thead>
<tbody>
<tr><td>Courier, both ways</td><td>You pay to send the parcel and, in most courier contracts, a return charge to bring it back. A delivery-company founder put the loss on a fake order at roughly Rs 200 to 300 in shipping alone ({L(SM, "source")}).</td><td>No</td></tr>
<tr><td>Ad spend</td><td>Whatever you paid Meta, TikTok or Google to get that order. The click and the order happened, the sale didn't.</td><td>No</td></tr>
<tr><td>Stock and packing</td><td>The item is off sale while it travels, and it can come back damaged, used or unsellable. Packing, labels and flyers are gone.</td><td>Partly</td></tr>
<tr><td>Team time</td><td>Confirming, booking, chasing, receiving, checking and restocking the parcel. Nobody counts these hours, but someone pays for them.</td><td>No</td></tr>
</tbody></table>
<p>The first two are pure cash out of your pocket. That is why a return costs you more than the profit you would have made on the sale, not just the sale itself.</p>

<h2>The delivered orders cost you too: cash stuck with the courier</h2>
<p>RTO is the cost you see. The cost most sellers miss sits inside the orders that were delivered.</p>
<p>On a COD order, the rider collects cash from your customer. That money then moves through the courier's system before it is paid out to you. Until it arrives, you can't use it to restock, run ads or pay salaries. How long that takes depends on the courier and your contract:</p>
<ul>
<li>A delivery-company founder said it takes around 20 days for collected cash to reach the merchant ({L(SM, "Thought Behind Things")})</li>
<li>Published courier comparisons list standard payment cycles of several days to over a week, depending on the courier ({L(CMP, "courier comparison")})</li>
<li>The founder of Trax has spoken about how long cash used to sit with couriers before faster payouts became a selling point ({L(TRAX, "Thought Behind Things")})</li>
</ul>
<p>Sellers also report a second problem: tracking shows a parcel as delivered and COD as collected, but the amount never shows up in their payout, or the customer says they never received it ({L(TCS, "seller complaints analysis")}). If nobody matches every payout against every delivered order, that money is simply lost.</p>
<p>If you sell more, more of your cash is in transit at any moment. Growth makes this problem bigger, not smaller.</p>

<h2>How to work out your own RTO cost</h2>
<p>You only need four numbers from your own store: orders shipped, orders returned, your courier cost per parcel (both ways), and your ad cost per order.</p>
<div class="formula">Monthly RTO cost = Returned orders × (Courier cost, both ways + Ad cost per order)</div>
<p>Then add packing material and any damaged stock if you track them. For cash stuck with couriers, take your delivered COD value and ask how many days it sits before payout:</p>
<div class="formula">Cash in transit = Delivered COD value per day × Days to payout</div>
<h3>A worked example</h3>
<p>These are illustrative numbers. Put your own in their place.</p>
<table class="post-table">
<thead><tr><th>Input</th><th>Example value</th></tr></thead>
<tbody>
<tr><td>Orders shipped</td><td>100</td></tr>
<tr><td>Orders returned</td><td>25</td></tr>
<tr><td>Courier, both ways, per parcel</td><td>Rs 250</td></tr>
<tr><td>Ad cost per order</td><td>Rs 500</td></tr>
<tr><td>Average order value</td><td>Rs 3,000</td></tr>
</tbody></table>
<p>Returns: 25 × (Rs 250 + Rs 500) = Rs 18,750 lost on those 100 orders, before stock damage and team time.</p>
<p>Delivered: 75 × Rs 3,000 = Rs 2,25,000 collected from customers but not in your account until the courier pays out.</p>
<p>Run this on last month's orders. Most sellers have never seen their real number, and it is rarely small.</p>

<h2>Why this is an operations problem, and how to fix it</h2>
<p>More ads bring more orders, and more orders bring more returns. You can't market your way out of RTO. You fix it in the steps between the order and the payout.</p>
<ol>
<li>Confirm before you ship. Call, WhatsApp or auto-message every COD order and ship only confirmed ones. Unconfirmed orders are where most fake and impulse orders sit.</li>
<li>Check the address and phone number. Incomplete addresses and unreachable numbers come back. Catch them at order time, not at the rider's door.</li>
<li>Flag repeat refusers. Keep a list of phone numbers and addresses that refused before. Hold or ask for advance payment on those orders.</li>
<li>Choose the courier by city and history. No single courier is best everywhere. Brands like Fitted use several couriers for that reason ({L(FIT, "Fitted founder on Thought Behind Things")}). Book each order with the courier that delivers best in that area.</li>
<li>Reconcile every payout. Match each courier payment against your delivered orders, line by line. Chase anything marked collected but not paid.</li>
<li>Track your real profit, not just sales. Revenue minus returns, courier, ads and stuck cash. That is the number that tells you if you are growing or just getting busier.</li>
</ol>
<p>It works. Fitted's founder said their return rate started around 25% and came down to 7 to 10% as they built trust and process ({L(FIT, "source")}).</p>
<p>There is one more reason to get this in order now: tax authorities increasingly require online sellers to register, which means you need clean records of orders and sales ({L(FBR, "online seller tax registration guide")}). A system that tracks every order to cash gives you those records as a side effect.</p>

<h2>Common questions</h2>
<div class="faq">{"".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in P1["faq"])}</div>

<h2>Sources</h2>
<ul>
<li>{L(SM, "Delivery riders are barely surviving, ft. Umer Munawar (SmartLane), Thought Behind Things")}</li>
<li>{L(TRAX, "Hassan Khan, CEO Trax, Thought Behind Things")}</li>
<li>{L(FIT, "Fitted founder interview, Thought Behind Things")}</li>
<li>{L(CMP, "Top 5 courier services compared, TrackMyOrder")}</li>
<li>{L(TCS, "Ecommerce case study on TCS courier service, Deployers")}</li>
<li>{L(FBR, "Online seller tax registration guide, Connected")}</li>
</ul>
'''
POSTS.append(P1)


def post_page(p):
    path = f"/blog/{p['slug']}/"
    url = SITE + path
    schema = [
        {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["h1"], "name": p["title"], "author": author,
         "publisher": {"@type": "Person", "name": "Taimoor Ali", "url": SITE + "/"}, "datePublished": p["date"], "dateModified": p["date"],
         "url": url, "mainEntityOfPage": url, "description": p["meta"], "keywords": ", ".join(p["keywords"]),
         "image": SITE + "/assets/video/cod-returns-rto-thumbnail.jpg",
         "video": {"@type": "VideoObject", "name": p["h1"], "description": p["meta"], "thumbnailUrl": SITE + "/assets/video/cod-returns-rto-thumbnail.jpg",
                   "contentUrl": SITE + "/assets/video/cod-returns-rto-explained.mp4", "uploadDate": p["date"] + "T00:00:00+05:00", "duration": "PT2M32S"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": p["h1"], "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]},
    ]
    main = f'''<main id="main"><section class="page-hero"><div class="wrap measure reveal">
    <div class="breadcrumb"><a href="/">Home</a> / <a href="/blog/">Blog</a> / COD returns</div>
    <p class="eyebrow">Blog · Ecommerce operations</p>
    <h1 class="h1">{e(p["h1"])}</h1>
    <p class="lead">{e(p["lead"])}</p>
    <p class="post-meta">By <a href="/about/">Taimoor Ali</a> · {p["date"]}</p>
  </div></section><section class="section section--tight" style="padding-top:0"><div class="wrap measure">
    <div class="prose reveal">{p["body"]}</div>
  </div></section>{CTA}'''
    build(path, p["title"], p["meta"], schema, main, image=SITE + "/assets/video/cod-returns-rto-thumbnail.jpg")


def index_page():
    cards = "".join(f'<a class="post-card" href="/blog/{p["slug"]}/"><p class="post-meta" style="margin:0">{p["date"]}</p><h2>{e(p["h1"])}</h2><p>{e(p["meta"])}</p></a>' for p in POSTS)
    schema = [{"@context": "https://schema.org", "@type": "Blog", "name": "Taimoor Ali, Blog", "url": SITE + "/blog/", "author": author,
               "blogPost": [{"@type": "BlogPosting", "headline": p["h1"], "url": f"{SITE}/blog/{p['slug']}/", "datePublished": p["date"]} for p in POSTS]}]
    main = f'''<main id="main"><section class="page-hero"><div class="wrap measure reveal">
    <div class="breadcrumb"><a href="/">Home</a> / Blog</div>
    <p class="eyebrow">Blog</p>
    <h1 class="h1">Ecommerce operations, explained plainly.</h1>
    <p class="lead">Where money leaks between order and cash, and how to fix it. Written for online sellers and growing brands.</p>
  </div></section><section class="section section--tight" style="padding-top:0"><div class="wrap measure reveal">{cards}</div></section>{CTA}'''
    build("/blog/", "Blog: Ecommerce Operations | Taimoor Ali", "Practical guides on ecommerce operations: COD returns, courier cash, order confirmation and profit tracking.", schema, main, og_type="website")


for p in POSTS:
    post_page(p)
index_page()

# sitemap + llms.txt
sm_path = f"{ROOT}/sitemap.xml"
sm = open(sm_path, encoding="utf-8").read()
for loc, d in [(f"{SITE}/blog/", POSTS[-1]["date"])] + [(f"{SITE}/blog/{p['slug']}/", p["date"]) for p in POSTS]:
    if loc not in sm:
        sm = sm.replace("</urlset>", f"<url><loc>{loc}</loc><lastmod>{d}</lastmod></url></urlset>")
open(sm_path, "w", encoding="utf-8").write(sm)
ll_path = f"{ROOT}/llms.txt"
ll = open(ll_path, encoding="utf-8").read()
if "## Blog" not in ll:
    ll = ll.rstrip() + "\n\n## Blog\n" + "".join(f"- [{p['h1']}]({SITE}/blog/{p['slug']}/): {p['meta']}\n" for p in POSTS)
open(ll_path, "w", encoding="utf-8").write(ll)
print("built", len(POSTS), "posts")
