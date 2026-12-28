"""Builds /services/inventory-sync/sku-checker/ and patches the offer blocks into /services/inventory-sync/.
Run: python3 gen_sync.py   (safe to run again)"""
import re, json, html
R='public_html/'; S='https://taimoorproject.site'; U='/services/inventory-sync/'; T=U+'sku-checker/'
e=lambda x: html.escape(x,quote=False)
page=open(R+'services/inventory-sync/index.html').read()
def block(name,body): return f'<!--{name}-->{body}<!--/{name}-->'
def put(s,name,body,anchor,before=False):
    s=re.sub(rf'<!--{name}-->.*?<!--/{name}-->','',s,flags=re.S)
    assert s.count(anchor)==1,(name,s.count(anchor)); b=block(name,body)
    return s.replace(anchor,b+anchor if before else anchor+b)
def sub(s,a,b):
    if b in s: return s
    assert a in s,a[:70]; return s.replace(a,b)

# ---------- 1. the service page: free check, three offers, enquiry form ----------
page=page.replace('<p class="hero-price">App setup $199. Custom sync from $699.</p>','<p class="hero-price">From $2,000</p>')
page=sub(page,'<p class="hero-price">From $2,000</p>','<p class="hero-price">From $2,000</p><p style="margin-top:.35rem;color:var(--ink-soft)">Only need an app set up? <a href="#pricing" style="text-decoration:underline;text-underline-offset:3px">That\'s $199</a>.</p>')
page=sub(page,'<div class="hero-cta"><a class="btn btn--primary btn--lg" href="/book/">Book a Call <span class="arw">→</span></a></div>',
 f'<div class="hero-cta"><a class="btn btn--primary btn--lg" href="#start">Tell me your problem <span class="arw">→</span></a><a class="btn btn--ghost btn--lg" href="{T}">Check your SKUs free</a></div>')
page=page.replace('<div class="price price--side">From $199</div>','<div class="price price--side">From $2,000</div>')
page=sub(page,'<p class="price-note">Fixed-scope build, fixed quote before work starts</p>','<p class="price-note">App setup is $199, a two-way sync starts from $699. <a href="#pricing" style="text-decoration:underline;text-underline-offset:3px">See what each includes</a>.</p>')
old="Inventory sync builds start from $2,000 (USD). The final price depends on how many systems, locations and custom rules are involved, and you get a fixed quote before work starts."
new="Setting up a ready-made sync app and cleaning your SKUs costs $199 for one sales channel and up to 500 SKUs. A custom sync between Shopify and one other system starts from $699. A sync with an ERP, 3PL or several warehouses starts from $2,000. You get a fixed quote in US dollars before work starts."
page=page.replace(old,new); assert new in page
page=page.replace('"minPrice": "2000"','"minPrice": "199"')
offers=[
 ("Two shops, one app","SKU check and app setup","$199","one-time","For Shopify plus Etsy, eBay or Amazon, when a ready-made app is enough.",
  ["Every SKU checked and matched in both shops","Help choosing the app, its monthly fee is yours","Your existing listings linked, not copied","Tested with a real order before I hand over","One sales channel, up to 500 SKUs","30 days of fixes after handover"],"Best if you sell in two places and pack orders yourself.","SKU check and app setup"),
 ("No app fits","Custom two-way sync","From $699","one-time","Shopify plus one other system, such as a second store, a marketplace or Google Sheets.",
  ["Stock updates both ways, with your rules","Units held back where you want them","An alert when an update fails","A daily check that both sides still match","It runs in your accounts and you own it","30 days of fixes after handover"],"Best if an app keeps getting your count wrong.","Custom two-way sync"),
 ("More systems","ERP or warehouse sync","From $2,000","one-time","NetSuite, Cin7, Odoo, Epicor or a 3PL feeding your store and channels.",
  ["One system holds the real count","Several warehouses, stores or channels","Bundles and shared parts","Written rules for every conflict","Monitoring, documentation and handover"],"You get a fixed quote after the call.","ERP or warehouse sync")]
