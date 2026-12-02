#!/usr/bin/env python3
"""Builds index.html and the city pages from the data below.

Edit prices, packages, FAQs or cities here, then run:  python3 tools/build.py
Booking link, phone and Instagram live in assets/site.js.
"""
from html import escape as e
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.glosslinetx.com"

SIZES = ["Small car", "Mid-size SUV", "3rd-row SUV / truck", "Minivan"]

# The four packages, in the order shown on the site.
PACKAGES = [
    dict(name="Express Detail", what="A quick refresh inside and out for a car that's already in good shape.",
         prices=["99.99", "119.99", "139.99", "159.99"],
         items=["Quick dusting", "Vacuum (trunk not included)", "Hand wash", "Tire shine", "Windows inside and out"]),
    dict(name="Wash & Wax", what="Exterior only. A premium hand wash finished with wax.",
         prices=["119.99", "139.99", "169.99", "189.99"],
         items=["Premium hand wash", "Spray wax", "Wheels and wheel wells detailed", "Tire shine", "Exterior windows", "Door jambs detailed"]),
    dict(name="Interior Only", what="Everything inside deep cleaned. No exterior work.",
         prices=["169.99", "199.99", "239.99", "279.99"],
         items=["Panels, dash and console dusted", "Dashboard UV protectant", "Compressed-air blowout of cupholders and crevices",
                "Full interior vacuum", "Leather seats exfoliated", "Floor mats cleaned", "Interior windows"]),
    dict(name="Deluxe Detail", what="Our full makeover inside and out, headliner and sun visors included.",
         prices=["259.99", "299.99", "349.99", "399.99"], feat="Most booked",
         items=["Panels, dash and console dusted", "Compressed-air blowout of cupholders and crevices",
                "Full interior vacuum", "Headliner and sun visors cleaned", "Leather seats exfoliated",
                "Windows inside and out", "Premium hand wash", "Bug and grime removal", "Wheels and wheel wells detailed",
                "Tire shine", "Door jambs cleaned"]),
]
# Add-ons. "no": packages it can't be added to. "inc": packages that already include it.
# "group": only one add-on per group can be picked.
ADDONS = [
    dict(id="shampoo", name="Seat shampoo", price=50, what="Deep extraction of the seats to lift stains and odors.",
         no=["Wash & Wax"]),
    dict(id="pet-light", name="Light pet hair removal", price=35, what="For a little fur on the seats and carpet.",
         no=["Wash & Wax"], group="pet"),
    dict(id="pet-heavy", name="Heavy pet hair removal", price=75, what="For fur that's woven deep into carpets and seats.",
         no=["Wash & Wax"], group="pet"),
    dict(id="headliner", name="Headliner & sun visors", price=20, what="The roof liner and visors gently cleaned.",
         no=["Wash & Wax"], inc=["Deluxe Detail"]),
    dict(id="clay", name="Clay bar", price=50, what="Pulls bonded grime out of the paint so it feels smooth.",
         no=["Interior Only"]),
    dict(id="wax", name="Hand wax", price=50, what="A hand-applied wax for deeper, longer-lasting shine.",
         no=["Interior Only"]),
    dict(id="leather", name="Leather conditioner", price=50, what="Conditions leather seats to keep them soft and stop cracking.",
         no=["Wash & Wax"]),
    dict(id="mess", name="My car is a hot mess", price=50, what="Extra time for heavy trash, crumbs, sand or clutter.",
         no=["Wash & Wax"]),
    dict(id="sameday", name="Same-day detailing", price=30, what="Need it today? We'll fit you in the same day when a spot is open."),
    dict(id="jambs", name="Dirty door jambs", price=15, what="Built-up dirt cleaned out of the door jambs.",
         inc=["Wash & Wax", "Deluxe Detail"]),
]
# Membership: (vehicle group, monthly plan price, every-2-weeks plan price, featured)
PLANS = [("Cars & small SUVs", 109, 199, False), ("Tahoes & trucks", 129, 229, True), ("Minivans", 149, 259, False)]
MEMBER_PERKS = [("Priority scheduling", "Members get first pick of times."),
                ("15% off add-ons", "Pet hair, shampoo, clay bar and more at member pricing."),
                ("$99 sign-up fee", "One time, when you join. It covers the extra work of getting your car to a maintained level on the first visit. Waived with the free coating offer."),
                ("3-month minimum", "Then month to month. Cancel any time after that.")]

BA = [  # (file stem, caption)
    ("console-glossy", "Console and cupholders"),
    ("seat-tan", "Cloth seat, stain removal"), ("console", "Center console"),
    ("stained-bench", "Rear bench shampoo"), ("pet-hair", "Pet hair removal"),
    ("cupholders", "Cupholders and storage"), ("cloth-seat", "Water stains lifted"),
    ("rear-bench", "Back seat shampoo"), ("leather-bench", "Leather and carpet"),
]
HERO_BA = [("stained-bench", "Rear bench shampoo"), ("pet-hair", "Pet hair removal"), ("seat-tan", "Cloth seat, stain removal")]
WORK = [("lambo-interior", "Glossline technician detailing the orange and black interior of a Lamborghini Huracan"), ("045", "Green BMW M4 after a wash and wax"), ("066", "Blue Corvette Stingray, freshly detailed"),
        ("071", "White Mercedes G-Wagon after a full detail"), ("098", "Black Rolls-Royce Ghost, detailed"),
        ("049", "Lime green Lamborghini Huracan, detailed"), ("099", "Black Mercedes G-Wagon after a detail"),
        ("062", "Blue McLaren 720S with doors up"), ("096", "Black Lamborghini Urus, detailed"),
        ("114", "Silver BMW 8 Series after a wash"), ("003", "White BMW X7 after a full detail"),
        ("039", "White Jaguar F-Type, detailed"), ("080", "Red Ford Explorer after a wash and wax")]
