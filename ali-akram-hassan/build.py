#!/usr/bin/env python3
"""
Regenerates ali-akram-hassan/index.html from the DATA block below.

To change a price or add a treatment: edit DATA, run `python3 build.py`, push.
(Python 3 only, no packages. The site itself is plain static files.)

Each service is (arabic name, number, unit) where unit is "SP" or "$".
Use {DNA} inside a name to get the LTR "DNA" token right inside Arabic text.
"""
import html, json, pathlib

HERE = pathlib.Path(__file__).parent
URL = "https://pricelists.colartdigitalmarketingagency.com/ali-akram-hassan/"

DATA = [
    {
        "id": "skin", "icon": "sparkle", "title": "قسم البشرة", "en": "Skin Section",
        "groups": [
            {"title": None, "services": [
                ("تنظيف البشرة العميق الهايدرافيشل", 1000, "SP"),
                ("ديرمابن مع ميزو", 1500, "SP"),
                ("ديرمابن مع ميزو وبلازما", 2000, "SP"),
                ("ميزو علاجي لأي حالة", 1200, "SP"),
                ("ميزو شعر", 1500, "SP"),
                ("ميزو هالات", 2000, "SP"),
                ("ميزو إذابة", 1500, "SP"),
            ]},
        ],
    },
    {
        "id": "injections", "icon": "drop", "title": "الحقنات", "en": "Injections",
        "groups": [
            {"title": "البوتوكس والفيلر", "services": [
                ("بوتوكس نيروكسين", 29, "$"),
                ("بوتوكس ديسبورت", 43, "$"),
                ("بوتوكس نابوتا", 65, "$"),
                ("فيلر بونيتا", 26, "$"),
                ("فيلر أيلاستي", 26, "$"),
                ("فيلر ريفولاكس", 56, "$"),
            ]},
            {"title": "إبر النضارة", "services": [
                ("إبرة نضارة هيارون", 16, "$"),
                ("إبرة نضارة كيارا", 30, "$"),
                ("إبرة نضارة {DNA} سالمون", 62, "$"),
                ("إبرة نضارة إيجال", 87, "$"),
                ("إبرة نضارة الديفا", 193, "$"),
            ]},
        ],
    },
]

e = html.escape
ICONS = {
    "sparkle": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2l1.9 5.6L19.5 9.5l-5.6 1.9L12 17l-1.9-5.6L4.5 9.5l5.6-1.9L12 2zm7 11l.9 2.6 2.6.9-2.6.9L19 20l-.9-2.6-2.6-.9 2.6-.9L19 13zM5 14l.7 2 2 .7-2 .7L5 19.4l-.7-2-2-.7 2-.7L5 14z"/></svg>',
    "drop": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2.5c3.6 4.2 6.5 7.7 6.5 11.3A6.5 6.5 0 0 1 12 20.3a6.5 6.5 0 0 1-6.5-6.5C5.5 10.2 8.4 6.7 12 2.5zm-2.2 11.6a.9.9 0 0 0-.9 1.1 3.3 3.3 0 0 0 2.7 2.6.9.9 0 1 0 .3-1.8 1.5 1.5 0 0 1-1.2-1.2.9.9 0 0 0-.9-.7z"/></svg>',
}

def name_html(n):
    return e(n).replace("{DNA}", "<bdi>DNA</bdi>")

def price_html(num, unit):
    if unit == "$":
        return f'<span class="price" dir="ltr"><span class="num">{num}</span><small>$</small></span>'
    return f'<span class="price" dir="ltr"><span class="num">{num}</span> <small>{unit}</small></span>'

nav = "".join(f'<a href="#{s["id"]}" class="tab" data-target="{s["id"]}">{e(s["title"])}</a>' for s in DATA)

sections = ""
for i, s in enumerate(DATA, 1):
    body = ""
    for g in s["groups"]:
        if g["title"]:
            body += f'      <h3 class="group">{e(g["title"])}</h3>\n'
        rows = "".join(
            f'        <li class="row"><span class="svc">{name_html(n)}</span>{price_html(p, u)}</li>\n'
            for n, p, u in g["services"]
        )
        body += f'      <ul class="rows">\n{rows}      </ul>\n'
    sections += f'''    <section class="cat" id="{s["id"]}" aria-labelledby="{s["id"]}-h">
      <header class="cat-head">
        <span class="cat-icon">{ICONS[s["icon"]]}</span>
        <div>
          <h2 class="cat-title" id="{s["id"]}-h">{e(s["title"])}</h2>
          <p class="cat-en">{e(s["en"])}</p>
        </div>
      </header>
{body}    </section>

'''

