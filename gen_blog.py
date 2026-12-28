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
.post-scroll{overflow-x:auto}.msg{white-space:pre-wrap;overflow-wrap:anywhere}
.post-shot{margin:1.6rem 0}.post-shot img{width:100%;height:auto;border-radius:14px;border:1px solid var(--line)}.post-shot figcaption{font-size:.86rem;color:var(--ink-soft);margin-top:.7rem}.post-table code{font-family:'IBM Plex Mono',monospace;font-size:.88em;white-space:nowrap}.prose p code{font-family:'IBM Plex Mono',monospace;font-size:.88em;overflow-wrap:anywhere}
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
    "crumb": "COD returns",
    "video": ("cod-returns-rto-thumbnail.jpg", "cod-returns-rto-explained.mp4", "PT2M32S"),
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
<figure class="post-video"><video controls playsinline preload="none" poster="/assets/video/cod-returns-rto-thumbnail.jpg"><source src="/assets/video/cod-returns-rto-explained.mp4?v=2" type="video/mp4"></video><figcaption>Watch the full breakdown · 2 min 32 s</figcaption></figure>
<details class="transcript" style="margin:0 0 2rem"><summary style="cursor:pointer;font-weight:600">Read the video transcript</summary>
<p>If you sell on cash on delivery, every returned parcel costs you a lot more than one lost sale. In this video, I'll show you every hidden cost inside a return, how to work out your own number, and the 6 fixes that bring it down.</p>
<p>First, what is RTO? Return to Origin means a parcel you shipped comes back to you, instead of being delivered and paid for. With COD, the customer pays nothing upfront. Ordering is free and refusing is free. That's why returns keep coming from the same places: fake orders, customers who change their mind, wrong addresses or phone numbers, repeat refusers, and slow delivery where the customer already bought somewhere else.</p>
<p>Now, what does one return actually cost you? Four things. One, the courier, both ways. You pay to send it and you pay to bring it back. Two, your ad spend. You paid to get that order and it never became a sale. Three, stock and packing. The item is off sale while it travels, and it can come back damaged. Four, your team's time: confirming, booking, chasing and restocking. The first two are pure cash out of your pocket.</p>
<p>But returns are only the cost you can see. Your delivered orders cost you too. The rider collects cash from your customer, but that money sits with the courier before it reaches your account. Depending on the courier, that can be a week or more. One delivery company founder put it at around 20 days. And sometimes tracking says collected, but the money never shows up in your payout.</p>
<p>Here's how to work out your own number. Returned orders, times courier cost both ways plus ad cost per order. Let's take an example. 100 orders, 25 come back. Courier is 250 rupees both ways. Ads are 500 rupees per order. That's 25 times 750. So 18,750 rupees lost on just 100 orders. And the 75 delivered orders at 3,000 each? That's 2,25,000 rupees waiting with the courier.</p>
<p>So how do you fix it? Not with more ads. More orders means more returns. You fix it in operations. One, confirm every COD order before you ship. Two, check the address and phone number at order time. Three, flag repeat refusers. Four, choose the courier by city and track record. Five, reconcile every payout against your delivered orders. And six, track your real profit, not just sales.</p>
<p>If you want to see your real number, book a free call with me. Send me last month's orders and I'll show you exactly where the money is leaking. Just click Book a Call on this page.</p></details>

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
<p>If you want this solved for your store, see how I build a <a href="/custom-systems/courier-system/">custom courier system</a>, with the setup steps and full pricing.</p>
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