REVIEWS = [  # real Google reviews (excerpts), CarPlay Mobile Detailing listing
    ("Catelyn A.", "Ehis was amazing! He answered all of my questions, explained everything in detail, and made the entire process so easy. And let me tell you, my car looked ABSOLUTELY IMPECCABLE when they were done!! … If you’re thinking about getting your vehicle detailed, DO IT and book with Ehis!"),
    ("Gabrielle S.", "I texted them around 6:00 AM looking for a detailing so I could sell a car. They responded around 7:00 and were there at 8:00 ready to go. The car looked shiny and as new as it could possibly look."),
    ("Junior B.", "I got the wash and wax package, and I honestly can’t believe how good my car looks. The paint looks brand new again, and the shine is incredible. You can tell they really took their time instead of rushing through it."),
    ("Celene R.", "They arrived on time and showed excellent attention to detail from start to finish. Professional, friendly and highly skilled. … Left my car looking brand new."),
    ("Jason L.", "They scheduled me the next day, came out and did a bang up job. I couldn’t be more pleased driving my new clean truck. I highly recommend them."),
]
GOOGLE_REVIEWS_URL = "https://www.google.com/maps/place/CarPlay+Mobile+Detailing/@30.0136356,-95.5983078,17z/data=!4m8!3m7!1s0x8640d3f2c222a123:0x294eb048f10cd3d!8m2!3d30.0136356!4d-95.5983078!9m1!1b1"
FAQS = [
    ("What is the final price of my detail?",
     "It depends on the size and condition of your vehicle. When our technician arrives they'll look over the whole vehicle and confirm the final price before any work starts. Want an accurate number ahead of time? Send us photos of the interior and exterior."),
    ("How long does it take?",
     "Most full details take 2 to 3 hours. A vehicle in rough shape can take 4 to 5. We'll tell you the expected time after we inspect it, before we start cleaning."),
    ("Which package is right for me?",
     "If your car is fairly new and just needs a refresh, the Express Detail is enough. If only the outside or the inside needs work, choose Wash & Wax or Interior Only. If there are kids, pets or stains involved, or you're selling, trading in or giving it as a gift, the Deluxe Detail is the one. It covers the whole vehicle inside and out, including the headliner and sun visors. Need a little extra? Add seat shampoo, leather conditioner, pet hair removal, a clay bar or hand wax to your package."),
    ("Why does it cost more than a car wash?",
     "We take as long as the car needs. If it can be cleaned, we clean it, getting into every crack and crevice, which is also why our details last. If you're after a quick 30-minute, $50 clean, we're probably not the right fit. If you want your car looking new again, you're in the right place."),
    ("Can a detail help when I sell or trade in my car?",
     "Yes. A car detailed to showroom condition shows fewer flaws, which can help you get a better offer from a buyer or dealership."),
    ("Do I need to provide water or electricity?", "No. We bring our own water and power, so all we need is access to the vehicle."),
    ("Do I need to be home during the detail?", "No. Contactless detailing is available. Just tell us how we'll get to the vehicle when you book, and we'll let you know when it's done."),
    ("How do I book?", "All bookings are made online. Choose your package, vehicle size, add-ons and a time, and you'll get a confirmation right away. Need a price first? Use the custom quote form."),
    ("Do I pay before or after?", "After. You pay once the appointment is finished."),
    ("Do you offer multi-car discounts?", "Yes, we do. Let us know how many vehicles when you book."),
    ("Will you come to my location?",
     "Yes. We service Spring, Tomball, Cypress, Houston (including River Oaks, Memorial, the Heights and City Centre), Willowbrook, Cypresswood and Louetta, plus Magnolia, The Woodlands, Katy, Humble, Sugar Land and Pearland. Our technicians arrive fully equipped."),
    ("Is there a travel fee?",
     "Only for Magnolia, The Woodlands, Katy, Humble, Sugar Land and Pearland, which are outside our main area. It's $50 per visit, and it's waived when you book 2 or more vehicles. Everywhere else, there's no travel fee."),
    ("Do you offer same-day service?", "Yes. Same-day detailing is a $30 add-on. Book online and add same-day detailing, and we'll fit you in the same day when a spot is open."),
    ("How does the membership work?",
     "Choose a monthly visit or a visit every two weeks. Monthly plans start at $109 a month, and every-2-weeks plans at $199 a month, depending on vehicle size. There's a one-time $99 sign-up fee, then we keep the car at a maintained level. Members get priority scheduling and 15% off add-ons. There's a 3-month minimum, then it's month to month. Sign up for the every-2-weeks plan with a 12-month commitment and we'll add a free 5-year ceramic coating and waive the sign-up fee."),
    ("Is this still CarPlay Mobile Detailing?", "Yes. CarPlay Mobile Detailing is now Glossline. Same owner, same team, same standards."),
]

CITIES = [
    dict(slug="spring", name="Spring", photo="066",
         near="Klein, Gleannloch Farms, Spring Creek Oaks and the neighborhoods along Louetta, Cypresswood, FM 2920 and Kuykendahl",
         intro="Spring is home base for a lot of our regulars. We pull up to your driveway, office lot or apartment garage and get to work, so your Saturday stays yours.",
         extra="Spring families keep us busy with car-seat crumbs, pet hair and juice-box spills. A Deluxe Detail with seat shampoo added is made for exactly that."),
    dict(slug="tomball", name="Tomball", photo="047",
         near="Old Town Tomball, Rosehill, Northpointe and the homes off Highway 249 and FM 2920",
         intro="From trucks that work all week to the family SUV, we detail vehicles all over Tomball without you having to drive anywhere.",
         extra="Lots of Tomball customers drive trucks. Wheels, wheel wells and door jambs are all part of the Deluxe Detail, and our 3rd-row SUV / truck pricing is listed up front."),
    dict(slug="cypress", name="Cypress", photo="071",
         near="Willowbrook, Bridgeland, Towne Lake, Fairfield, Coles Crossing and the neighborhoods along Highway 290",
         intro="Cypress has a lot of driveways, and we'll come to yours. Book online and a fully equipped Glossline technician shows up ready to work.",
         extra="Selling or trading in? A detail before you list can help your car show at its best and bring in a better offer."),
    dict(slug="katy", name="Katy", photo="114", fee=True,
         near="Cinco Ranch, Cross Creek Ranch, Elyson, Firethorne and the neighborhoods along I-10 and the Grand Parkway",
         intro="We bring the full Glossline detail to Katy, at your home or your office, on your schedule.",
         extra="Commuting on I-10 every day? A bi-weekly membership keeps the car at a maintained level, so it never gets to the point of needing a rescue."),
    dict(slug="the-woodlands", name="The Woodlands", photo="098", fee=True,
         near="Sterling Ridge, Alden Bridge, Creekside Park, Cochran's Crossing, Panther Creek and the rest of the villages",
         intro="Whatever your village in The Woodlands, we'll come to you. No drop-off, no waiting room, just a detailed car in your driveway.",
         extra="Tree-lined streets mean pollen, sap and leaves. A Deluxe Detail with clay bar and hand wax add-ons gives the paint a slick finish that's easier to keep clean."),
    dict(slug="houston", name="Houston", photo="064",
         near="downtown, River Oaks, Memorial, City Centre, the Heights, Garden Oaks and northwest Houston",
         intro="We detail cars across Houston, including downtown. Book a time and we'll come to your home, office or parking garage.",
         extra="Parking in a downtown garage? Let us know when you book, and we'll confirm the details so we're ready to work on site."),
    dict(slug="magnolia", name="Magnolia", photo="105", fee=True,
         near="the neighborhoods along FM 1488 and FM 1774",
         intro="We make the trip up to Magnolia so you don't have to drive anywhere. Your technician arrives fully equipped and details the car in your driveway.",
         extra="Bigger lots and longer drives mean dusty trucks and SUVs. Wash & Wax keeps the outside sharp, and the Deluxe Detail resets the whole vehicle."),
    dict(slug="humble", name="Humble", photo="080", fee=True,
         near="Atascocita and the neighborhoods along FM 1960 and I-69",
         intro="We detail cars across Humble and Atascocita, at home or at work, on a schedule that suits you.",
         extra="Got a family hauler that's seen better days? Interior Only with seat shampoo brings the inside back without paying for exterior work you don't need."),
    dict(slug="sugar-land", name="Sugar Land", photo="003", fee=True,
         near="First Colony, Telfair, Riverstone and the neighborhoods along US 59 and Highway 6",
         intro="Glossline comes to Sugar Land. Book online and we'll show up ready to work, so your car gets detailed while you get on with your day.",
         extra="Want the shine to last? Add a clay bar and hand wax to any package, or ask about the free 5-year ceramic coating with a membership."),
    dict(slug="pearland", name="Pearland", photo="117", fee=True,
         near="Shadow Creek Ranch, Silverlake and the neighborhoods along Highway 288",
         intro="We cover Pearland too. Pick a package, choose a time, and a Glossline technician comes to you fully equipped.",
         extra="Tired of the same old commute grime? A monthly membership keeps your car at a maintained level, so it never needs a rescue."),
]
NEIGHBORHOODS = ["River Oaks", "Memorial", "the Heights", "City Centre", "Willowbrook", "Cypresswood", "Louetta"]
FEE_NOTE = "$50 travel fee for Magnolia, The Woodlands, Katy, Humble, Sugar Land and Pearland. Waived when you book 2 or more vehicles."

QUOTE_EMAIL = "info@glosslinetx.com"
import datetime
TODAY = datetime.date.today().isoformat()
import hashlib as _h
ASSET_V = _h.md5(b"".join((ROOT / f).read_bytes() for f in ("assets/site.css", "assets/site.js", "assets/vehicles.js"))).hexdigest()[:8]
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@1,125,700..800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">')

STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#5CC8FF" d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z"/></svg>'