cards=''
for i,(n,h,p,u,d,l,m,plan) in enumerate(offers):
    cards+=f'<div class="lad-card{" feature" if i==1 else ""} reveal"><span class="lad-num">{n}</span><h3>{h}</h3><div class="price">{p}<span>{u}</span></div><p class="price-desc">{d}</p><ul class="price-list">'+''.join(f'<li>{x}</li>' for x in l)+f'</ul><p class="lad-meta">{m}</p><a class="btn btn--{"primary" if i==1 else "ghost"}" href="#start" data-plan="{plan}">Start with this <span class="arw">→</span></a></div>'
offer=f'''<section class="section section--surface" id="checker"><div class="wrap measure reveal"><h2 class="h2">Start with a free check.</h2>
<p class="lead" style="margin:.9rem 0 1.4rem">Sync apps use the SKU to match your products. Add two files and see which products are missing, used twice or spelled differently. The files stay in your browser.</p>
<a class="btn btn--primary btn--lg" href="{T}">Open the free SKU checker <span class="arw">→</span></a></div></section>
<section class="section" id="pricing"><div class="wrap"><div class="sec-head reveal"><h2 class="h2">How much does it cost?</h2><p class="lead">One-time prices in US dollars. You know the full price before we start.</p></div><div class="ladder">{cards}</div>
<p style="margin-top:1.8rem;color:var(--ink-soft);max-width:46rem">Outside costs are app fees or hosting, paid by you directly. Some marketplaces must approve API access for a custom sync. If yours does, I tell you before you pay anything.</p></div></section>'''
page=put(page,'OFFER',offer,'<section class="section section--paper2">',before=True)