# ---------------------------------------------------------------------------
# Post 2: courier payment check
# ---------------------------------------------------------------------------
P2 = {
    "slug": "courier-payment-reconciliation",
    "crumb": "Courier payments",
    "date": "2026-12-26",
    "video": ("courier-payments-thumbnail.jpg", "courier-payments-explained.mp4", "PT1M42S"),
    "title": "Courier Payment Reconciliation: Find Unpaid COD Orders",
    "h1": "Which delivered orders has your courier not paid you for?",
    "meta": "Find delivered COD orders your courier never paid for. Free spreadsheet formulas, a working demo, and a message to send your courier.",
    "lead": "The total in your bank can look right while single orders inside it were never paid. Here is how to spot the problem, two ways to fix it, and a free demo to try on your own files.",
    "keywords": ["courier payment reconciliation", "COD reconciliation", "unpaid COD orders", "courier remittance", "COD payment tracking", "cash on delivery reconciliation"],
    "faq": [
        ("What is COD reconciliation?", "It means checking every delivered cash on delivery order against the courier's payment report, so you know each one was paid in full. The match is done by tracking number."),
        ("Is there a free tool to check courier payments?", "Yes. Taimoor Ali built a free demo at taimoorproject.site/custom-systems/courier-system/demo/ that matches store orders to courier payment reports. It runs on sample data or your own CSV files, and the files stay in your browser."),
        ("How often should I check courier payments?", "Once a week works for most stores. If you ship hundreds of orders a day, check each time a courier sends a payment report."),
        ("How long do couriers take to pay COD money?", "It depends on your contract. One published guide puts the usual wait at 7 to 15 days after delivery. Use the number in your own agreement before you call a payment late."),
        ("Why is the courier's payment less than my order total?", "Usually because delivery and return charges were taken out first. Add those charges back before you compare. Whatever is still missing after that is the real gap."),
        ("Can I do this in Excel or Google Sheets?", "Yes. The formulas in this article work in both. A sheet is fine for one store with a modest number of orders."),
        ("Do I need an app or a custom system?", "Not at first. Start with the sheet. If you sell on Shopify and an app covers your couriers, try that next. A custom system makes sense when neither fits how you work."),
    ],
}
BASE = "https://base.com/en-IN/blog/?p=23878"
EASY = "https://easysellapp.com/blogs/wiki/reconcile-cod-payments-multiple-couriers"
CS = "/custom-systems/courier-system/"
P2_VIDEO = '<figure class="post-video"><video controls playsinline preload="none" poster="/assets/video/courier-payments-thumbnail.jpg"><source src="/assets/video/courier-payments-explained.mp4" type="video/mp4"></video><figcaption>The problem, both solutions and the live demo · 1 min 42 s</figcaption></figure>' + """<details class="transcript" style="margin:0 0 2rem"><summary style="cursor:pointer;font-weight:600">Read the video transcript</summary>
<p>Your courier says all 200 parcels were delivered. So how many were you actually paid for? Most store owners can't answer that.</p>
<p>Say you shipped 200 orders at $25 each. Your customers pay $5,000 in cash. A few days later, the courier sends you $4,350. You know delivery charges come out first, so you move on. But the charges were only $500. $150 is still missing. That's six orders. Delivered, paid for by the customer, and never paid to you.</p>
<p>The total won't show you this. You have to check order by order. And it gets harder with every courier, because each one sends its own report, with its own columns, on its own dates.</p>
<p>If you're a small store, use a spreadsheet. Orders in one tab, courier reports in the other, matched by tracking number. The formulas are in the article with this video.</p>
<p>When the sheet takes too long, this is what I build. Your store orders on one side, every courier report on the other. Press one button and it checks all 200. Due, $4,500. Received, $4,350. Still pending, $150. And here are the six orders, with the tracking number, the courier, and how many days each one has waited. Copy the list, send it to your courier, and ask about exact orders, not a total.</p>
<p>Payments are one part. The full system can also track returns, confirm orders before you ship, and show you which courier works best in each city.</p>
<p>I'm Taimoor Ali. I build this around your store and your couriers. The demo is free to try with your own files, and the setup and pricing are on my site. If you want it for your store, book a call and tell me what's going wrong.</p></details>"""
P2["body"] = f"""
<p>You find unpaid COD orders by matching every delivered order to the courier's payment report, one tracking number at a time. Anything with no payment, or a smaller payment than it should have, goes on a list. You can do it in a spreadsheet with the formulas below, or run it in <a href="{CS}demo/">the free demo I built</a> with your own files.</p>
{P2_VIDEO}
<h2>The problem: a total that looks fine</h2>
<p>Say you delivered 200 orders at $25 each, so your customers paid $5,000 in cash. The courier sends you $4,350.</p>
<p>You know delivery charges come out first, so a smaller number is normal and you move on. I think that is exactly where the money gets lost. Nobody is careless. The number just looks close enough. Here is where the $650 went, using example numbers:</p>
<table class="post-table">
<thead><tr><th>What happened</th><th>Amount</th></tr></thead>
<tbody>
<tr><td>Collected from customers, 200 orders</td><td>$5,000</td></tr>
<tr><td>Delivery charges, $2.50 per order</td><td>$500</td></tr>
<tr><td>What you should have received</td><td>$4,500</td></tr>
<tr><td>What came into the bank</td><td>$4,350</td></tr>
<tr><td><b>Missing: 6 orders with no payment</b></td><td><b>$150</b></td></tr>
</tbody></table>
<p>$150 on one batch won't close a business. But it is six full orders where you paid for the stock, the ad and the delivery, and got nothing back. It also repeats, because nothing in the total warns you.</p>

<h2>Do you have this problem? A five-minute check</h2>
<p>Pick one courier and one payment report that is already closed. Count two things:</p>
<ol>
<li>How many tracking numbers are in that report</li>
<li>How many orders your store shows as delivered by that courier in the same period</li>
</ol>
<p>If the second number is bigger, some of your orders are not in the report. A few may simply fall in the next one. If you can't get the second number at all, that is your answer too: right now nobody could tell you which orders are unpaid.</p>

<h2>Why an order ends up unpaid</h2>
<p>It is rarely anyone trying to keep your money. Usually it is one of these:</p>
<ul>
<li><b>Not due yet.</b> It was delivered, but your payment cycle hasn't ended.</li>
<li><b>Between two reports.</b> It was delivered at the end of one cycle and will show in the next.</li>
<li><b>Paid short.</b> There was a charge you didn't expect, or the parcel weight was entered wrong.</li>
<li><b>Wrong status.</b> One side says returned, the other says delivered.</li>
<li><b>Missed.</b> The cycle is over and it isn't in any report. These are the ones you are looking for.</li>
</ul>
<p>Your courier's portal can't sort this out for you. It only knows its own parcels, not what is in your store or what your other couriers paid.</p>

<h2>Solution 1: do it in a spreadsheet</h2>
<p>Start here if you are a small store. It works in Google Sheets and Excel, and it costs nothing. Make two tabs.</p>
<p><b>Orders</b> holds your delivered COD orders, starting from row 2:</p>
<div class="post-scroll"><table class="post-table">
<thead><tr><th>A</th><th>B</th><th>C</th><th>D</th><th>E</th></tr></thead>
<tbody><tr><td>Order</td><td>Tracking number</td><td>COD amount</td><td>Delivered date</td><td>Courier</td></tr></tbody></table></div>
<p><b>Payments</b> holds every courier's report, pasted one under the other:</p>
<div class="post-scroll"><table class="post-table">
<thead><tr><th>A</th><th>B</th><th>C</th></tr></thead>
<tbody><tr><td>Tracking number</td><td>COD amount paid</td><td>Charges</td></tr></tbody></table></div>
<p>Two things can break this sheet. First, use the COD amount before charges. If your report only shows the amount after charges, add them back. Second, format both tracking columns as plain text before you paste. If you don't, the sheet can drop zeros at the start, and nothing will match.</p>
<p>Then put these in row 2 of the Orders tab and copy them down:</p>
<div class="post-scroll"><table class="post-table">
<thead><tr><th>Column</th><th>What it shows</th><th>Formula</th></tr></thead>
<tbody>
<tr><td>F</td><td>Amount paid</td><td><code>=SUMIF(Payments!A:A,B2,Payments!B:B)</code></td></tr>
<tr><td>G</td><td>Still missing</td><td><code>=C2-F2</code></td></tr>
<tr><td>H</td><td>Days since delivery</td><td><code>=IF(G2&gt;0,TODAY()-D2,"")</code></td></tr>
</tbody></table></div>
<p>Filter G to anything above zero and sort H with the highest first. That is your list.</p>
<p>I'd add one more, in column D of the Payments tab: <code>=COUNTIF(Orders!B:B,A2)</code>. A zero means the courier paid for a tracking number you don't have. That is often a typing mistake, and it can explain an order you thought was unpaid.</p>

<h2>Solution 2: let a system do the matching</h2>
<p>The sheet works until the checking itself becomes the job. Every courier you add brings another report, with different column names and a different payment date. One guide puts it at 2 to 3 hours a week for a store shipping 100 to 300 COD orders a day with three couriers ({L(EASY, "EasySell")}).</p>
<p>So I built a system that does the same check in one step. This is the demo after pressing one button:</p>
<figure class="post-shot"><a href="{CS}demo/"><img src="/assets/images/courier-payment-demo.jpg" width="1100" height="1105" loading="lazy" alt="Courier payment demo: $4,500 due, $4,350 received, $150 pending, with the six unpaid orders listed by tracking number, courier and days waiting"></a><figcaption>Sample data: 200 orders, two couriers, six unpaid orders found</figcaption></figure>
<p>It reads your store orders and each courier's report, matches them, and shows what was due, what came in and what is pending. Then it lists each unpaid order with its tracking number, its courier and the days it has waited. You can copy that list and send it straight to the courier.</p>
<p><a href="{CS}demo/">Try the demo</a> with the sample data, or load your own CSV files. They stay in your browser and are not sent anywhere.</p>

<h2>Which orders should you ask the courier about?</h2>
<p>Not every gap. Compare the days waiting with the payment cycle in your agreement.</p>
<table class="post-table">
<thead><tr><th>What you see</th><th>What to do</th></tr></thead>
<tbody>
<tr><td>Unpaid, still inside the cycle</td><td>Wait. Don't claim a shortage before the payment is due ({L(BASE, "Base")} gives the same advice).</td></tr>
<tr><td>Unpaid, cycle is over</td><td>Check the next report, then send the message below.</td></tr>
<tr><td>Paid, but less than expected</td><td>Compare the charge with your rate card and the parcel weight.</td></tr>
<tr><td>Shown as returned, but you don't have it</td><td>That is a missing return, not a missing payment.</td></tr>
</tbody></table>
<p>Ask about exact orders, never about a total. "Some payments are missing" starts a long conversation. A list gets checked:</p>
<div class="formula msg">Hi, these orders show as delivered but we can't find them in any payment report up to [date].

Order | Tracking number | Delivered on | COD amount
[1129] | [tracking] | [date] | [amount]

Total: [amount]

Please confirm which payment each one is in, or when it will be paid.</div>
<p>Do it every week. Gaps older than 30 days are harder to dispute, according to {L(EASY, "one guide for Shopify sellers")} whose publisher also sells an app.</p>

<h2>Sheet, app or custom system?</h2>
<table class="post-table">
<thead><tr><th>Your store</th><th>What I'd use</th></tr></thead>
<tbody>
<tr><td>One store, one courier, a modest number of orders</td><td>The spreadsheet above</td></tr>
<tr><td>Only on Shopify, and an app supports your couriers</td><td>The app. It costs less to start.</td></tr>
<tr><td>Several couriers, more than one place you sell, or no app that fits</td><td>A system built around your files</td></tr>
</tbody></table>
<p>If you are in the last row, that is the work I do. I'm Taimoor Ali, and I build courier systems for online stores. Payment matching is one part. The others track returns, confirm orders before you ship, and compare couriers by city. <a href="{CS}">The setup, timeline and full pricing are on one page</a>, so you can decide before you talk to me.</p>
<p>Parcels that come back are the other half of this problem. I wrote about those in <a href="/blog/cod-returns-rto-cost/">the real cost of COD returns</a>.</p>

<h2>Common questions</h2>
<div class="faq">{"".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in P2["faq"])}</div>

<h2>Sources</h2>
<ul>
<li>{L(BASE, "COD payment reconciliation guide, Base")}</li>
<li>{L(EASY, "How to reconcile COD payments from multiple couriers, EasySell")}</li>
</ul>
"""
P2["cta"] = f"""<section class="section section--dark">
  <div class="wrap cta-band reveal">
    <h2 class="h2">Tired of checking this by hand?</h2>
    <p class="lead">I build courier systems around your store and your couriers' reports. The setup, timeline and pricing are all on one page.</p>
    <a class="btn btn--ondark btn--lg" href="{CS}">See how it works <span class="arw">→</span></a>
    <p class="cta-micro">Or <a href="{CS}#start" style="color:inherit;text-decoration:underline">tell me your problem</a> and pick a time to talk.</p>
  </div>
</section>
</main>"""
POSTS.append(P2)