SAME_AS = [GOOGLE_REVIEWS_URL.split("/data=")[0], "https://www.instagram.com/glosslinetx/", "https://www.tiktok.com/@glosslinetx", "https://www.facebook.com/glosslinetx"]
WEBSITE_LD = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#website", "name": "Glossline Mobile Detailing",
              "alternateName": ["Glossline", "CarPlay Mobile Detailing"], "url": SITE + "/", "publisher": {"@id": SITE + "/#business"}}


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def business_ld():
    lo = min(float(p["prices"][0]) for p in PACKAGES); hi = max(float(p["prices"][-1]) for p in PACKAGES)
    offers = [{"@type": "Offer", "name": p["name"], "description": p["what"],
               "itemOffered": {"@type": "Service", "name": p["name"] + " (mobile car detailing)"},
               "priceSpecification": {"@type": "PriceSpecification", "priceCurrency": "USD",
                                      "minPrice": float(p["prices"][0]), "maxPrice": float(p["prices"][-1])}} for p in PACKAGES]
    offers += [{"@type": "Offer", "name": a["name"] + " add-on", "price": a["price"], "priceCurrency": "USD",
                "itemOffered": {"@type": "Service", "name": a["name"]}} for a in ADDONS]
    return {
        "@context": "https://schema.org", "@type": ["AutoWash", "LocalBusiness"], "@id": SITE + "/#business",
        "name": "Glossline Mobile Detailing", "alternateName": ["Glossline", "CarPlay Mobile Detailing"],
        "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png", "image": SITE + "/img/og.jpg",
        "description": ("Glossline Mobile Detailing (formerly CarPlay Mobile Detailing) is a mobile car detailing company in the Houston area. "
                        "Technicians come to the customer's home or office with their own water and power. Contactless detailing is available. "
                        "Bookings are made online. One of Houston's top-rated mobile detailers with 700+ five-star Google reviews."),
        "slogan": "We come to you.",
        "founder": {"@type": "Person", "name": "Ehis Aigberadion"},
        "telephone": "+1-713-302-5350", "email": "info@glosslinetx.com",
        "priceRange": f"${lo:.2f}–${hi:.2f}", "currenciesAccepted": "USD", "paymentAccepted": "Payment after service",
        "geo": {"@type": "GeoCoordinates", "latitude": 30.0136, "longitude": -95.5983},
        "areaServed": [{"@type": "City", "name": c["name"] + ", TX"} for c in CITIES] +
                      [{"@type": "Place", "name": n + ", Houston, TX"} for n in ("River Oaks", "Memorial", "The Heights", "City Centre", "Willowbrook", "Cypresswood", "Louetta")],
        "knowsAbout": ["mobile car detailing", "interior detailing", "seat shampoo and stain removal", "pet hair removal",
                       "hand wash and wax", "clay bar treatment", "ceramic coating", "fleet detailing"],
        "potentialAction": {"@type": "ReserveAction", "target": {"@type": "EntryPoint", "urlTemplate": SITE + "/#book"}},
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Mobile detailing packages and add-ons", "itemListElement": offers},
        "sameAs": SAME_AS,
    }


def head(title, desc, path, extra_ld=None):
    url = SITE + path
    ld = business_ld()
    lds = [ld, WEBSITE_LD] + (extra_ld or [])
    ldtxt = "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in lds)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Glossline Mobile Detailing">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{SITE}/img/og.jpg">
<meta property="og:locale" content="en_US"><meta property="og:image:alt" content="Glossline Mobile Detailing">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="google-site-verification" content="pll3iEJZPs_nvGFNrBr5sP9dqqwJ-Jh_Axbp_lybuw0">
<meta name="geo.region" content="US-TX"><meta name="geo.placename" content="Houston">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#0b0d10">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
{ldtxt}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<nav aria-label="Main"><div class="wrap">
  <a class="logo" href="/" aria-label="Glossline home"><span class="wm">GLOSSLINE</span><span class="ul"></span><small>MOBILE DETAILING</small></a>
  <a class="navrev" href="/#reviews"><span class="rstars">{STAR*5}</span>700+ reviews</a>
  <div class="links">
    <a href="/#why">Why us</a><a href="/#results">Results</a><a href="/#packages">Prices</a><a href="/#membership">Membership</a><a href="/#how">Book</a><a href="/#quote">Quote</a><a href="/#area">Areas</a>
  </div>
  <div class="navcta"><a class="btn pri book-link" href="#book">Book online</a></div>
</div></nav>
<main id="main">
"""


def foot():
    city_links = "".join(f'<a href="/{c["slug"]}/">{e(c["name"])}</a>' for c in CITIES)
    return f"""</main>
<footer><div class="wrap">
  <div class="fbrand"><a class="logo" href="/" aria-label="Glossline home"><span class="wm">GLOSSLINE</span><span class="ul"></span><small>MOBILE DETAILING</small></a><div class="social"><a href="https://www.instagram.com/glosslinetx/" target="_blank" rel="noopener" aria-label="Glossline on Instagram"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg></a><a href="https://www.tiktok.com/@glosslinetx" target="_blank" rel="noopener" aria-label="Glossline on TikTok"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M16.6 3c.4 2.2 1.8 3.6 4 3.8v3.1c-1.5 0-2.9-.4-4-1.2v6.1c0 3.3-2.6 5.7-5.8 5.7S5 18.1 5 15s2.6-5.6 5.8-5.6c.3 0 .6 0 .9.1v3.2a2.6 2.6 0 0 0-.9-.2c-1.4 0-2.6 1.1-2.6 2.5s1.2 2.5 2.6 2.5 2.6-1.1 2.6-2.6V3z"/></svg></a><a href="https://www.facebook.com/glosslinetx" target="_blank" rel="noopener" aria-label="Glossline on Facebook"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.6-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.9v3h2.6V21z"/></svg></a></div></div>
  <div class="fl">{city_links}<a data-phone="tel" href="#"><span class="num"></span></a><a href="mailto:info@glosslinetx.com">info@glosslinetx.com</a></div>
  <div class="legal">© <span id="yr">2026</span> Glossline Mobile Detailing. Formerly CarPlay Mobile Detailing. <a href="/terms/">Terms of Service</a> · <a href="/privacy/">Privacy Policy</a></div>
</div></footer>
""" + email_popup() + f"""<div class="mbar"><a class="btn pri book-link" href="#book">Book online now</a></div>
<script src="/assets/vehicles.js?v={ASSET_V}"></script>
<script src="/assets/site.js?v={ASSET_V}"></script>
</body>
</html>
"""


def pkg_card(p):
    feat = p.get("feat")
    price = (f'<div class="price"><small>From</small><span data-prices="{"|".join(p["prices"])}">${p["prices"][0]}</span></div>')
    items = "".join(f"<li>{e(i)}</li>" for i in p["items"])
    return f"""<article class="pkg{' feat' if feat else ''}">{f'<span class="badge">{e(feat)}</span>' if feat else ''}
  <h3>{e(p['name'])}</h3><p class="what">{e(p['what'])}</p>{price}
  {f'<ul>{items}</ul>' if items else ''}<span class="sp"></span>
  <button type="button" class="btn {'pri' if feat else 'ink'} pick" data-pkg="{e(p['name'])}" aria-pressed="false">Choose {e(p['name'].replace(' Detail',''))}</button>