# ---------- guide sections: ERP sync, stock states, testing, API deadline ----------
AP='style="text-decoration:underline;text-underline-offset:3px"'
def A(h,t): return f'<a href="{h}" {AP}'+(' rel="noopener" target="_blank"' if h.startswith('http') else '')+f'>{t}</a>'
guide=f'''<section class="section" id="erp-sync"><div class="wrap measure"><div class="prose reveal">
<h2>How a Shopify ERP inventory sync works</h2>
<p>Stock moves in two directions. Sales go from Shopify to the ERP. The real count goes from the ERP to Shopify. A third step checks both sides, because updates sometimes go missing.</p>
<div style="overflow-x:auto"><table class="post-table" style="width:100%;border-collapse:collapse"><thead><tr><th>What happens</th><th>Which way it goes</th><th>When</th></tr></thead><tbody>
<tr><td>A customer orders</td><td>Shopify tells the ERP to reserve the stock</td><td>Within seconds, by webhook</td></tr>
<tr><td>The warehouse receives or counts stock</td><td>The ERP sends the new number to Shopify</td><td>As it happens, or every few minutes</td></tr>
<tr><td>An update fails</td><td>It waits in a queue and is tried again. You get an alert.</td><td>Right away</td></tr>
<tr><td>Both sides are compared</td><td>Differences go on a list, or are corrected by your rules</td><td>Once a day</td></tr>
</tbody></table></div>
<p>I have connected Shopify with {A("/services/shopify-netsuite-integration/","NetSuite")}, {A("/services/shopify-cin7-integration/","Cin7")}, {A("/services/shopify-odoo-integration/","Odoo")} and {A("/services/shopify-epicor-integration/","Epicor")}. For {A("/results/northlane-apparel-shopify-cin7-inventory-sync/","Northlane Apparel")}, the stock numbers had drifted because the same product was coded differently in two systems. I fixed the SKU map first, then the sync.</p>
<h2>Which number should you sync?</h2>
<p>Shopify keeps several counts for each product at each location. Mixing them up is an easy way to sell the same unit twice.</p>
<ul><li><strong>On hand.</strong> Everything physically there, including units already sold but not shipped.</li><li><strong>Committed.</strong> Units in open orders.</li><li><strong>Available.</strong> What you can still sell. Your shop and marketplaces should show this one.</li></ul>
<p>If the ERP sends on hand into the available field, units that are already sold go back on sale. If you sell quickly in several places, also hold a few units back. {A("/blog/shopify-etsy-inventory-sync/","The Etsy guide")} shows how to split stock between two shops.</p>
<h2>How to test an inventory sync before you trust it</h2>
<p>Run these on one product first, and write down what both systems show each time:</p>
<ul><li>Sell one unit. Both sides drop by exactly one.</li><li>Cancel the order. The unit comes back once, not twice.</li><li>Refund it with and without restocking.</li><li>Sell the last unit in two places at the same minute.</li><li>Change the count by hand in Shopify. Does the sync keep it, or overwrite it?</li><li>Switch the connection off for ten minutes, sell something, then switch it on. The missed sale should catch up.</li><li>Sell a bundle. Every part should drop.</li></ul>
<p>Check your SKUs before any of this. {A(T,"The free SKU checker")} finds the ones that won't match.</p></div></div></section>
<section class="section section--surface" id="api-2027"><div class="wrap measure"><div class="prose reveal"><h2>Have a custom sync already? Check it before 16 January 2027.</h2>
<p>Shopify retires version 2026-01 of its API in January 2027. {A("https://community.shopify.com/t/heads-up-2026-01-ends-jan-16-check-your-backend-urls-not-just-shopify-app-toml/744704","Developers report the date as 16 January")}. After that, {A("https://shopify.dev/docs/api/usage/versioning","Shopify answers old apps with the next version")}, 2026-04. That version {A("https://shopify.dev/changelog/release-notes/2026-04","has new rules for stock updates")}, and code that doesn't follow them can fail.</p>
<p>This has been tested. The developers of an open-source Odoo connector tried their old stock update on 2026-04, and {A("https://github.com/OCA/connector-shopify/pull/75","every one failed")} until they fixed it.</p>
<p>Ask whoever built your sync these three questions:</p>
<ul><li>Which Shopify API version does it use? Anything called 2026-01 or older needs a look.</li><li>Do its stock updates send <code>changeFromQuantity</code> and an <code>@idempotent</code> key?</li><li>Who gets an alert if stock stops updating?</li></ul>
<p>App Store apps are the app maker's job. This is about syncs built for you, including ones made in n8n or Make with their own API calls.</p>
<a class="btn btn--primary" href="#start" data-plan="Check my existing sync">Ask me to check yours <span class="arw">→</span></a></div></div></section>'''
page=put(page,'GUIDE',guide,'<section class="section section--surface"><div class="wrap measure reveal">\n    <p class="eyebrow">Questions</p>',before=True)
page=re.sub(r'<!--CSSG-->.*?<!--/CSSG-->','',page,flags=re.S).replace('</head>','<!--CSSG--><style>.post-table th,.post-table td{text-align:left;vertical-align:top;padding:.8rem 1rem .8rem 0;border-bottom:1px solid var(--line);color:var(--ink-soft);min-width:9rem}.post-table{margin-bottom:1.4rem}@media(max-width:640px){#erp-sync thead{display:none}#erp-sync tr{display:block;padding:.8rem 0;border-bottom:1px solid var(--line)}#erp-sync td{display:block;border:0;padding:.1rem 0}#erp-sync td:first-child{font-weight:600;color:var(--ink)}}.post-table th{color:var(--ink);font-weight:600}#erp-sync,#api-2027{scroll-margin-top:88px}</style><!--/CSSG--></head>',1)