# ---------------------------------------------------------------------------
# Post 3: Etsy leaves Marketplace Connect
# ---------------------------------------------------------------------------
SHOPB = "https://www.shopify.com/blog/etsy-and-shopify"
SHOPH = "https://help.shopify.com/en/manual/online-sales-channels/marketplaces/marketplace-connect"
SHOPM = "https://help.shopify.com/en/manual/migrating-to-shopify/migrating-from-etsy"
GEEK = "https://www.geekseller.com/blog/shopify-marketplace-connect-etsy/"
FIFT = "https://community.shopify.com/t/moving-etsy-off-marketplace-connect-one-stock-count-for-shopify-and-etsy-disclosure-we-build-fiftify/743192"
QSYNC = "https://quicksync.pro/blog/best-shopify-etsy-integration-apps/"
ETSY800 = "https://community.etsy.com/t5/Technical-Issues/Issue-with-Downloading-All-Listings-Limited-to-800-Items/m-p/147588682/highlight/true"
INV = "/services/inventory-sync/"
F_MATCH = '=IF(A2="","No SKU",SUMPRODUCT(--ISNUMBER(SEARCH(","&amp;SUBSTITUTE(A2," ","")&amp;",",","&amp;SUBSTITUTE(Etsy!$B$2:$B$2000," ","")&amp;","))))'
P3 = {
    "slug": "shopify-etsy-inventory-sync",
    "crumb": "Shopify and Etsy sync",
    "date": "2026-12-28",
    "image": SITE + "/assets/images/etsy-sync-cover.jpg",
    "video": ("etsy-shopify-sync-thumbnail.jpg", "etsy-shopify-sync-explained.mp4", "PT1M16S"),
    "title": "Shopify Etsy Inventory Sync: Marketplace Connect Is Ending",
    "h1": "Marketplace Connect is dropping Etsy. How to keep your stock in sync.",
    "meta": "Shopify Marketplace Connect ends Etsy support in January 2027. A free SKU check, how to switch apps safely, and a checklist to avoid selling twice.",
    "lead": "Shopify ends Etsy support in Marketplace Connect in January 2027. If that app keeps your two shops on the same stock count, here is what to do before it stops.",
    "keywords": ["shopify etsy inventory sync", "shopify marketplace connect etsy", "sync inventory between shopify and etsy", "etsy shopify integration", "shopify overselling"],
    "faq": [
        ("When does Shopify Marketplace Connect stop working with Etsy?", "Shopify says January 2027, without naming a day. App companies report 29 January, and one says a Shopify help article gives the 27th. Plan to be finished before 27 January, and check the notice in your own Shopify admin."),
        ("Can I still connect a new Etsy shop to Marketplace Connect?", "No. Shopify's help page says new Etsy connections can't be made. You need a different integration app."),
        ("Does Marketplace Connect still work with Amazon and eBay?", "Yes. Shopify's help page still lists Amazon and eBay, plus Walmart and Target Plus in the United States."),
        ("Will I lose my Etsy listings?", "Your listings live on Etsy, not in Shopify. What stops is the link between the two shops. Before you disconnect the old app, ask its support team whether disconnecting changes or ends any listing."),
        ("Do I need the same SKU on Shopify and Etsy?", "You should have it. Shopify's own guide says to give each variant a unique SKU and use the same one in both shops, because apps use it to match products."),
        ("Do I need a custom sync for Shopify and Etsy?", "Most shops don't. An app is enough for two shops with simple products. A custom sync makes sense when a warehouse, an ERP or shared parts also change your stock."),
    ],
}
TRACK = "https://community.shopify.com/t/568436"
OVERSOLD = "https://community.shopify.com/t/311671"
P3_VIDEO = """<figure class="post-video"><video controls playsinline preload="none" poster="/assets/video/etsy-shopify-sync-thumbnail.jpg"><source src="/assets/video/etsy-shopify-sync-explained.mp4" type="video/mp4"></video><figcaption>What is ending, and how to switch safely · 1 min 16 s</figcaption></figure>
<details class="transcript" style="margin:0 0 2rem"><summary style="cursor:pointer;font-weight:600">Read the video transcript</summary>
<p>You have one ring left. It sells on Etsy. An hour later, someone buys the same ring on your Shopify store. Now you owe a ring you don't have. For some shops, that's about to get more likely.</p>
<p>This is Shopify's own guide. Marketplace Connect will end Etsy support in January 2027. New Etsy connections are already closed. And this is what a broken sync looks like. An eBay seller using the same app wrote on Shopify's forum that they oversold three items in one week. They only had one of each.</p>
<p>So here's how to switch safely. First, check your SKUs. Put your Etsy listings and your Shopify products in one sheet. The formula in this post shows which ones match, which are missing, and which are used twice.</p>
<p>Second, pick an app that links the listings you already have. Ask if it can send tracking to Etsy, because Etsy limits who can. And turn stock sync off in the old app, before you turn it on in the new one.</p>
<p>Third, test one product. Change the quantity in Shopify, and time how long Etsy takes. Then watch your first real Etsy order. Shopify should drop by exactly one. Until that works, keep a few units off Etsy.</p>
<p>For most shops, an app is enough. But if a warehouse or an ERP also changes your stock, that's the kind of sync I build. I'm Taimoor. The full checklist is just below.</p></details>"""
P3["body"] = f"""
<p>If you sell on Shopify and Etsy through Marketplace Connect, you need another way to sync stock before the end of January. Match your SKUs first, connect a new app second, and hold back a little stock until you trust it. The steps are below, with a free spreadsheet check and a <a href="#checklist">checklist</a> at the end.</p>
{P3_VIDEO}

<h2>What Shopify has said so far</h2>
<p>Shopify's guide says Marketplace Connect takes no new Etsy connections, and that support for existing ones ends in January 2027 ({L(SHOPB, "Shopify")}). It tells current users to move to another app before then.</p>
<p>The exact day is less clear. App companies give {L(GEEK, "29 January")}. One of them says {L(FIFT, "a Shopify help article says the 27th")}. When I checked on 27 December, {L(SHOPH, "Shopify's main help page")} said new connections were closed but gave no end date for old ones.</p>
<p>So treat 27 January as your deadline and look for the notice in your own Shopify admin. Amazon and eBay are still on the app's list.</p>

<h2>What goes wrong when the sync stops</h2>
<p>Nothing breaks on the screen. Both shops keep taking orders. They just stop telling each other about them. Here is one product with one piece left:</p>
<div class="post-scroll"><table class="post-table">
<thead><tr><th>What happens</th><th>Etsy shows</th><th>Shopify shows</th><th>On your shelf</th></tr></thead>
<tbody>
<tr><td>Before the first sale</td><td>1</td><td>1</td><td>1</td></tr>
<tr><td>It sells on Etsy</td><td>0</td><td>1</td><td>0</td></tr>
<tr><td>It sells again on Shopify</td><td>0</td><td>0</td><td>You owe one</td></tr>
</tbody></table></div>
<p>Handmade and one-off sellers feel this first. With 200 pieces, a wrong count hides for weeks. With one piece, the next order is a refund.</p>
<p>It has happened with this app before, on eBay. In January 2025 a seller {L(OVERSOLD, "wrote on Shopify's forum")} that eBay sales had stopped lowering their Shopify stock. They oversold three items in one week, and had only one of each.</p>

<h2>Step 1: check that your SKUs match</h2>
<p>Do this before you install anything. Apps use the SKU to know that two listings are the same product. Shopify's advice is one unique SKU per variant, and the same SKU in both shops.</p>
<p>Download two files, one from each shop:</p>
<ul>
<li><b>From Etsy:</b> Shop Manager, Settings, Options, Download Data, then the CSV under Currently for Sale Listings (<a href="{SHOPM}" rel="noopener" target="_blank">Shopify's steps</a>).</li>
<li><b>From Shopify:</b> Products, Export, all products.</li>
</ul>
<p><b>The quick way:</b> add both files to <a href="{INV}sku-checker/">my free SKU checker</a>. It lists every SKU that is missing, used twice or spelled differently, and your files stay in your browser.</p>
<p><b>The spreadsheet way</b> works in Google Sheets or Excel. Make a tab called <b>Shopify</b> with your SKUs in column A. Make a tab called <b>Etsy</b> with the listing title in column A and the SKU column in column B. Start both from row 2.</p>
<p>There is a catch. Shopify gives every variant its own row. Etsy puts all the SKUs of one listing in a single cell, separated by commas. A normal lookup misses them, so put this in B2 of the Shopify tab and copy it down:</p>
<div class="formula" style="overflow-wrap:anywhere">{F_MATCH}</div>
<div class="post-scroll"><table class="post-table">
<thead><tr><th>Result</th><th>What it means</th><th>What to do</th></tr></thead>
<tbody>
<tr><td>1</td><td>Found once on Etsy</td><td>Nothing, this one is ready</td></tr>
<tr><td>0</td><td>Not on Etsy, or spelled differently</td><td>Fix it if you sell this item in both shops</td></tr>
<tr><td>2 or more</td><td>Several Etsy listings share this SKU</td><td>Give each product its own SKU, or make sure the app can handle shared stock</td></tr>
<tr><td>No SKU</td><td>The cell is empty in Shopify</td><td>Add a SKU, the same one in both shops</td></tr>
</tbody></table></div>
<p>Then put <code>=COUNTIF(A:A,A2)</code> in column C. Anything above 1 is a SKU you used twice inside Shopify. On the Etsy tab, filter column B for blanks to find listings with no SKU at all.</p>
<p>The formula reads the first 2,000 Etsy rows, so raise that number if you have more. Compare the row count with your live listings too. One seller reported that {L(ETSY800, "the download stopped at 800 listings")}.</p>

<h2>Step 2: pick the new app</h2>
<p>Shopify names three: CedCommerce, DPL and QuickSync. I haven't tested them side by side, so I won't rank them. One comparison lists monthly prices between about $9 and $99, but {L(QSYNC, "it is written by QuickSync")}, so check the current price in the Shopify App Store.</p>
<p>Ask each one these six questions. The answers tell you more than the star rating:</p>
<ol>
<li>Does stock move both ways, and for each variant?</li>
<li>How long after an Etsy sale does Shopify change?</li>
<li>Which Shopify location does it read?</li>
<li>What happens to stock when an order is cancelled or returned?</li>
<li>Can it mark Etsy orders as shipped and send the tracking number?</li>
<li>Does it link my existing Etsy listings, or create new ones?</li>
</ol>
<p>Don't skip the tracking question. Someone who works on an automation app {L(TRACK, "warned in December")} that Etsy lets only approved partners read buyer addresses and send tracking. Other apps may still sync your stock, but you would add the tracking yourself.</p>
<p>The last question matters most. You want it to link what you already have. A second copy of a listing starts without the first one's sales history, and it gives you one more number to keep right.</p>

<h2>Step 3: switch without selling twice</h2>
<ol>
<li><b>Write down today's stock.</b> Export it from both shops. If something goes wrong, this is what you go back to.</li>
<li><b>Hold some back.</b> List a few units less on Etsy than you have. For one-off pieces, sell them in one shop only until the switch is done.</li>
<li><b>Ask before you disconnect.</b> Check with Marketplace Connect support whether disconnecting changes any Etsy listing.</li>
<li><b>Don't let two apps set the same stock.</b> Turn off inventory sync in the old app before you turn it on in the new one.</li>
<li><b>Start with one product.</b> Link it, change the quantity by hand in Shopify, and time how long Etsy takes to follow.</li>
<li><b>Watch the first real Etsy order.</b> Shopify's stock should drop by exactly one. If it drops by two or not at all, stop and fix that before you link the rest.</li>
<li><b>Link everything else.</b> After a week with no mismatch, put the held-back units on sale.</li>
</ol>

<h2>If you can't switch in time</h2>
<p>You still have a safe option. Pick one shop for your low-stock items and hide them in the other. For everything else, split the stock. If you have 20, list 12 on Shopify and 8 on Etsy. You may sell out in one shop while the other still has some, but you won't sell the same piece twice.</p>
<p>Then update both counts once a day until the new app is running.</p>

<h2>App or custom sync?</h2>
<table class="post-table">
<thead><tr><th>Your shop</th><th>What I'd use</th></tr></thead>
<tbody>
<tr><td>Shopify and Etsy, you pack orders yourself</td><td>One of the apps above</td></tr>
<tr><td>A few one-off pieces</td><td>Sell each piece in one shop only. It's free.</td></tr>
<tr><td>A warehouse or ERP also changes your stock</td><td>A sync built around the system that holds the real count</td></tr>
<tr><td>Several products share the same parts</td><td>Check whether the app supports it. If not, a custom sync.</td></tr>
</tbody></table>
<p>I do all of this for a living. I'm Taimoor Ali. I set up the app and clean your SKUs for $199, and I build custom syncs from $699. You can read <a href="{INV}">how that works and what it costs</a>, or see <a href="/results/whispersheet/">a stock sync I built for about 23,000 SKUs</a>.</p>

<h2 id="checklist" style="scroll-margin-top:96px">The checklist</h2>
<p>Copy this into your notes and tick it off:</p>
<div class="formula msg">BEFORE 27 JANUARY 2027

[ ] Checked the Etsy notice in my Shopify admin
[ ] Downloaded my Etsy listings and Shopify products
[ ] Every variant has a SKU
[ ] The SKU is the same in both shops
[ ] No SKU is used for two different products
[ ] Saved today's stock from both shops
[ ] Asked what happens to my listings when I disconnect
[ ] Chose a new app that links existing listings
[ ] Asked if the new app sends tracking to Etsy
[ ] Listed a few units less on Etsy
[ ] Turned off inventory sync in the old app
[ ] Linked and tested one product
[ ] First real Etsy order lowered Shopify stock by one
[ ] Linked the rest
[ ] One week with no mismatch, held-back units on sale</div>

<h2>Common questions</h2>
<div class="faq">{"".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in P3["faq"])}</div>

<h2>Sources</h2>
<ul>
<li>{L(SHOPB, "Etsy and Shopify integration guide, Shopify")}</li>
<li>{L(SHOPH, "Marketplace Connect app, Shopify Help Center")}</li>
<li>{L(SHOPM, "Migrating from Etsy, Shopify Help Center")}</li>
<li>{L(GEEK, "Marketplace Connect is ending Etsy support, GeekSeller")} (sells a competing app)</li>
<li>{L(FIFT, "Moving Etsy off Marketplace Connect, Shopify Community")} (posted by the makers of Fiftify)</li>
<li>{L(TRACK, "What Etsy lets other apps do, Shopify Community")} (posted by someone who works on MESA, an automation app)</li>
<li>{L(OVERSOLD, "Marketplace Connect not syncing inventory, Shopify Community")}</li>
<li>{L(QSYNC, "Shopify Etsy integration apps compared, QuickSync")} (compares its own app)</li>
</ul>
"""
P3["cta"] = f"""<section class="section section--dark">
  <div class="wrap cta-band reveal">
    <h2 class="h2">Not sure your two shops will match?</h2>
    <p class="lead">Tell me what you sell and where your stock lives. If an app will do the job, I'll say so.</p>
    <a class="btn btn--ondark btn--lg" href="{INV}#start">Tell me your problem <span class="arw">→</span></a>
    <p class="cta-micro">Or <a href="{INV}sku-checker/" style="color:inherit;text-decoration:underline">check your SKUs free</a> first.</p>
  </div>
</section>
</main>"""
POSTS.append(P3)