</article>"""


def builder():
    adds = "".join(f"""<label class="add" data-add="{a['id']}" data-price="{a['price']}" data-no="{e('|'.join(a.get('no', [])))}" data-inc="{e('|'.join(a.get('inc', [])))}" data-group="{a.get('group', '')}">
      <input type="checkbox" value="{a['id']}"><span class="tick" aria-hidden="true"></span>
      <span class="atxt"><b>{e(a['name'])}</b><small>{e(a['what'])}</small><em class="astate"></em></span>
      <span class="aprice">+${a['price']}</span></label>""" for a in ADDONS)
    return f"""<div class="build" id="addons">
    <div class="build-l">
      <span class="eyebrow">Add-ons</span>
      <h3 class="bh">Add extras to your package</h3>
      <p class="vhint2">Choose a package above, then tick anything you'd like added.</p>
      <div class="adds">{adds}</div>
    </div>
    <aside class="sum" aria-live="polite">
      <span class="eyebrow">Your detail</span>
      <div class="sum-pkg" id="sumPkg">No package chosen yet</div>
      <div class="sum-veh" id="sumVeh">Small car pricing</div>
      <ul class="sum-lines" id="sumLines"></ul>
      <div class="sum-tot"><span>Starting total</span><b id="sumTot">$0</b></div>
      <a class="btn pri book-link" href="#book" id="sumBook">Book this detail</a>
      <a class="btn ghost sum-txt" data-phone="sms" href="#" id="sumText">Text us this quote</a>
      <p class="sum-note">When you book, pick the same package and add-ons. Final price is confirmed on site after we see the vehicle.</p>
    </aside>
  </div>"""


def packages(heading="Packages and prices"):
    sizes = "".join(f'<button type="button" aria-pressed="{str(i == 0).lower()}">{e(s)}</button>' for i, s in enumerate(SIZES))
    return f"""<section class="band" id="packages"><div class="wrap">
  <div class="head"><span class="eyebrow">Detail packages</span><h2>{e(heading)}</h2></div>
  <div class="vfind">
    <label for="vsearch" class="vlabel">What do you drive?</label>
    <p class="vhint">Type your vehicle and we'll show your prices.</p>
    <div class="vbox">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>
      <input id="vsearch" type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="vlist" autocomplete="off" placeholder="e.g. Honda CR-V, Tahoe, F-150">
      <ul id="vlist" role="listbox" aria-label="Matching vehicles" hidden></ul>
    </div>
    <p id="vresult" class="vresult" role="status" hidden></p>
    <div class="vor"><span>Or pick your size</span><div class="sizes" role="group" aria-label="Vehicle size">{sizes}</div></div>
  </div>
  <div class="pkgs four">{''.join(pkg_card(p) for p in PACKAGES)}</div>
  {builder()}
  {price_table()}
  <p class="note">Prices are starting prices. Your technician confirms the final price after looking over the size and condition of your vehicle, before any work starts. Send us photos for an accurate quote. You pay after the job is done.</p>
</div></section>"""


def price_table():
    head = "".join(f"<th scope=\"col\">{e(z)}</th>" for z in SIZES)
    rows = "".join(f"<tr><th scope=\"row\">{e(p['name'])}</th>" + "".join(f"<td>${pr}</td>" for pr in p["prices"]) + "</tr>" for p in PACKAGES)
    adds = "".join(f"<li>{e(a['name'])}: ${a['price']}</li>" for a in ADDONS)
    return f"""<details class="ptable"><summary>See every price by vehicle size</summary>
    <div class="ptwrap"><table><caption>Glossline mobile detailing prices (starting prices, USD)</caption>
    <thead><tr><th scope="col">Package</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>
    <p class="ptadds"><b>Add-ons:</b></p><ul class="ptaddl">{adds}</ul>
  </details>"""


COATING_INCLUDES = ["Hand wash", "Wheels cleaned", "Clay bar treatment", "5-year ceramic coating", "Tire shine"]


def coating_offer():
    inc = "".join(f"<li>{e(i)}</li>" for i in COATING_INCLUDES)
    return f"""<aside class="offer" aria-label="Coating and membership offer">
    <div class="offer-l">
      <span class="badge-o">Member offer</span>
      <h3>Free 5-year ceramic coating</h3>
      <p>Join the <b>Every 2 weeks</b> plan with a 12-month commitment, billed monthly, and we'll ceramic coat your vehicle for free. No sign-up fee.</p>
      <p class="fine">Coating value: $999 small car, $1,149 mid-size SUV, $1,299 3rd-row SUV or truck, $1,349 minivan. Cancel before 12 months and you pay the unused part of that value, prorated by month (for a small car, $83.25 for each month left). One vehicle per plan. The coating has no cash value.</p>
    </div>
    <div class="offer-r">
      <span class="eyebrow">Coating includes</span>
      <ul>{inc}</ul>
      <a class="btn pri book-link" href="#book">Claim the offer</a>
    </div>
  </aside>"""


def membership():
    plans = "".join(f"""<article class="plan{' feat' if f else ''}"><span class="veh">{e(v)}</span>
  <div class="price">$<b class="pn" data-plan="{m}|{w}">{m}</b><span>/month</span></div>
  <span class="visits" data-visits="1 visit a month|2 visits a month">1 visit a month</span>
  <span class="per" data-per="${m} a visit|about ${round(w / 2)} a visit">${m} a visit</span>
  <a class="btn {'pri' if f else 'ink'} book-link" href="#book">Join the membership</a></article>""" for v, m, w, f in PLANS)
    perks = "".join(f"<div><b>{e(t)}</b>{e(d)}</div>" for t, d in MEMBER_PERKS)
    return f"""<section class="band paper" id="membership"><div class="wrap">
  <div class="head split">
    <div style="display:grid;gap:14px"><span class="eyebrow">Membership</span><h2>Maintenance membership</h2>
      <p class="lede">Keep it looking freshly detailed all year. Pick how often we come, and we'll keep you on a schedule that works for you.</p></div>
    <div class="sizes freq" role="group" aria-label="How often"><button type="button" aria-pressed="true">Monthly</button><button type="button" aria-pressed="false">Every 2 weeks</button></div>
  </div>
  <div class="plans">{plans}</div>
  {coating_offer()}
  <div class="incl">{perks}</div>
</div></section>"""


def ba_fig(stem, cap, eager=False):
    ld = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f"""<figure class="ba"><div class="ba-frame">
  <img src="/img/ba/{stem}-before.webp" alt="{e(cap)}, before" {ld} width="800" height="1000">
  <img class="after" src="/img/ba/{stem}-after.webp" alt="{e(cap)}, after" {ld} width="800" height="1000">
  <input type="range" min="0" max="100" value="50" aria-label="Drag to compare before and after: {e(cap)}">
  <span class="ba-handle"></span><span class="ba-tag b">Before</span><span class="ba-tag a">After</span>
</div><figcaption>{e(cap)}</figcaption></figure>"""


def results(n=8, dark=True, skip=()):
    return f"""<section class="band{' dark' if dark else ''}" id="results"><div class="wrap">
  <div class="head"><span class="eyebrow">Real results</span><h2>Before and after</h2>
    <p class="lede">Drag the slider on any photo. These are real cars from real appointments, no filters.</p></div>
  <div class="bas">{''.join(ba_fig(s, c) for s, c in [b for b in BA if b[0] not in skip][:n])}</div>
</div></section>"""


def gallery(items):
    figs = "".join(f'<img src="/img/work/{f}.webp" alt="{e(a)}" loading="lazy" width="900" height="675">' for f, a in items)
    return f"""<section class="band" id="gallery"><div class="wrap">
  <div class="head"><span class="eyebrow">The finish</span><h2>From daily drivers to supercars</h2>
    <p class="lede">Every one of these was detailed on site, in a driveway or parking lot.</p></div>
  <div class="gal">{figs}</div>
</div></section>"""


def crew():
    stars = STAR * 5
    happy = "".join(f'<img src="/img/crew/c{n}.webp" alt="Glossline technicians with a happy customer and their detailed car" loading="lazy" width="700" height="875">'
                    for n in ("095", "106", "118", "120"))
    return f"""<section class="band dark" id="reviews"><div class="wrap">
  <div class="crew">
    <div style="display:grid;gap:16px">
      <span class="eyebrow">Top-rated in Houston</span>
      <div class="big">700+</div>
      <div class="stars" aria-label="5 stars">{stars}</div>
      <h2>five-star reviews and counting</h2>
      <p class="lede">Our technicians go over and beyond to make you fall in love with your vehicle again. Most of our clients tell us they've never seen their car look like this.</p>
      <div class="ctas" style="margin-top:8px"><a class="btn pri book-link" href="#book">Book your detail</a></div>
    </div>
    <div class="crew-pics">
      <img src="/img/crew/072.webp" alt="Glossline technician hand drying a windshield" loading="lazy" width="900" height="675">
      <img src="/img/crew/085.webp" alt="Technician foaming a black Lexus" loading="lazy" width="900" height="675">
      <img src="/img/crew/119.webp" alt="Technician rinsing a vehicle with a pressure washer" loading="lazy" width="900" height="675">
    </div>
  </div>
  <div class="happy">{happy}</div>