cal=re.search(r'<script>\n\(function\(\)\{.*?</script>',open(R+'custom-systems/courier-system/index.html').read(),re.S)[0]
js=cal.replace('"Courier system"','"Inventory sync"').replace('"Orders per month: "+$("cpcOrders").value','"SKUs: "+$("cpcOrders").value').replace('"Country and couriers: "+($("cpcCouriers")','"Channels and systems: "+($("cpcCouriers")')
js=js.replace('var $=function(i){return document.getElementById(i)},loaded=false;','var $=function(i){return document.getElementById(i)},loaded=false;\n  try{var sk=sessionStorage.getItem("skuCheck");if(sk&&!$("cpcNote").value){$("cpcNote").value=sk;if(!sessionStorage.getItem("skuBig"))$("cpcPlan").value="SKU check and app setup"}}catch(x){}')
assert js.count('SKUs: "')==1 and 'Channels and systems' in js and 'skuCheck' in js
opt=lambda xs:''.join(f'<option>{x}</option>' for x in xs)
form=f'''<style>#start,#pricing,#checker{{scroll-margin-top:88px}}@media(max-width:760px){{#cpcForm .btn{{width:100%;justify-content:center}}}}#cpcForm .btn--lg{{padding-inline:1.3em}}</style>
<section class="section" id="start"><div class="wrap book-grid"><div class="reveal"><h2 class="h2" style="margin-bottom:1rem">What's going wrong with your stock?</h2><p class="lead">Write it the way you'd say it. Then pick a time, and we'll start from your problem.</p><ul class="expect"><li>30-minute call, free.</li><li>If an app will do the job, I'll say so.</li><li>You leave with a price and a next step.</li></ul></div>
<form class="form-card reveal" id="cpcForm"><div class="field"><label for="cpcPlan">What are you looking for?</label><select id="cpcPlan">{opt(["Not sure yet"]+[o[7] for o in offers]+["Check my existing sync"])}</select></div>
<div class="field"><label for="cpcOrders">How many SKUs do you have?</label><select id="cpcOrders">{opt(["Under 100","100 to 500","500 to 5,000","More than 5,000"])}</select></div>
<div class="field"><label for="cpcCouriers">Where do you sell, and what holds your stock count?</label><input id="cpcCouriers" maxlength="150" autocomplete="off" placeholder="Example: Shopify, Etsy and a Google Sheet"></div>
<div class="field"><label for="cpcNote">What is the real problem?</label><textarea id="cpcNote" required maxlength="1000" rows="5" placeholder="Example: we sell one-off pieces on Shopify and Etsy, and the same item sold twice last month."></textarea></div>
<div class="hero-cta" style="margin-top:.4rem"><button class="btn btn--primary btn--lg" type="submit">Pick a meeting time <span class="arw">→</span></button><button class="btn btn--ghost btn--lg" type="button" id="cpcMail">Email me instead</button></div>
<p class="form-note" id="cpcMsg" role="status">Your note goes with the booking, so I read it before we talk.</p></form></div>
<div class="wrap" id="cpcCalWrap" hidden><h3 class="h3" id="cpcCalHead" tabindex="-1" style="margin:3rem 0 1rem">Pick a time</h3><div id="cpcCal" style="min-height:640px"></div><p class="form-note">Calendar not loading? <a class="textlink" href="/book/">Open the booking page <span class="arw">→</span></a></p></div></section>'''
m=re.search(r'<section class="section section--dark">\n  <div class="wrap cta-band reveal">.*?</section>\n',page,re.S)
if m: page=page.replace(m[0],'<!--START--><!--/START-->\n')
page=re.sub(r'<!--START-->.*?<!--/START-->',lambda _:block('START',form+js),page,flags=re.S); assert 'id="start"' in page
open(R+'services/inventory-sync/index.html','w').write(page)

# ---------- 2. the free SKU checker ----------
title="Free Shopify SKU Checker for Etsy, eBay & Amazon | Taimoor Ali"
desc="Compare your Shopify products with your Etsy, eBay or Amazon listings. See which SKUs are missing, used twice or spelled differently. Free, no sign-up."
faq=[("Is the SKU checker free?","Yes. There is no sign-up and no limit on how often you use it."),
 ("Do you see my product files?","No. The files are read inside your browser and are not sent to me or anyone else."),
 ("Why do my SKUs need to match?","Sync apps use the SKU to know that two listings are the same product. If the SKU is missing, repeated or spelled differently, the app can link the wrong items or skip them, and the stock count goes wrong."),
 ("Can two products share one SKU?","Only if they really share the same stock, and only if your sync app supports it. If they are different products, give each one its own SKU."),
 ("Does it work with eBay and Amazon files?","Yes, if the report has a SKU column. It reads comma, tab and semicolon separated files, and column names such as Custom label (SKU) and seller-sku."),
 ("Does it change anything in my shop?","No. It only reads the two files and shows you a list. You make the changes yourself, or ask me to do it.")]