# ---- JSON-LD (USD offers only; SP prices go in the description because the currency isn't confirmed)
catalog = []
for s in DATA:
    items = []
    for g in s["groups"]:
        for n, p, u in g["services"]:
            clean = n.replace("{DNA}", "DNA")
            if u == "$":
                items.append({"@type": "Offer", "price": f"{p:.2f}", "priceCurrency": "USD",
                              "itemOffered": {"@type": "Service", "name": clean}})
            else:
                items.append({"@type": "Offer",
                              "itemOffered": {"@type": "Service", "name": clean, "description": f"Price: {p} SP"}})
    catalog.append({"@type": "OfferCatalog", "name": s["title"], "itemListElement": items})

ld = json.dumps({
    "@context": "https://schema.org",
    "@type": "MedicalBusiness",
    "@id": URL + "#business",
    "name": "Specialist Ali Akram Hassan",
    "alternateName": ["Dr. Ali Akram Hassan", "Shine with Dr. Shine"],
    "description": "Non-surgical cosmetic surgery: skin treatments, mesotherapy, skin-booster injections, botox and fillers. Digital price list.",
    "url": URL,
    "image": URL + "assets/img/og-image.jpg",
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Price List", "itemListElement": catalog},
}, ensure_ascii=False, indent=2).replace("</", "<\\/")

TITLE = "Dr. Ali Akram Hassan | Price List | Non-Surgical Cosmetic Surgery"
DESC = "Price list of Specialist Ali Akram Hassan, non-surgical cosmetic surgery: skin treatments, mesotherapy, skin-booster injections, botox and fillers."

page = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(TITLE)}</title>
<meta name="description" content="{e(DESC)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#f6f3f3">
<link rel="canonical" href="{URL}">

<meta property="og:type" content="website">
<meta property="og:title" content="{e(TITLE)}">
<meta property="og:description" content="{e(DESC)}">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{URL}assets/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Specialist Ali Akram Hassan, non-surgical cosmetic surgery">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(TITLE)}">
<meta name="twitter:description" content="{e(DESC)}">
<meta name="twitter:image" content="{URL}assets/img/og-image.jpg">

<link rel="icon" type="image/png" href="assets/img/favicon.png">
<link rel="apple-touch-icon" href="assets/img/favicon-192.png">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@400;500;700;800&family=Playfair+Display:wght@500;600;700&display=swap" rel="stylesheet">

<link rel="stylesheet" href="style.css">

<script type="application/ld+json">
{ld}
</script>
</head>
<body>
<div class="progress" id="progress" aria-hidden="true"></div>

<header class="site-header">
  <a href="#top" aria-label="Specialist Ali Akram Hassan"><img src="assets/img/logo-mark.png" alt="" width="700" height="618"></a>
</header>

<main id="top">

  <section class="hero">
    <div class="hero-glow" aria-hidden="true"></div>
    <div class="wrap">
      <h1 class="sr-only">Specialist Ali Akram Hassan &mdash; Non-Surgical Cosmetic Surgery &mdash; Price List</h1>
      <img class="hero-logo" src="assets/img/logo-full.png" alt="Specialist Ali Akram Hassan, non-surgical cosmetic surgery" width="900" height="845" fetchpriority="high">
      <p class="eyebrow">Price List</p>
      <p class="hero-title">Shine with Dr.&nbsp;Shine</p>
      <p class="hero-ar">قائمة الأسعار</p>
    </div>
  </section>

  <nav class="tabs" aria-label="أقسام القائمة">
    <div class="tabs-inner">{nav}</div>
  </nav>

  <div class="wrap prices" id="prices">
{sections}  </div>

</main>

<footer class="site-footer">
  <div class="wrap">
    <img class="foot-mark" src="assets/img/logo-mark.png" alt="" width="700" height="618">
    <p class="foot-name">SPECIALIST ALI HASSAN</p>
    <p class="credits" dir="ltr">Structured by <a href="https://colartdigitalmarketingagency.com/" target="_blank" rel="noopener">Colart Digital Marketing Agency</a><span class="sep">&middot;</span>Hosted by <a href="https://pricelists.colartdigitalmarketingagency.com/" target="_blank" rel="noopener">Price Lists by Colart</a></p>
  </div>
</footer>

<script src="app.js" defer></script>
</body>
</html>
'''
(HERE / "index.html").write_text(page, encoding="utf-8")
print("index.html written:", len(page), "bytes;", sum(len(g["services"]) for s in DATA for g in s["groups"]), "services")