</div></section>"""


WHY = [
    ("pin", "We come to your home or office", "Driveway, office parking lot or apartment complex. We bring our own water and power, and contactless detailing is available, so you keep your day and we bring the detail."),
    ("star", "Top-rated in Houston", "700+ five-star reviews. Hundreds of drivers across greater Houston trust us with their cars, and they keep coming back."),
    ("detail", "If it can be cleaned, we clean it", "Cracks, crevices, cupholders, seat rails, door jambs. We take the time a real detail needs."),
    ("tag", "Upfront, honest pricing", "Prices are listed by vehicle size. Your technician confirms the price before any work starts. No surprises."),
    ("card", "Pay after it's done", "We walk you through the results before we leave. You only pay once the job is finished."),
    ("clock", "Results that last", "Because we get into every corner, your car stays cleaner for longer between visits."),
]
ICONS = {
    "star": '<path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/>',
    "pin": '<path d="M12 21s-6-5.6-6-10.5a6 6 0 0 1 12 0C18 15.4 12 21 12 21z"/><circle cx="12" cy="10.5" r="2.2"/>',
    "detail": '<path d="M4 20l7-7M14 4l6 6-6 2-2 6-6-6 6-2z"/>',
    "tag": '<path d="M3 12V4h8l9 9-8 8z"/><circle cx="7.5" cy="8.5" r="1.4"/>',
    "card": '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18M7 15h4"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
}


def why():
    cards = "".join(f"""<div class="why-c"><span class="why-i"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[i]}</svg></span>
      <h3>{e(t)}</h3><p>{e(d)}</p></div>""" for i, t, d in WHY)
    return f"""<section class="band" id="why"><div class="wrap">
  <div class="head"><span class="eyebrow">Why Glossline</span><h2>A detail done right, without leaving home</h2>
    <p class="lede">Formerly CarPlay Mobile Detailing, the same team behind 700+ five-star reviews. Here's what you get when you book with us.</p></div>
  <div class="why">{cards}</div>
</div></section>"""


def quote():
    pk = "".join(f'<option>{e(p["name"])}</option>' for p in PACKAGES)
    return f"""<section class="band dark" id="quote"><div class="wrap qwrap">
  <div class="qintro">
    <span class="eyebrow">Custom quote</span>
    <h2>Get a quote for your vehicle</h2>
    <p class="lede">Heavy stains, pet hair, more than one vehicle, a fleet or something unusual? Tell us about it and add a few photos. We'll reply with an exact price, usually the same day.</p>
    <ul class="qlist"><li>Exact price before we arrive</li><li>Photos help us quote accurately</li><li>No obligation to book</li></ul>
    <p class="qalt">Prefer to text? <a data-phone="sms" href="#">Send photos by text</a></p>
  </div>
  <form class="qform" id="qform" action="https://formsubmit.co/{QUOTE_EMAIL}" method="POST" enctype="multipart/form-data">
    <input type="hidden" name="_subject" value="New quote request from glosslinetx.com">
    <input type="hidden" name="_template" value="table">
    <input type="hidden" name="came_from" data-src>
    <input type="hidden" name="_next" value="{SITE}/?quote=sent#quote">
    <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div class="qrow">
      <label>Full name<input name="name" autocomplete="name" required></label>
      <label>Phone<input name="phone" type="tel" autocomplete="tel" required></label>
    </div>
    <div class="qrow">
      <label>Email<input name="email" type="email" autocomplete="email"></label>
      <label>ZIP code or city<input name="location" autocomplete="postal-code" required></label>
    </div>
    <div class="qrow">
      <label>Vehicle (year, make, model)<input name="vehicle" placeholder="e.g. 2021 Toyota Highlander" required></label>
      <label>Number of vehicles<select name="vehicles"><option>1</option><option>2</option><option>3</option><option>4+ / fleet</option></select></label>
    </div>
    <div class="qrow">
      <label>Service you're interested in<select name="service">{pk}<option>Maintenance membership</option><option>5-year ceramic coating</option><option selected>Not sure, recommend one</option></select></label>
      <label>Preferred date<input name="preferred_date" type="date"></label>
    </div>
    <label>Tell us about the condition<textarea name="details" rows="4" placeholder="Stains, pet hair, smells, scratches, anything we should know"></textarea></label>
    <label class="qfile">Photos (optional, up to 5)<input name="attachment" type="file" accept="image/*" multiple></label>
    <fieldset class="qpref"><legend>Best way to reach you</legend>
      <label><input type="radio" name="contact_by" value="Text" checked> Text</label>
      <label><input type="radio" name="contact_by" value="Call"> Call</label>
      <label><input type="radio" name="contact_by" value="Email"> Email</label>
    </fieldset>
    <button class="btn pri" type="submit">Request my quote</button>
    <p class="qnote" role="status" aria-live="polite"></p>
    <p class="qfine">We only use your details to send your quote. No spam.</p>
  </form>
</div></section>"""


def email_offer():
    return f"""<section class="band paper" id="offer10"><div class="wrap e10">
  <div><span class="eyebrow">Members of our list save</span>
    <h2>10% off your first detail</h2>
    <p class="lede">Join the Glossline email list and we'll send your 10% off code right away. Occasional offers only, never spam.</p></div>
  <form class="e10form" data-e10>
    <input type="hidden" name="_subject" value="New email signup (10% off) from glosslinetx.com">
    <input type="hidden" name="_template" value="table">
    <input type="hidden" name="came_from" data-src>
    <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <label class="sr" for="e10-email">Email address</label>
    <input id="e10-email" name="email" type="email" autocomplete="email" placeholder="Your email address" required>
    <button class="btn pri" type="submit">Get 10% off</button>
    <p class="e10msg" role="status" aria-live="polite"></p>
  </form>
</div></section>"""


def email_popup():
    return """<div class="e10pop" id="e10pop" role="dialog" aria-modal="false" aria-labelledby="e10pop-h" hidden>
  <button class="e10x" type="button" aria-label="Close">&times;</button>
  <span class="eyebrow">Welcome offer</span>
  <p class="e10h" id="e10pop-h">Take 10% off your first detail</p>
  <p class="e10p">Enter your email and we'll show your code instantly.</p>
  <form class="e10form" data-e10>
    <input type="hidden" name="_subject" value="New email signup (10% off) from glosslinetx.com">
    <input type="hidden" name="_template" value="table">
    <input type="hidden" name="came_from" data-src>
    <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <label class="sr" for="e10p-email">Email address</label>
    <input id="e10p-email" name="email" type="email" autocomplete="email" placeholder="Your email address" required>
    <button class="btn pri" type="submit">Get my code</button>
    <p class="e10msg" role="status" aria-live="polite"></p>
  </form>
</div>"""


def driveway():
    return """<section class="band" id="onsite"><div class="wrap">
  <div class="head split">
    <div style="display:grid;gap:14px"><span class="eyebrow">Your driveway is our shop</span><h2>We bring everything to you</h2>
      <p class="lede">Our van rolls up with its own water, power and professional equipment. You stay home or at work, and your car gets a full detail right where it's parked.</p></div>
    <ul class="onsite-l"><li>Own water and power</li><li>Pro extractors and tools</li><li>Contactless available</li></ul>
  </div>
  <div class="onsite-pics">
    <picture>
      <source media="(max-width:800px)" srcset="/img/work/driveway-800.webp">
      <img src="/img/work/driveway-1290.webp" alt="A Glossline technician detailing an SUV in a customer's driveway, with the Glossline van and equipment parked beside it" width="1290" height="520" loading="lazy">
    </picture>
    <img src="/img/work/tech-windshield.webp" alt="A Glossline technician in gloves hand-drying the windshield of a black truck with a microfiber towel" width="960" height="715" loading="lazy">
    <img src="/img/work/tesla-lot.webp" alt="A glossy black Tesla Model 3 after a Glossline detail in a parking lot, with the Glossline van and equipment beside it" width="1290" height="895" loading="lazy">
  </div>