schema=[{"@context":"https://schema.org","@type":"WebApplication","name":"Shopify SKU checker","url":S+T,"description":desc,"applicationCategory":"BusinessApplication","operatingSystem":"Any","browserRequirements":"Requires JavaScript","isAccessibleForFree":True,"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"featureList":["Finds SKUs missing from Etsy, eBay or Amazon","Finds SKUs used twice","Finds SKUs spelled differently","Compares stock counts","Exports the list as CSV"],"creator":{"@type":"Person","@id":S+"/#person","name":"Taimoor Ali","url":S+"/about/"}},
 {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]},
 {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":S+u} for i,(n,u) in enumerate([("Home","/"),("Services","/services/"),("Inventory Sync",U),("SKU checker",T)])]}]
t=re.sub(r'<!--CSSG-->.*?<!--/CSSG-->','',page,flags=re.S)
t=re.sub(r'<title>.*?</title>',lambda _:f'<title>{e(title)}</title>',t)
for pat in [r'(<meta name="description" content=")[^"]*',r'(<meta property="og:description" content=")[^"]*',r'(<meta name="twitter:description" content=")[^"]*']: t=re.sub(pat,lambda m:m[1]+desc,t)
for pat in [r'(<meta property="og:title" content=")[^"]*',r'(<meta name="twitter:title" content=")[^"]*']: t=re.sub(pat,lambda m:m[1]+e(title),t)
t=t.replace(f'<link rel="canonical" href="{S+U}">',f'<link rel="canonical" href="{S+T}">').replace(f'<meta property="og:url" content="{S+U}">',f'<meta property="og:url" content="{S+T}">')
t=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda _:'<script type="application/ld+json">'+json.dumps(schema)+'</script>',t,count=1,flags=re.S)
main=open('sku_checker_main.html').read().replace('{{FAQ}}',''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in faq))
t=re.sub(r'<main id="main">.*?</main>',lambda _:main,t,flags=re.S)
import os; os.makedirs(R+T.strip('/'),exist_ok=True); open(R+T.strip('/')+'/index.html','w').write(t)
print('ok')

# ---------- plain-text copy for AI crawlers (same method as aeo.py) ----------
import glob
def text_of(f):
    x=open(f).read(); x=re.search(r'<main[^>]*>(.*?)</main>',x,re.S)[1]
    x=re.sub(r'<(script|style|form)[^>]*>.*?</\1>','',x,flags=re.S); x=re.sub(r'<section class="section section--dark">.*?</section>','',x,flags=re.S)
    x=re.sub(r'<(h1|h2|h3|h4|summary)[^>]*>','\n\n## ',x); x=re.sub(r'<(p|li|div)[^>]*>','\n',x); x=html.unescape(re.sub(r'<[^>]+>','',x))
    return re.sub(r'\n\s*\n+','\n\n',re.sub(r'[ \t]+',' ',x)).strip()
g=lambda p: sorted(x[len(R):] for x in glob.glob(R+p,recursive=True))
pages=['about/index.html','services/index.html']+[x for x in g('services/**/index.html') if x!='services/index.html']+g('custom-systems/index.html')+g('custom-systems/courier-system/index.html')+g('results/*/index.html')+g('blog/*/index.html')
full=(open(R+'llms.txt').read().strip()+'\n\n# Full page content\n'+''.join(f'\n\n---\nSource: {S}/{p[:-10]}\n\n'+text_of(R+p) for p in pages if '</main>' in open(R+p).read())+'\n')
open(R+'llms-full.txt','w').write(full)

# ---------- 3. sitemap ----------
import datetime
d=datetime.date.today().isoformat(); sm=open(R+'sitemap.xml').read()
sm=re.sub(rf'(<loc>{re.escape(S+U)}</loc><lastmod>)[^<]*',lambda m:m[1]+d,sm); sm=re.sub(rf'(<loc>{re.escape(S)}/custom-systems/</loc><lastmod>)[^<]*',lambda m:m[1]+d,sm)
if S+T not in sm: sm=sm.replace('</urlset>',f'<url><loc>{S+T}</loc><lastmod>{d}</lastmod></url></urlset>')
open(R+'sitemap.xml','w').write(sm)