def post_page(p):
    path = f"/blog/{p['slug']}/"
    url = SITE + path
    schema = [
        {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["h1"], "name": p["title"], "author": author,
         "publisher": {"@type": "Person", "name": "Taimoor Ali", "url": SITE + "/"}, "datePublished": p["date"], "dateModified": p["date"],
         "url": url, "mainEntityOfPage": url, "description": p["meta"], "keywords": ", ".join(p["keywords"]),
         "image": p.get("image") or SITE + "/assets/video/" + p["video"][0],
         **({"video": {"@type": "VideoObject", "name": p["h1"], "description": p["meta"], "thumbnailUrl": SITE + "/assets/video/" + p["video"][0],
                   "contentUrl": SITE + "/assets/video/" + p["video"][1], "uploadDate": p["date"] + "T00:00:00+05:00", "duration": p["video"][2]}} if p.get("video") else {})},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": p["h1"], "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]},
    ]
    main = f'''<main id="main"><section class="page-hero"><div class="wrap measure reveal">
    <div class="breadcrumb"><a href="/">Home</a> / <a href="/blog/">Blog</a> / {e(p["crumb"])}</div>
    <p class="eyebrow">Blog · Ecommerce operations</p>
    <h1 class="h1">{e(p["h1"])}</h1>
    <p class="lead">{e(p["lead"])}</p>
    <p class="post-meta">By <a href="/about/">Taimoor Ali</a> · {p["date"]}</p>
  </div></section><section class="section section--tight" style="padding-top:0"><div class="wrap measure">
    <div class="prose reveal">{p["body"]}</div>
  </div></section>{p.get("cta", CTA)}'''
    build(path, p["title"], p["meta"], schema, main, image=p.get("image") or SITE + "/assets/video/" + p["video"][0])


def index_page():
    cards = "".join(f'<a class="post-card" href="/blog/{p["slug"]}/"><p class="post-meta" style="margin:0">{p["date"]}</p><h2>{e(p["h1"])}</h2><p>{e(p["meta"])}</p></a>' for p in reversed(POSTS))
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
for p in POSTS:
    if "## Blog" in ll and f"/blog/{p['slug']}/" not in ll:
        ll = ll.rstrip() + f"\n- [{p['h1']}]({SITE}/blog/{p['slug']}/): {p['meta']}\n"
if "## Blog" not in ll:
    ll = ll.rstrip() + "\n\n## Blog\n" + "".join(f"- [{p['h1']}]({SITE}/blog/{p['slug']}/): {p['meta']}\n" for p in POSTS)
open(ll_path, "w", encoding="utf-8").write(ll)
print("built", len(POSTS), "posts")