</div></section>"""


def testimonials():
    slides = "".join(f"""<figure class="tslide" role="group" aria-roledescription="slide" aria-label="{i+1} of {len(REVIEWS)}">
      <div class="rstars" aria-label="5 out of 5 stars">{STAR*5}</div>
      <blockquote>“{e(q)}”</blockquote>
      <figcaption><b>{e(n)}</b><span>Google review</span></figcaption></figure>""" for i, (n, q) in enumerate(REVIEWS))
    dots = "".join(f'<button type="button" class="tdot" aria-label="Show review {i+1}"></button>' for i in range(len(REVIEWS)))
    return f"""<section class="band dark" id="testimonials" aria-roledescription="carousel" aria-label="Customer reviews"><div class="wrap">
  <div class="head split">
    <div style="display:grid;gap:14px"><span class="eyebrow">What customers say</span><h2>5.0 stars from 700+ Google reviews</h2></div>
    <div class="tnav"><button type="button" class="tprev" aria-label="Previous review">&#8592;</button><button type="button" class="tnext" aria-label="Next review">&#8594;</button></div>
  </div>
  <div class="ttrack" tabindex="0">{slides}</div>
  <div class="tfoot"><div class="tdots">{dots}</div><a class="tall" href="{GOOGLE_REVIEWS_URL}" target="_blank" rel="noopener">Read all reviews on Google &#8599;</a></div>
</div></section>"""


def steps():
    return """<section class="band" id="how"><div class="wrap">
  <div class="head"><span class="eyebrow">How to book</span><h2>Three steps to a clean car</h2></div>
  <div class="steps">
    <div class="step"><span class="n">1</span><h3>Book online</h3><p>All appointments are booked online. Pick your package, vehicle size and a time. Want an exact quote first? Use the quote form.</p></div>
    <div class="step"><span class="n">2</span><h3>We arrive with water and power</h3><p>No hose or outlet needed. Your technician confirms the price before starting, or we can go contactless if you're away.</p></div>
    <div class="step"><span class="n">3</span><h3>Pay when it's done</h3><p>We walk you through the results before we leave. You pay after the job is finished.</p></div>
  </div>
  <div class="ctas" style="margin-top:36px"><a class="btn pri book-link" href="#book">Book online</a><a class="btn line" href="#quote">Get a custom quote</a></div>
  <p class="onlyonline"><span><b>Bookings are online only.</b> Pick your package and time in about a minute.</span></p>
</div></section>"""


MAP_PTS = {  # dot x, y, label x, y, anchor (rough geography, north at top)
    "magnolia": (62, 58, 78, 63, "start"), "tomball": (110, 100, 126, 105, "start"),
    "the-woodlands": (262, 62, 262, 40, "middle"), "spring": (220, 140, 236, 145, "start"),
    "humble": (330, 168, 330, 196, "middle"), "cypress": (118, 196, 134, 201, "start"),
    "houston": (262, 262, 278, 267, "start"), "katy": (54, 288, 70, 293, "start"),
    "sugar-land": (150, 336, 166, 341, "start"), "pearland": (300, 340, 300, 368, "middle")}


def area_map(here=None):
    dots = []
    for c in CITIES:
        x, y, tx, ty, anc = MAP_PTS[c["slug"]]
        on = c["slug"] == here
        hl = ' fill="#5CC8FF"' if on else ""
        if c.get("fee") and not on:
            dot = f'<circle cx="{x}" cy="{y}" r="7" fill="#0b0d10" stroke="#5CC8FF" stroke-width="3"/>'
        else:
            dot = f'<circle cx="{x}" cy="{y}" r="{11 if on else 8}" fill="{"#fff" if on else "#5CC8FF"}"/>'
        dots.append(dot + f'<text x="{tx}" y="{ty}" text-anchor="{anc}"{hl}>{e(c["name"])}</text>')
    return f"""<figure class="mapfig"><svg class="map" viewBox="0 0 400 400" role="img" aria-label="Map of the service area: {', '.join(c['name'] for c in CITIES)}. Hollow dots have a travel fee.">
  <defs><radialGradient id="mg"><stop offset="0" stop-color="#5CC8FF" stop-opacity=".2"/><stop offset="1" stop-color="#5CC8FF" stop-opacity="0"/></radialGradient></defs>
  <circle cx="200" cy="200" r="190" fill="none" stroke="#1f2730" stroke-width="2"/>
  <circle cx="190" cy="180" r="105" fill="url(#mg)" stroke="#2a3440" stroke-width="2" stroke-dasharray="3 6"/>
  <g font-family="Inter,sans-serif" font-weight="600" font-size="15" fill="#fff">{''.join(dots)}</g>
</svg><figcaption><span class="k k1"></span>No travel fee <span class="k k2"></span>$50 travel fee, waived for 2+ vehicles</figcaption></figure>"""


def area(here=None):
    chips = "".join(f'<a href="/{c["slug"]}/"{" class=\"here\" aria-current=\"page\"" if c["slug"] == here else ""}>{e(c["name"])}</a>' for c in CITIES)
    return f"""<section class="band dark" id="area"><div class="wrap area">
  <div><span class="eyebrow">Service area</span>
    <h2 style="margin-top:14px">We come to you across greater Houston</h2>
    <p class="lede" style="margin-top:16px">From Magnolia to Pearland, we bring the detail to your driveway. Not sure if you're covered? Ask us. We may still be able to come out.</p>
    <div class="cities">{chips}</div>
    <p class="hoods">Also covering {', '.join(NEIGHBORHOODS[:-1])} and {NEIGHBORHOODS[-1]}.</p>
    <p class="feenote">{e(FEE_NOTE)}</p></div>
  {area_map(here)}
</div></section>"""


def faq(items):
    qs = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items)
    return f"""<section class="band paper" id="faq"><div class="wrap">
  <div class="head"><span class="eyebrow">FAQ</span><h2>Questions</h2></div>
  <div class="faq">{qs}</div>
</div></section>"""


def book(line="Join 700+ five-star customers. All bookings are made online, and it takes about a minute. We'll come to your home or office."):
    return f"""<section class="band dark" id="book"><div class="wrap book">
  <div class="wm">Ready for the shine?</div><div class="ul"></div>
  <p class="lede">{e(line)}</p>
  <div class="ctas" style="justify-content:center"><a class="btn pri book-link" href="#book" style="min-width:240px">Book online now</a>
  <a class="btn ghost" href="#quote">Get a custom quote</a></div>
  <p class="onlyonline"><span><b>Bookings are online only.</b> Pick your package and time in about a minute.</span></p>
</div></section>"""


def homepage():
    out = head("Mobile Car Detailing Houston, TX | We Come to You | Glossline",
               "Mobile car detailing at your home or office in Houston, Spring, Cypress, Tomball and Katy. We bring water and power. From $99.99. 700+ five-star reviews.",
               "/", [faq_ld(FAQS)])
    hero_bas = "".join(ba_fig(st, cp, eager=True) for st, cp in HERO_BA)
    out += f"""<header class="band dark hero" id="top">
  <div class="wrap">
    <div><p class="wm" aria-label="Glossline">GLOSSLINE</p><div class="ul"></div><div class="tag">MOBILE DETAILING</div></div>
    <div class="rbadge" aria-label="Rated 5 stars by 700+ customers"><span class="rstars">{STAR*5}</span><span><b>700+ five-star reviews</b><span class="rfrom"> from Houston drivers</span></span></div>
    <div class="row">
      <div class="pitchwrap"><div class="come"><h1 class="come-h"><span class="h1k">Mobile car detailing in Houston, TX</span>We come to you.</h1>
      <ul class="come-l"><li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg>At your home</li><li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="3" width="16" height="18" rx="1.5"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2M11 21v-3h2v3"/></svg>At your office</li><li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3s6 6.6 6 11a6 6 0 0 1-12 0c0-4.4 6-11 6-11z"/></svg>We bring water</li><li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2L4 14h7l-1 8 9-12h-7z"/></svg>We bring power</li><li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4 4 10-10"/></svg>Contactless available</li></ul></div>
      <p class="pitch"><b class="claim">One of Houston's top-rated mobile detailers.</b> Showroom-level detailing at your home or office. We bring our own water and power, and contactless detailing is available, so you don't even have to be home.</p></div>
      <div class="ctawrap"><div class="ctas"><a class="btn pri book-link" href="#book">Book online</a><a class="btn ghost" href="#packages">Find my price</a></div>
      <p class="onlyonline"><span><b>Bookings are online only.</b> Pick your package and time in about a minute.</span></p></div>
    </div>
    <div class="proof">
      <div class="p700"><b>700+</b>five-star reviews</div>
      <div><b>10 cities</b>Magnolia to Pearland</div>
      <div><b>Pay after</b>once the job is done</div>
    </div>
  </div>
  <div class="wrap hero-ba">{hero_bas}</div>
</header>
<div class="strip"><div class="wrap"><span>We come to your home or office. Formerly CarPlay Mobile Detailing.</span><span class="sstar"><span class="rstars">{STAR*5}</span><b>700+ five-star reviews</b> &middot; One of Houston's top-rated mobile detailers</span></div></div>
"""
    out += why() + driveway() + testimonials() + results(skip=[h[0] for h in HERO_BA]) + gallery(WORK) + crew() + packages() + membership() + steps() + quote() + area() + faq(FAQS) + email_offer() + book() + foot()
    return out


def city_page(c):
    n = c["name"]
    path = f"/{c['slug']}/"
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": f"Mobile detailing in {n}", "item": SITE + path}]}
    out = head(f"Mobile Car Detailing in {n}, TX | Glossline",
               f"Mobile car detailing in {n}, TX at your home or office. We bring water and power. Packages from $99.99, see prices and book online. 700+ five-star reviews.",
               path, [crumbs])
    out += f"""<header class="band dark phero" id="top"><div class="wrap">
  <div class="crumbs"><a href="/">Home</a> / {e(n)}</div>
  <div class="rbadge" aria-label="Rated 5 stars by 700+ customers"><span class="rstars">{STAR*5}</span><span><b>700+ five-star reviews</b><span class="rfrom"> from Houston drivers</span></span></div>
  <h1>Mobile car detailing in {e(n)}, TX</h1>
  <p class="come-h">We come to your home or office.</p>
  <p class="pitch lede" style="font-size:clamp(18px,2vw,21px);max-width:44ch">{e(c['intro'])}</p>
  <div class="ctas"><a class="btn pri book-link" href="#book">Book online in {e(n)}</a><a class="btn ghost" href="#packages">See prices</a></div>
  <p class="onlyonline"><span><b>Bookings are online only.</b> Pick your package and time in about a minute.</span></p>
</div></header>
<div class="strip"><div class="wrap"><span>We come to your home or office. Formerly CarPlay Mobile Detailing.</span><span class="sstar"><span class="rstars">{STAR*5}</span><b>700+ five-star reviews</b> &middot; One of Houston's top-rated mobile detailers</span></div></div>
<section class="band"><div class="wrap twocol">
  <div class="prose">
    <span class="eyebrow">Serving {e(n)}</span>
    <h2>A full detail without leaving home</h2>
    <p>Glossline brings the detail to you. We serve {e(c['near'])}, along with the rest of {e(n)}. Your technician brings their own water and power, looks over the vehicle, confirms the price, and gets to work. Contactless detailing is available too.</p>
    <p>{e(c['extra'])}</p>
    <p>You pay after the job is finished, and we walk you through the results before we leave.</p>
    {f'<p class="feeline">{e(n)} has a $50 travel fee per visit. Book 2 or more vehicles and we waive it.</p>' if c.get('fee') else f'<p class="feeline">No travel fee in {e(n)}.</p>'}
  </div>
  <img src="/img/work/{c['photo']}.webp" alt="A vehicle freshly detailed by Glossline" loading="lazy" width="900" height="675">
</div></section>
"""
    fee_a = (f"Yes, {n} has a $50 travel fee per visit. It's waived when you book 2 or more vehicles." if c.get("fee")
             else f"No. There's no travel fee in {n}.")
    city_faq = [(f"Do you come to {n}?", f"Yes. We detail vehicles all over {n}, including {c['near']}. We come to your home, office or apartment."),
                (f"Is there a travel fee in {n}?", fee_a)] + \
        [f for f in FAQS if f[0] in ("What is the final price of my detail?", "How long does it take?", "Which package is right for me?",
                                    "How do I book?", "Do I pay before or after?", "Do you offer same-day service?", "Do I need to provide water or electricity?", "Do I need to be home during the detail?")]
    city_ld = faq_ld(city_faq)
    svc_ld = {"@context": "https://schema.org", "@type": "Service", "serviceType": "Mobile car detailing",
              "name": f"Mobile car detailing in {n}, TX", "provider": {"@id": SITE + "/#business"},
              "areaServed": {"@type": "City", "name": f"{n}, TX"},
              "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": min(float(p["prices"][0]) for p in PACKAGES),
                         "highPrice": max(float(p["prices"][-1]) for p in PACKAGES), "offerCount": len(PACKAGES)}}
    out += why() + results(4) + packages(f"Detailing prices in {n}") + membership() + steps() + quote() + area(c["slug"]) + faq(city_faq) + email_offer()
    out += f'<script type="application/ld+json">{json.dumps(city_ld)}</script><script type="application/ld+json">{json.dumps(svc_ld)}</script>'
    out += book(f"Book a mobile detail in {n} in about a minute. We'll confirm your time and show up ready to work.") + foot()
    return out


def llms_txt():
    L = ["# Glossline Mobile Detailing", "",
         "> Mobile car detailing in the Houston, Texas area. Formerly CarPlay Mobile Detailing. Technicians come to the customer's home or office "
         "with their own water and power; contactless detailing is available. Bookings are made online only. "
         "Rated 5.0 on Google with 700+ five-star reviews.", "",
         "## Key facts",
         "- Name: Glossline Mobile Detailing (formerly CarPlay Mobile Detailing; same owner and team)",
         "- Owner: Ehis Aigberadion",
         f"- Website: {SITE}/",
         "- Phone: (713) 302-5350",
         "- Email: info@glosslinetx.com",
         f"- Booking: online only at {SITE}/#book",
         f"- Custom quotes: {SITE}/#quote",
         "- Instagram, TikTok and Facebook: @glosslinetx",
         "- Payment: after the job is finished",
         "- Reviews: 5.0 stars, 700+ five-star Google reviews",
         "",
         "## Service area",
         "- " + ", ".join(c["name"] for c in CITIES) + ", Texas",
         "- Houston neighborhoods: River Oaks, Memorial, the Heights, City Centre, Willowbrook, Cypresswood, Louetta",
         "- $50 travel fee for Magnolia, The Woodlands, Katy, Humble, Sugar Land and Pearland, waived for 2+ vehicles",
         "",
         "## Packages (starting prices: " + " / ".join(SIZES) + ")"]
    for p in PACKAGES:
        L.append(f"- {p['name']}: " + " / ".join("$" + x for x in p["prices"]) + f". {p['what']} Includes: " + ", ".join(p["items"]) + ".")
    L += ["", "## Add-ons"] + [f"- {a['name']}: ${a['price']}. {a['what']}" for a in ADDONS]
    L += ["", "## Maintenance membership",
          "- Monthly (1 visit/month): " + " / ".join(f"${m} ({v})" for v, m, w, f in PLANS),
          "- Every 2 weeks (2 visits/month): " + " / ".join(f"${w} ({v})" for v, m, w, f in PLANS),
          "- $99 one-time sign-up fee, priority scheduling, 15% off add-ons, 3-month minimum",
          "- Free 5-year ceramic coating with the every-2-weeks plan on a 12-month commitment (sign-up fee waived)",
          "", "## Pages", f"- Home: {SITE}/"] + [f"- Mobile car detailing in {c['name']}, TX: {SITE}/{c['slug']}/" for c in CITIES]
    L += ["", "## FAQ"] + [f"- Q: {q}\n  A: {a}" for q, a in FAQS]
    return "\n".join(L) + "\n"


LEGAL_UPDATED = "December 2, 2026"


def legal_page(slug, title, desc, sections):
    body = "".join(f"<h2>{e(h)}</h2>" + "".join(f"<p>{x}</p>" if not x.startswith("<ul") else x for x in ps) for h, ps in sections)
    out = head(f"{title} | Glossline Mobile Detailing", desc, f"/{slug}/")
    out += f"""<header class="band dark phero" id="top"><div class="wrap">
  <div class="crumbs"><a href="/">Home</a> / {e(title)}</div>
  <h1>{e(title)}</h1>
  <p class="pitch lede">Last updated {LEGAL_UPDATED}</p>
</div></header>
<section class="band"><div class="wrap"><div class="prose legal-doc">{body}</div></div></section>
""" + foot()
    return out


TERMS = [
    ("Who we are", ["These terms apply to services booked with Glossline Mobile Detailing (formerly CarPlay Mobile Detailing), a mobile car detailing business serving the Houston, Texas area. In these terms, “we” and “us” mean Glossline, and “you” means the customer. By booking a service, you agree to these terms."]),
    ("Booking", ["All appointments are booked online through our booking system. Your appointment is confirmed when you receive a booking confirmation. Please make sure the vehicle details, service address and contact information you give us are correct."]),
    ("Prices and final price", ["Prices on our website are starting prices for each vehicle size. When our technician arrives, they will inspect the vehicle and confirm the final price before any work starts. Vehicles in heavier condition (for example heavy pet hair, stains, sand, trash or odors) may need add-on services, which we will discuss with you first. Custom quotes are based on the photos and details you send and may change if the vehicle's condition is different from what was described."]),
    ("Payment", ["Payment is due once the service is finished. Prices do not include applicable taxes."]),
    ("Travel fee", ["A $50 travel fee per visit applies in Magnolia, The Woodlands, Katy, Humble, Sugar Land and Pearland. The travel fee is waived when you book 2 or more vehicles for the same visit."]),
    ("Cancellations and late arrivals", ["If you need to cancel your appointment, please give us at least 72 hours' notice. Any cancellation inside the 72-hour window is subject to a $50 fee per vehicle cancelled.",
                                         "Please be aware of your arrival window; our technicians will text when they are on the way. If the vehicle is not available for cleaning within 15 minutes of our arrival, a $50 late fee will be charged."]),
    ("Access, water and power", ["We bring our own water and power. You agree to give us access to the vehicle and a safe place to work at the service address, and to have permission to have the vehicle serviced at that location. For contactless appointments, you are responsible for arranging access to the vehicle as agreed when booking."]),
    ("Personal belongings", ["Please remove valuables and personal items from the vehicle before your appointment. We are not responsible for loose items left in the vehicle."]),
    ("Results and pre-existing conditions", ["We work hard to get every vehicle as clean as possible, but some stains, odors, scratches and wear may not come out completely. We are not responsible for pre-existing damage or conditions, including worn or damaged paint, trim, leather, upholstery, electronics or aftermarket parts. If you have a concern about the work, please contact us within 24 hours of the service so we can look at it."]),
    ("Same-day detailing", ["Same-day detailing is a $30 add-on and depends on availability."]),
    ("Maintenance membership", ["Membership plans are billed monthly and renew automatically until cancelled. Plans include a one-time $99 sign-up fee and a 3-month minimum, after which the plan is month to month. Members receive priority scheduling and 15% off add-ons. Plan prices depend on vehicle size."]),
    ("Free 5-year ceramic coating offer", ["The free 5-year ceramic coating is available with the every-2-weeks membership plan on a 12-month commitment, billed monthly; the sign-up fee is waived. The coating includes a hand wash, wheels cleaned, clay bar treatment, 5-year ceramic coating and tire shine. Coating value: $999 small car, $1,149 mid-size SUV, $1,299 3rd-row SUV or truck, $1,349 minivan. If the membership is cancelled before the 12 months are complete, you agree to pay the unused part of the coating value, prorated by month (for example, $83.25 for each month left for a small car). One vehicle per plan. The coating has no cash value."]),
    ("10% off email offer", ["The 10% off code is for a customer's first detail, one use per customer, and cannot be combined with other offers or applied to memberships unless we say otherwise. We may change or end the offer at any time."]),
    ("Photos", ["We may take before and after photos of the vehicle to document our work. We may use photos of the vehicle (not of you, your home address or license plate) in our marketing. If you'd prefer we don't, tell us before the service."]),
    ("Changes to these terms", ["We may update these terms from time to time. The version on this page at the time of your booking applies."]),
    ("Contact", ['Questions about these terms? Email <a href="mailto:info@glosslinetx.com">info@glosslinetx.com</a> or call (713) 302-5350.']),
]

PRIVACY = [
    ("Overview", ["This policy explains what information Glossline Mobile Detailing collects through glosslinetx.com and when you book with us, and how we use it."]),
    ("Information we collect", ['<ul><li>Booking details you give us, such as your name, phone, email, service address, vehicle and appointment notes.</li><li>Quote requests, including the photos and details you send.</li><li>Your email address if you sign up for our email list.</li><li>Basic information about how you found our site (for example, the social app or search engine that sent you).</li><li>Information your browser stores on your device to remember things like your vehicle size and whether you closed our pop-up.</li></ul>']),
    ("How we use it", ["We use your information to schedule and provide your detail, send quotes, contact you about your appointment, process payments, send offers if you joined our email list, and understand which of our marketing works. We do not sell your personal information."]),
    ("Services we use", ["Bookings and payments are handled by our booking and payment providers (Urable). Quote requests and email signups are delivered to us through FormSubmit. Our website is hosted on GitHub Pages and uses Google Fonts. These providers process information on our behalf under their own privacy policies."]),
    ("Email and text messages", ["If you join our email list you can unsubscribe at any time. We may text or call you about your appointment or quote. You can ask us to stop non-essential messages at any time."]),
    ("How long we keep it", ["We keep booking and customer records for as long as needed to provide service, keep business records and meet legal obligations."]),
    ("Your choices", ["You can ask us to see, correct or delete the personal information we hold about you by emailing info@glosslinetx.com."]),
    ("Children", ["Our services are not directed to children under 13, and we do not knowingly collect their information."]),
    ("Changes", ["We may update this policy. The latest version is always on this page."]),
    ("Contact", ['Email <a href="mailto:info@glosslinetx.com">info@glosslinetx.com</a> or call (713) 302-5350.']),
]


def main():
    (ROOT / "index.html").write_text(homepage())
    for c in CITIES:
        d = ROOT / c["slug"]; d.mkdir(exist_ok=True)
        (d / "index.html").write_text(city_page(c))
    for slug, t, d, secs in (("terms", "Terms of Service", "Terms of service for Glossline Mobile Detailing: booking, pricing, payment, travel fee, cancellations, membership and ceramic coating offer.", TERMS),
                             ("privacy", "Privacy Policy", "How Glossline Mobile Detailing collects, uses and protects your information.", PRIVACY)):
        (ROOT / slug).mkdir(exist_ok=True); (ROOT / slug / "index.html").write_text(legal_page(slug, t, d, secs))
    urls = ["/"] + [f"/{c['slug']}/" for c in CITIES] + ["/terms/", "/privacy/"]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    bots = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
            "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended", "DuckAssistBot", "Meta-ExternalAgent"]
    (ROOT / "robots.txt").write_text("".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    (ROOT / "llms.txt").write_text(llms_txt())
    print("built", len(urls), "pages")


if __name__ == "__main__":
    main()
