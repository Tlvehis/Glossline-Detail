#!/usr/bin/env python3
"""Builds index.html and the city pages from the data below.

Edit prices, packages, FAQs or cities here, then run:  python3 tools/build.py
Booking link, phone and Instagram live in assets/site.js.
"""
from html import escape as e
from pathlib import Path
import json
import re

from local_content import LOCAL
from articles import ARTICLES

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.glosslinetx.com"

SIZES = ["Small car", "Mid-size SUV", "3rd-row SUV / truck", "Minivan"]

# The four packages, in the order shown on the site.
PACKAGES = [
    dict(name="Wash & Wax", what="Exterior only. A premium hand wash, clay bar treatment and hand wax.",
         prices=["175", "200", "275", "300"],
         items=["Premium hand wash", "Clay bar treatment", "Hand wax", "Wheels and wheel wells detailed", "Tire shine", "Exterior windows", "Door jambs detailed"]),
    dict(name="Interior Only", what="Everything inside deep cleaned. No exterior work.",
         prices=["315", "325", "355", "400"],
         items=["Panels, dash and console dusted", "Compressed-air blowout of cupholders and crevices",
                "Full interior vacuum", "Seat shampoo (hot water extraction)", "Leather seats exfoliated", "Floor mats cleaned", "Interior windows"]),
    dict(name="Essential Detail", what="Our popular inside-and-out detail for a car that needs a real clean.",
         prices=["250", "260", "275", "300"],
         items=["Full vacuum, including tight spaces", "All interior surfaces cleaned", "Cupholders, vents and console detailed",
                "Premium hand wash", "Bug removal", "Spray wax", "Windows inside and out", "Tire shine"]),
    dict(name="Deluxe Detail", what="Our full detail inside and out, finished with spray wax and tire shine.",
         prices=["300", "325", "375", "400"], feat="Most booked",
         items=["Full vacuum, including under the seats", "Cracks, crevices and cupholders detailed",
                "Dash, console, door panels and glove box cleaned", "Leather seats and steering wheel exfoliated",
                "Headliner and sun visor stains removed", "Floor mats and weather-tech mats cleaned and conditioned",
                "Windows inside and out", "Premium hand wash", "Bug and grime removal", "Door jambs and gas cap cleaned",
                "Spray wax", "Tire shine", "Final touch-up inspection"]),
    dict(name="Supreme Detail", what="Everything in the Deluxe, plus seat shampoo, clay bar and hand wax.",
         prices=["425", "450", "500", "525"],
         items=["Everything in the Deluxe Detail", "Seat and carpet shampoo (hot water extraction)",
                "Clay bar treatment", "Hand wax", "Final touch-up inspection"]),
]
# Add-ons. "no": packages it can't be added to. "inc": packages that already include it.
# "group": only one add-on per group can be picked.
ADDONS = [
    dict(id="pet-light", name="Light pet hair removal", price=35, what="For a little fur on the seats and carpet.",
         no=["Wash & Wax"], group="pet"),
    dict(id="pet-heavy", name="Heavy pet hair removal", price=75, what="For fur that's woven deep into carpets and seats.",
         no=["Wash & Wax"], group="pet"),
    dict(id="leather", name="Leather conditioner", price=50, what="Conditions leather seats to keep them soft and stop cracking.",
         no=["Wash & Wax"]),
    dict(id="sand", name="Excessive sand removal", price=100, what="Beach or ballfield sand worked out of the carpets, seats and crevices.",
         no=["Wash & Wax"]),
    dict(id="stained", name="My seats are heavily stained", price=100, what="Extra extraction for badly stained cloth seats. Text us photos first.",
         no=["Wash & Wax"]),
    dict(id="hl-stains", name="Heavy headliner stains", price=100, what="Extra time on a badly stained headliner.",
         no=["Wash & Wax"]),
    dict(id="miracle", name="I need a miracle", price=100, what="For cars in rough shape. No judgment. Text us photos so we can plan extra time.",
         no=["Wash & Wax"]),
    dict(id="bedbugs", name="Bed bug treatment", price=200, what="Extra treatment and time for a vehicle with bed bugs.",
         no=["Wash & Wax"]),
    dict(id="vomit", name="Throw-up cleanup", price=250, what="We clean it up and run an ozone machine to get rid of the odor.",
         no=["Wash & Wax"]),
]
# Membership: one plan, 2 visits a month. (vehicle group, monthly price, featured)
PLANS = [("Cars & sedans", 250, False), ("SUVs & trucks", 275, True), ("3rd-row SUVs & minivans", 300, False)]
MEMBER_PERKS = [("Priority scheduling", "Members get first pick of times."),
                ("15% off add-ons", "Every add-on, every visit."),
                ("$99 sign-up fee", "One time, for the deeper first clean. Waived with the free coating offer."),
                ("Protects your coating", "Frequent cleaning helps preserve your 5-year ceramic coating."),
                ("3-month minimum", "Then cancel any time.")]
# Exterior-only hand wash membership: 2 hand washes a month, whole service area, no coating offer.
WASH_PLANS = [("Cars & sedans", 89, False), ("SUVs & trucks", 99, True), ("3rd-row SUVs & minivans", 109, False)]
WASH_ITEMS = ["Hand wash", "Spray wax", "Wheels cleaned", "Tire shine", "Exterior windows"]
WASH_PERKS = [("Exterior only", "No interior work. Need the inside done? Add a one-time detail any time."),
              ("No sign-up fee", "Start with your first wash."),
              ("Priority scheduling", "Members get first pick of times."),
              ("3-month minimum", "Then cancel any time.")]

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
REVIEWS = [  # real Google reviews (excerpts) from our Google Business Profile
    ("Catelyn A.", "Ehis was amazing! He answered all of my questions, explained everything in detail, and made the entire process so easy. And let me tell you, my car looked ABSOLUTELY IMPECCABLE when they were done!! … If you’re thinking about getting your vehicle detailed, DO IT and book with Ehis!"),
    ("Gabrielle S.", "I texted them around 6:00 AM looking for a detailing so I could sell a car. They responded around 7:00 and were there at 8:00 ready to go. The car looked shiny and as new as it could possibly look."),
    ("Junior B.", "I got the wash and wax package, and I honestly can’t believe how good my car looks. The paint looks brand new again, and the shine is incredible. You can tell they really took their time instead of rushing through it."),
    ("Celene R.", "They arrived on time and showed excellent attention to detail from start to finish. Professional, friendly and highly skilled. … Left my car looking brand new."),
    ("Jason L.", "They scheduled me the next day, came out and did a bang up job. I couldn’t be more pleased driving my new clean truck. I highly recommend them."),
]
GOOGLE_REVIEWS_URL = "https://maps.google.com/?cid=186031889441672509"  # Glossline Google Business Profile listing (by listing ID)
FAQS = [
    ("Are you licensed and insured?",
     "Yes. Glossline is licensed and insured, so your vehicle is covered while we work on it."),
    ("What is the final price of my detail?",
     "It depends on size and condition. We confirm it on site before we start. Send photos for an exact quote ahead of time."),
    ("How long does it take?",
     "Usually 2 to 3 hours. A car in rough shape can take 4 to 5."),
    ("Which package is right for me?",
     "Outside only: Wash & Wax. Inside only: Interior Only. Full inside and out: Essential or Deluxe. Kids, pets, stains or selling the car: Supreme."),
    ("Why does it cost more than a car wash?",
     "We take as long as the car needs and clean every crevice, so it lasts. If you want a quick 30-minute wash, we're not the right fit."),
    ("Can a detail help when I sell or trade in my car?",
     "Yes. A clean car usually gets a better offer."),
    ("Do I need to provide water or electricity?", "No. We bring our own water and power."),
    ("Do I need to be home during the detail?", "No. Tell us how to reach the car when you book, and we'll let you know when it's done."),
    ("How do I book?", "Online only. Pick a package and a time and you're confirmed right away."),
    ("Do I pay before or after?", "After. You pay once the appointment is finished."),
    ("Do you offer multi-car discounts?", "Yes, we do. Let us know how many vehicles when you book."),
    ("Will you come to my location?",
     "Yes. We cover Spring, Tomball, Cypress, Houston (including River Oaks, Memorial, the Heights and City Centre), Willowbrook, Cypresswood and Louetta, plus Magnolia, The Woodlands, Katy, Humble, Sugar Land and Pearland."),
    ("Is there a travel fee?",
     "$50 per visit for Magnolia, The Woodlands, Katy, Humble, Sugar Land and Pearland, waived for 2+ vehicles. Nowhere else."),
    ("Do you offer same-day service?", "Yes, when a spot is open. Text us and we'll fit you in if we can."),
    ("How does the membership work?",
     "2 details a month (every 2 weeks): $250 a month for cars, $275 for SUVs and trucks, $300 for 3rd-row SUVs and minivans. $99 one-time sign-up fee, 3-month minimum, then month to month. Members get priority scheduling and 15% off add-ons. A 12-month commitment adds a free 5-year ceramic coating and waives the sign-up fee. Frequent cleaning also helps preserve the 5-year ceramic coating."),
    ("Do you have an exterior-only membership?",
     "Yes. The Hand Wash Membership is 2 exterior hand washes a month (every 2 weeks): $89 a month for cars, $99 for SUVs and trucks, $109 for 3rd-row SUVs and minivans. Each wash includes a hand wash, spray wax, wheels cleaned, tire shine and exterior windows. No interior work, no sign-up fee, 3-month minimum, then month to month. It does not include the free ceramic coating."),
    ("Is this still CarPlay Mobile Detailing?", "Yes. CarPlay Mobile Detailing is now Glossline. Same owner, same team, same standards."),
]

CITIES = [
    dict(slug="spring", name="Spring", photo="066",
         intro="Spring is home base for a lot of our regulars. We pull up to your driveway, office lot or apartment garage and get to work, so your Saturday stays yours."),
    dict(slug="tomball", name="Tomball", photo="047",
         intro="From trucks that work all week to the family SUV, we detail vehicles all over Tomball without you having to drive anywhere."),
    dict(slug="cypress", name="Cypress", photo="071",
         intro="Cypress has a lot of driveways, and we'll come to yours. Book online and a fully equipped Glossline technician shows up ready to work."),
    dict(slug="katy", name="Katy", photo="114", fee=True,
         intro="We bring the full Glossline detail to Katy, at your home or your office, on your schedule."),
    dict(slug="the-woodlands", name="The Woodlands", photo="098", fee=True,
         intro="Whatever your village in The Woodlands, we'll come to you. No drop-off, no waiting room, just a detailed car in your driveway."),
    dict(slug="houston", name="Houston", photo="064",
         intro="We detail cars across Houston, including downtown. Book a time and we'll come to your home, office or parking garage."),
    dict(slug="magnolia", name="Magnolia", photo="105", fee=True,
         intro="We make the trip up to Magnolia so you don't have to drive anywhere. Your technician arrives fully equipped and details the car in your driveway."),
    dict(slug="humble", name="Humble", photo="080", fee=True,
         intro="We detail cars across Humble and Atascocita, at home or at work, on a schedule that suits you."),
    dict(slug="sugar-land", name="Sugar Land", photo="003", fee=True,
         intro="Glossline comes to Sugar Land. Book online and we'll show up ready to work, so your car gets detailed while you get on with your day."),
    dict(slug="pearland", name="Pearland", photo="117", fee=True,
         intro="We cover Pearland too. Pick a package, choose a time, and a Glossline technician comes to you fully equipped."),
]
NEIGHBORHOODS = ["River Oaks", "Memorial", "the Heights", "City Centre", "Willowbrook", "Cypresswood", "Louetta"]
# Neighborhood landing pages. Every one leads with the membership and the free ceramic coating offer. None has a travel fee.
HOODS = [
    dict(slug="river-oaks", name="River Oaks", city="Houston", photo="098",
         near="River Oaks Boulevard, Highland Village and the streets off Westheimer and Kirby",
         intro="Keep the daily driver and the weekend car looking showroom-new, without leaving the house.",
         why="Nice cars deserve protected paint. The free 5-year ceramic coating keeps the gloss deep and makes every visit after that faster and cleaner."),
    dict(slug="memorial", name="Memorial", city="Houston", photo="003",
         near="the Memorial Villages, Bunker Hill and the homes along Memorial Drive and I-10",
         intro="Big trees, busy families and long commutes. We keep your cars clean right in your driveway.",
         why="Pollen, sap and leaves stick to bare paint. A ceramic coating sheds them, and a visit every two weeks keeps the inside family-ready."),
    dict(slug="the-heights", name="the Heights", title="The Heights", city="Houston", photo="066",
         near="Heights Boulevard, 19th Street, Woodland Heights and Norhill",
         intro="Street parking or a bungalow driveway, we come to you with our own water and power.",
         why="Cars parked outside take a beating from sun and rain. The coating protects the paint, and regular visits keep it looking new."),
    dict(slug="city-centre", name="City Centre", city="Houston", photo="114",
         near="CityCentre, Town & Country and the Memorial City area off I-10 and Beltway 8",
         intro="Detailed at your office lot or apartment garage while you work. No hose or outlet needed.",
         why="Garage parking, gym runs, takeout in the car. A membership keeps it clean without you ever scheduling a full rescue."),
    dict(slug="willowbrook", name="Willowbrook", city="Houston", photo="045",
         near="the Willowbrook area, Champions and the neighborhoods along FM 1960 and Highway 249",
         intro="Your car gets detailed at home or at work while you get on with your day.",
         why="Highway 249 traffic means bugs, brake dust and road film. A ceramic coating keeps them from sticking, and every-2-weeks visits keep the car fresh."),
    dict(slug="cypresswood", name="Cypresswood", city="Spring", photo="071",
         near="the neighborhoods along Cypresswood Drive, including Champion Forest and the streets between I-45 and Highway 249",
         intro="Cypresswood is right in our home area. We're nearby most days, so getting a spot is easy.",
         why="Kids, pets and sports gear take over the back seat. A membership keeps it under control, and the coating keeps the outside glossy."),
    dict(slug="louetta", name="Louetta", city="Spring", photo="080",
         near="the neighborhoods along Louetta Road, Klein and the streets off Kuykendahl",
         intro="We're in the Louetta area most days, so it's easy to get a spot on the schedule.",
         why="School runs and daily commutes add up fast. Every-2-weeks visits keep the car clean, and the free coating protects the paint for 5 years."),
    # Tomball / Cypress neighborhoods (Dec 2026)
    dict(slug="lakes-at-northpointe", name="Lakes at Northpointe", city="Tomball", photo="039",
         near="the gated streets off Spring Cypress Road between Highway 249 and Grant Road",
         intro="Lakeside homes, gated streets and busy families. We detail right in your driveway.",
         why="Lake breezes, pollen and Texas sun are hard on paint. A ceramic coating protects it, and every-2-weeks visits keep the inside fresh."),
    dict(slug="lakewood-grove", name="Lakewood Grove", city="Tomball", photo="049",
         near="the Lakewood Grove streets in the Northpointe and Lakewood area of Tomball",
         intro="We're in the Lakewood area most days, so getting a spot on the schedule is easy.",
         why="Tree-lined streets mean sap and pollen on the paint. The free ceramic coating sheds them, and regular visits keep the car looking new."),
    dict(slug="lakewood-glen", name="Lakewood Glen", city="Cypress", photo="062",
         near="the neighborhood off Grant Road and Louetta Road",
         intro="Your car gets detailed at home while you get on with your day.",
         why="Big oak trees and daily commutes add up. A membership keeps the car clean on a schedule, and the coating protects the paint for 5 years."),
    dict(slug="heatherwood-village", name="Heatherwood Village", city="Tomball", photo="073",
         near="the streets off Louetta Road and Grant Road, near the Faulkey Gully trail",
         intro="Mature trees, shady streets and plenty of family cars. We bring the detail to your driveway.",
         why="Shade trees drop sap and leaves on the paint. A ceramic coating keeps them from sticking, and every-2-weeks visits keep the family car under control."),
    dict(slug="lakewood-forest", name="Lakewood Forest", city="Tomball", photo="081",
         near="the Lakewood Forest sections on both sides of the Tomball and Cypress line, off Louetta and Grant",
         intro="Lakewood Forest is right in our home area. We're nearby most days.",
         why="Pollen, leaves and long drives on 249 wear down paint and interiors. The coating protects the outside, and a membership keeps the inside clean."),
    dict(slug="mill-ridge-north", name="Mill Ridge North", city="Cypress", photo="096",
         near="Mill Ridge Drive, Millvan Drive and the streets around the community pool and park",
         intro="We detail at your home with our own water and power. No hose or outlet needed.",
         why="Daily driving and Texas weather take a toll. Every-2-weeks visits keep the car clean, and the free coating keeps the paint glossy."),
    dict(slug="cypress-creek-estates", name="Cypress Creek Estates", city="Cypress", photo="099",
         near="the Cypress Creek Estates streets in north Cypress (77429)",
         intro="Bigger homes and bigger vehicles. We detail them right where they're parked.",
         why="Trucks and SUVs collect dust, bugs and road film fast. A ceramic coating makes them easier to keep clean, and regular visits keep them sharp."),
    dict(slug="timberlake-estates", name="Timberlake Estates", city="Cypress", photo="117",
         near="Timberlake Drive, Park Forest Drive and Lake Forest Drive",
         intro="Big lots and long driveways mean plenty of room for us to work. We come to you.",
         why="Wooded lots mean sap, leaves and pollen on the paint. The free ceramic coating protects it, and every-2-weeks visits keep it looking new."),
    dict(slug="towne-lake", name="Towne Lake", city="Cypress", photo="045",
         near="the Towne Lake neighborhoods off Barker Cypress Road and Highway 290, near The Boardwalk",
         intro="Lake life, boat days and busy weekends. We keep your car clean without you leaving home.",
         why="Lake trips, sun and sprinklers leave water spots and grime. A ceramic coating repels them, and every-2-weeks visits keep the car ready."),
    dict(slug="bridgeland", name="Bridgeland", city="Cypress", photo="003",
         near="the Bridgeland villages off Bridgeland Creek Parkway, Fry Road and the Grand Parkway",
         intro="New homes, new cars. Protect them from day one, detailed right in your driveway.",
         why="Wide-open sun and Grand Parkway commutes wear down new paint fast. Lock in a free 5-year ceramic coating while the car still looks new."),
    dict(slug="tomball-apartments", name="Tomball apartments", title="Tomball Apartments", h1="Car detailing at your Tomball apartment.", city="Tomball", photo="114",
         near="apartment communities all over Tomball",
         intro="Live in an apartment? We detail your car in your parking lot or garage. No hose or outlet needed.",
         why="No driveway, no problem. We bring our own water and power, and a membership keeps your car clean without you ever finding a car wash.",
         apts=["Stone Loch", "Camden Northpointe", "Bridgewater", "Marymont", "Rudel Crossing", "Oak Bend", "Augusta Meadows",
               "Willow Creek", "The Tennyson at Tomball", "Haven at Treeline", "Everlee", "Lakewood Apartments"]),
    # Upscale neighborhoods (Dec 2026)
    dict(slug="willowcreek-ranch", name="Willowcreek Ranch", city="Tomball", photo="098",
         near="the gated estates off Willowcreek Ranch Road in Tomball",
         intro="Acreage estates and garages full of cars worth protecting. We come to you, gate and all.",
         why="Luxury paint deserves real protection. The free 5-year ceramic coating keeps it deep and glossy, and every-2-weeks visits keep every car ready to drive."),
    dict(slug="gleannloch-farms", name="Gleannloch Farms", city="Spring", photo="066",
         near="Spring Cypress Road east of Highway 249, around the Gleannloch Pines golf course",
         intro="Golf, lakes and long drives on the Grand Parkway. We detail your car at home while you enjoy them.",
         why="Golf course sprinklers, lake air and Texas sun leave spots and fade paint. A ceramic coating protects it, and regular visits keep it showroom-clean."),
    dict(slug="northgate-forest", name="Northgate Forest", city="Houston", photo="003",
         near="the gated golf community near FM 1960 and TC Jester Boulevard",
         intro="A gated golf community deserves cars that match. We come to you and detail in your driveway.",
         why="High-end paint shows every swirl and water spot. The free ceramic coating protects it for 5 years, and every-2-weeks visits keep it flawless."),
    dict(slug="timberlake-village", name="Timberlake Village", city="Tomball", photo="081",
         near="Timberlake Creek Road and the acre-plus wooded lots of Timberlake Village",
         intro="Big wooded lots, long driveways and hard-working trucks. We detail them right where they're parked.",
         why="Trees and long gravel or country drives coat cars in dust and sap. A ceramic coating makes them easier to clean, and a membership keeps them that way."),
    dict(slug="wildwood-at-northpointe", name="Wildwood at Northpointe", city="Tomball", photo="049",
         near="the Wildwood at Northpointe neighborhoods just off Highway 249 and the Grand Parkway",
         intro="Newer homes and newer cars. Protect them early, detailed right in your driveway.",
         why="New paint is the best time to coat it. Join the every-2-weeks membership and get a free 5-year ceramic coating before swirls and stains set in."),
    dict(slug="coles-crossing", name="Coles Crossing", city="Cypress", photo="062",
         near="the Coles Crossing neighborhoods off Highway 290 and north on Barker Cypress Road",
         intro="Tree-lined streets, trails and busy family schedules. We bring the detail to your driveway.",
         why="Mature trees mean sap and pollen on the paint. The free ceramic coating sheds them, and every-2-weeks visits keep the family car clean."),
    dict(slug="falls-at-champion-forest", name="Falls at Champion Forest", city="Spring", photo="105",
         near="the gated streets off Champion Forest Drive and Herts Road, between Louetta and Cypresswood",
         intro="Gated custom homes and cars to match. We come through the gate and detail in your driveway.",
         why="Custom homes usually mean nice cars. The free 5-year ceramic coating protects that paint, and every-2-weeks visits keep it spotless."),
    dict(slug="spring-creek-estates", name="Spring Creek Estates", city="Tomball", photo="071",
         near="the gated, wooded lots off Brown Road and Orchard Grove Drive, near Highway 249",
         intro="Big wooded lots, 4-car garages and plenty of vehicles. We detail them all in one visit.",
         why="Wooded lots mean sap, pollen and leaves on the paint. A ceramic coating keeps them from sticking, and a membership keeps every car clean."),
    dict(slug="treeline", name="Treeline", city="Tomball", photo="047",
         near="the gated Treeline and Treeline North neighborhoods off North Eldridge Parkway",
         intro="A gated community with busy families. We come to you, so the cars get done while you get on with your day.",
         why="Family SUVs and daily commutes add up fast. Every-2-weeks visits keep the inside fresh, and the free coating keeps the outside glossy."),
    dict(slug="benders-landing", name="Bender's Landing", city="Spring", photo="117",
         near="Bender's Landing Estates and Castle Court, off Rayford Road near the Grand Parkway",
         intro="Acre lots, lakes and long wooded driveways. We bring our own water and power and detail right on your property.",
         why="Wooded acreage means sap, pollen and dust. The free 5-year ceramic coating protects the paint, and every-2-weeks visits keep it looking new."),
]
# Only the wealthiest neighborhood in each area gets its own page. The others stay listed above (easy to restore)
# but are built as forwarding pages to their city page, so old links and search rankings carry over.
# The Heights came back Dec 29, 2026: new location, and the printed door hangers link to /the-heights/.
KEEP_HOODS = ["the-heights", "river-oaks", "benders-landing", "willowcreek-ranch", "towne-lake"]
RETIRED_HOODS = [(h["slug"], h["city"].lower().replace(" ", "-")) for h in HOODS if h["slug"] not in KEEP_HOODS]
HOODS = [h for h in HOODS if h["slug"] in KEEP_HOODS]

FEE_NOTE = "$50 travel fee for Magnolia, The Woodlands, Katy, Humble, Sugar Land and Pearland. Waived when you book 2 or more vehicles."

QUOTE_EMAIL = "info@glosslinetx.com"
LOW_PRICE = min(int(p["prices"][0]) for p in PACKAGES)  # lowest one-time package price, used in meta descriptions
PHONE_DIGITS = "7133025350"  # keep in sync with PHONE in assets/site.js
PHONE_PRETTY = f"({PHONE_DIGITS[:3]}) {PHONE_DIGITS[3:6]}-{PHONE_DIGITS[6:]}"


def fill_phone(html):
    """Put the phone number in the HTML itself (not only via JS), so search engines and no-JS visitors see it."""
    html = html.replace('data-phone="tel" href="#"', f'data-phone="tel" href="tel:+1{PHONE_DIGITS}"')
    html = html.replace('data-phone="sms" href="#"', f'data-phone="sms" href="sms:+1{PHONE_DIGITS}"')
    return html.replace('<span class="num"></span>', f'<span class="num">{PHONE_PRETTY}</span>')
import datetime
TODAY = datetime.date.today().isoformat()
import hashlib as _h
SHOP = dict(street="11424 Spring Cypress Rd, Unit A3", city="Tomball", state="TX", zip="77377")  # keep identical everywhere, including Google Business Profile
SHOP_LINE = f"{SHOP['street']}, {SHOP['city']}, {SHOP['state']} {SHOP['zip']}"
GA4_ID = "G-PGJYMJBP3D"  # Google Analytics 4 Measurement ID ("G-XXXXXXXXXX"). Paste it here and rebuild to switch Analytics on.
GOOGLE_ADS_ID = "AW-17873053982"  # Google Ads tag
GTAG = f"""<script async src="https://www.googletagmanager.com/gtag/js?id={GOOGLE_ADS_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GOOGLE_ADS_ID}');{f"gtag('config','{GA4_ID}');" if GA4_ID else ""}</script>"""
META_PIXEL_ID = "1862089544525446"  # Meta (Facebook/Instagram) Pixel
PIXEL = f"""<script>!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','{META_PIXEL_ID}');fbq('track','PageView');</script>
<noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id={META_PIXEL_ID}&ev=PageView&noscript=1"></noscript>"""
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
        "address": {"@type": "PostalAddress", "streetAddress": SHOP["street"], "addressLocality": SHOP["city"],
                    "addressRegion": SHOP["state"], "postalCode": SHOP["zip"], "addressCountry": "US"},
        "geo": {"@type": "GeoCoordinates", "latitude": 30.0136, "longitude": -95.5983},
        "areaServed": [{"@type": "City", "name": c["name"] + ", TX"} for c in CITIES] +
                      [{"@type": "Place", "name": n + ", Houston, TX"} for n in ("River Oaks", "Memorial", "The Heights", "City Centre", "Willowbrook", "Cypresswood", "Louetta")],
        "knowsAbout": ["mobile car detailing", "interior detailing", "seat shampoo and stain removal", "pet hair removal",
                       "hand wash and wax", "clay bar treatment", "ceramic coating", "fleet detailing"],
        "potentialAction": {"@type": "ReserveAction", "target": {"@type": "EntryPoint", "urlTemplate": SITE + "/#book"}},
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Mobile detailing packages and add-ons", "itemListElement": offers},
        "sameAs": SAME_AS,
    }


GIFT_URL = "https://app.urable.com/virtual-shop/HjsLaeZbSEwOreS89EKc/T8lMlb1LsTJZRPt7BKAV"  # Urable eGift Cards (private category link)


def menu_panel():
    svc = [("/#packages", "Prices &amp; packages"), ("/#membership", "Membership"), ("/ceramic-coating/", "Ceramic coating"),
           ("/interior-detailing/", "Interior detailing"), ("/pet-hair-removal/", "Pet hair removal"),
           ("/semi-truck-interior/", "Semi truck interior"), ("/fleet-detailing/", "Fleet detailing"), ("/commercial-vehicle-detailing/", "Commercial vans &amp; trucks"), ("/paint-correction/", "Paint correction"), ("/engine-bay-cleaning/", "Engine bay cleaning"), ("/headlight-restoration/", "Headlight restoration"), ("/golf-cart-atv-detailing/", "Golf cart &amp; ATV"), ("/upholstery-cleaning/", "Couch &amp; upholstery"), ("/window-tinting/", "Window tinting"), ("/ceramic-tint/", "Ceramic tint"), ("/window-tint-removal/", "Window tint removal"), ("/rv-detailing/", "RV detailing"), ("/heavy-equipment-detailing/", "Heavy equipment"), ("/pressure-washing/", "Pressure washing")]
    more = [("/gift-cards/", "Gift cards"), ("/#quote", "Get a quote"), ("/#reviews", "Reviews"), ("/#work", "Our work"), ("/#area", "Service areas map")]
    col = lambda t, items: f'<div class="mcol"><p class="mh">{t}</p>' + "".join(f'<a href="{h}">{n}</a>' for h, n in items) + "</div>"
    areas = [(f"/{c['slug']}/", e(c["name"])) for c in CITIES]
    return ('<div class="mpanel">' + col("Services", svc) + col("Areas", areas) + col("More", more)
            + '<div class="mfoot"><a class="btn pri book-link" href="#book">Book online</a><a class="btn line" data-phone="tel" href="#">Call <span class="num"></span></a><a class="btn line" data-phone="sms" href="#">Text us</a></div></div>')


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
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
{ldtxt}
{PIXEL}
{GTAG}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<nav aria-label="Main"><div class="wrap">
  <a class="logo" href="/" aria-label="Glossline home"><span class="wm">GLOSSLINE</span><span class="ul"></span><small>MOBILE DETAILING</small></a>
  <div class="links">
    <a href="/#packages">Prices</a><a href="/#membership">Membership</a><a href="/#reviews">Reviews</a><a href="/#area">Areas</a><a href="/gift-cards/">Gift cards</a>
  </div>
  <div class="navcta"><details class="menu"><summary aria-label="Open menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg><span>Menu</span></summary>{menu_panel()}</details><a class="btn pri book-link" href="#book">Book online</a></div>
</div></nav>
<main id="main">
"""


def foot():
    city_links = "".join(f'<a href="/{c["slug"]}/">{e(c["name"])}</a>' for c in CITIES) + "".join(f'<a href="/{h["slug"]}/">{e(h.get("title", h["name"]))}</a>' for h in HOODS)
    return f"""</main>
<footer><div class="wrap">
  <div class="fbrand"><a class="logo" href="/" aria-label="Glossline home"><span class="wm">GLOSSLINE</span><span class="ul"></span><small>MOBILE DETAILING</small></a><div class="social"><a href="https://www.instagram.com/glosslinetx/" target="_blank" rel="noopener" aria-label="Glossline on Instagram"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg></a><a href="https://www.tiktok.com/@glosslinetx" target="_blank" rel="noopener" aria-label="Glossline on TikTok"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M16.6 3c.4 2.2 1.8 3.6 4 3.8v3.1c-1.5 0-2.9-.4-4-1.2v6.1c0 3.3-2.6 5.7-5.8 5.7S5 18.1 5 15s2.6-5.6 5.8-5.6c.3 0 .6 0 .9.1v3.2a2.6 2.6 0 0 0-.9-.2c-1.4 0-2.6 1.1-2.6 2.5s1.2 2.5 2.6 2.5 2.6-1.1 2.6-2.6V3z"/></svg></a><a href="https://www.facebook.com/glosslinetx" target="_blank" rel="noopener" aria-label="Glossline on Facebook"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.6-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.9v3h2.6V21z"/></svg></a></div></div>
  <div class="fl">{"".join(f'<a href="/{v["slug"]}/">{e(v["name"])}</a>' for v in SERVICES)}{city_links}<a href="/car-detailing-cost-houston/">Price guide</a><a href="/how-often-to-detail-car-houston/">How often to detail</a><a href="/ceramic-coating-vs-wax/">Coating vs. wax</a>{"".join(f'<a href="/{x["slug"]}/">{e(x["foot"])}</a>' for x in ARTICLES)}<a href="/semi-truck-interior/">Semi truck interior</a><a href="/gift-cards/">Gift cards</a><a data-phone="tel" href="#"><span class="num"></span></a><a href="mailto:info@glosslinetx.com">info@glosslinetx.com</a></div>
  <div class="faddr"><b>Shop:</b> {SHOP_LINE}. We detail at your home or office.</div>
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
      <p class="vhint2">Pick a package, then add extras.</p>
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
      <p class="sum-note">Pick the same package and add-ons when you book. Final price confirmed on site.</p>
    </aside>
  </div>"""


def finder(place="Houston", go=("See my price", "#packages")):
    """Safelite-style 'get started' box that sits in the hero."""
    return f"""<div class="gbox">
    <label for="vsearch" class="vlabel">What do you drive?</label>
    <div class="vbox">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>
      <input id="vsearch" type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="vlist" autocomplete="off" placeholder="e.g. Honda CR-V, Tahoe, F-150">
      <ul id="vlist" role="listbox" aria-label="Matching vehicles" hidden></ul>
    </div>
    <p id="vresult" class="vresult" role="status" hidden></p>
    <div class="gctas"><a class="btn pri nofocus" href="{go[1]}">{e(go[0])}</a><a class="btn line book-link" href="#book">Book online</a></div>
    <p class="grate"><span class="rstars">{STAR*5}</span><b>5.0</b> from 700+ Google reviews · You pay after</p>
    <p class="glic"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg><b>Licensed &amp; insured</b></p>
    <a class="g10" href="#offer10"><span class="g10t">New customer?</span> <b>Get 10% off</b> your first detail &rarr;</a>
  </div>"""


def packages(heading="Packages and prices"):
    sizes = "".join(f'<button type="button" aria-pressed="{str(i == 0).lower()}">{e(s)}</button>' for i, s in enumerate(SIZES))
    return f"""<section class="band" id="packages"><div class="wrap">
  <div class="head split"><div style="display:grid;gap:12px"><span class="eyebrow">Detail packages</span><h2>{e(heading)}</h2></div>
    <div class="sizes" role="group" aria-label="Vehicle size">{sizes}</div></div>
  <div class="pkgs four">{''.join(pkg_card(p) for p in PACKAGES)}</div>
  {builder()}
  {price_table()}
  <p class="note">Starting prices. We confirm the final price on site before we start, based on size and condition. You pay after.</p>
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
      <p class="fine">Coating value: $999 small car, $1,149 mid-size SUV, $1,299 truck, $1,500 3rd-row SUV, $1,349 minivan. Cancel before 12 months and you pay the unused part of that value, prorated by month (for a small car, $83.25 for each month left). One vehicle per plan. The coating has no cash value.</p>
    </div>
    <div class="offer-r">
      <span class="eyebrow">Coating includes</span>
      <ul>{inc}</ul>
      <a class="btn pri book-link" href="#book">Claim the offer</a>
    </div>
  </aside>"""


def coat_banner(place=None):
    where = f"{e(place)} drivers: " if place else ""
    return f"""<section class="cbanner"><div class="wrap">
  <span class="cb-tag">Member offer</span>
  <p class="cb-h">{where}<b>Free 5-year ceramic coating</b> when you join the every-2-weeks membership.</p>
  <p class="cb-s">A $999 to $1,500 value. No sign-up fee. 12-month commitment, <a href="#membership">see terms</a>.</p>
  <a class="btn ink" href="#membership">See membership</a>
</div></section>"""


def membership(heading="Maintenance membership", lede="2 details a month, every 2 weeks. Stay clean all year."):
    plans = "".join(f"""<article class="plan{' feat' if f else ''}"><span class="veh">{e(v)}</span>
  <div class="price">$<b class="pn">{w}</b><span>/month</span></div>
  <span class="visits">2 details a month</span>
  <span class="per">${("%.2f" % (w / 2)).replace(".00", "")} a visit</span>
  <a class="btn {'pri' if f else 'ink'} book-link" href="#book">Join the membership</a></article>""" for v, w, f in PLANS)
    perks = "".join(f"<div><b>{e(t)}</b>{e(d)}</div>" for t, d in MEMBER_PERKS)
    return f"""<section class="band paper" id="membership"><div class="wrap">
  <div class="head split">
    <div style="display:grid;gap:14px"><span class="eyebrow">Membership</span><h2>{e(heading)}</h2>
      <p class="lede">{e(lede)}</p></div>
  </div>
  <div class="plans">{plans}</div>
  {coating_offer()}
  <div class="incl">{perks}</div>
  {wash_membership()}
</div></section>"""


def wash_membership():
    plans = "".join(f"""<article class="plan{' feat' if f else ''}"><span class="veh">{e(v)}</span>
  <div class="price">$<b class="pn">{w}</b><span>/month</span></div>
  <span class="visits">2 hand washes a month</span>
  <span class="per">${("%.2f" % (w / 2)).replace(".00", "")} a wash</span>
  <a class="btn {'pri' if f else 'ink'}" href="https://app.urable.com/virtual-shop/HjsLaeZbSEwOreS89EKc/x8ZRMHgSeLJXOkd5iNVb" target="_blank" rel="noopener">Join the Hand Wash Membership</a></article>""" for v, w, f in WASH_PLANS)
    perks = "".join(f"<div><b>{e(t)}</b>{e(d)}</div>" for t, d in WASH_PERKS)
    inc = ", ".join(WASH_ITEMS).lower().capitalize()
    return f"""<div class="head split" id="wash-membership" style="margin-top:56px">
    <div style="display:grid;gap:14px"><span class="eyebrow">Exterior only</span><h2>Hand Wash Membership</h2>
      <p class="lede">A hand wash every 2 weeks, at your home or office. {e(inc)}. No interior.</p></div>
  </div>
  <div class="plans">{plans}</div>
  <div class="incl">{perks}</div>"""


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
    <p class="lede">Drag the slider. Real cars, no filters.</p></div>
  <div class="bas">{''.join(ba_fig(s, c) for s, c in [b for b in BA if b[0] not in skip][:n])}</div>
</div></section>"""


def gallery(items):
    figs = "".join(f'<img src="/img/work/{f}.webp" alt="{e(a)}" loading="lazy" width="900" height="675">' for f, a in items)
    return f"""<section class="band" id="gallery"><div class="wrap">
  <div class="head"><span class="eyebrow">The finish</span><h2>From daily drivers to supercars</h2>
    <p class="lede">Every one of these was detailed on site, in a driveway or parking lot.</p></div>
  <div class="gal">{figs}</div>
</div></section>"""


RECENT = [  # (file stem, alt, width, height, css class, object-position) - newest customer photos, home page
    ("urus-black", "A black Lamborghini Urus with a deep gloss after a Glossline exterior detail", 2576, 1932, "big", ""),
    ("corvette-c8-black", "A black C8 Corvette detailed on site, with the Glossline van behind it", 1932, 2576, "", "50% 62%"),
    ("amg-gle-black", "A black Mercedes-AMG GLE detailed in a customer's driveway", 1932, 2576, "", "40% 72%"),
    ("acura-integra-black", "A black Acura Integra after a driveway detail, with the Glossline van parked behind", 1932, 2576, "", "40% 68%"),
    ("corvette-c8-interior", "A Corvette interior with suede and red leather seats, cleaned and conditioned", 2576, 1862, "", "45% 50%"),
]


def recent_work():
    figs = "".join(
        f'<figure class="wk-i {c}"><img{f' style="object-position:{pos}"' if pos else ""} src="/img/work/{n}-1200.webp" '
        f'srcset="/img/work/{n}-640.webp 640w, /img/work/{n}-1200.webp 1200w" sizes="(max-width:700px) 50vw, 33vw" '
        f'alt="{e(a)}" loading="lazy" width="{w}" height="{h}"></figure>' for n, a, w, h, c, pos in RECENT)
    return f"""<section class="band paper" id="work"><div class="wrap">
  <div class="head"><span class="eyebrow">Recent work</span><h2>Fresh off the driveway</h2><p class="lede">Real customer cars, detailed where they park.</p></div>
  <div class="wk">{figs}</div>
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


WHY = [  # (icon, title, one line, link text, link)
    ("pin", "We come to you", "Home, office or apartment lot. We bring water and power.", "See our areas", "#area"),
    ("shield", "Free ceramic coating", "5 years of protection when you join the every-2-weeks plan.", "See membership", "#membership"),
    ("tag", "Upfront prices", "Prices by vehicle size, confirmed before we start.", "See prices", "#packages"),
    ("card", "Pay after", "You only pay once you've seen the result.", "How it works", "#how"),
    ("star", "Top-rated in Houston", "5.0 stars from 700+ Google reviews.", "Read reviews", "#reviews"),
    ("camera", "Need a custom price?", "Send photos and get an exact quote, usually same day.", "Get a quote", "#quote"),
]
ICONS = {
    "star": '<path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/>',
    "pin": '<path d="M12 21s-6-5.6-6-10.5a6 6 0 0 1 12 0C18 15.4 12 21 12 21z"/><circle cx="12" cy="10.5" r="2.2"/>',
    "detail": '<path d="M4 20l7-7M14 4l6 6-6 2-2 6-6-6 6-2z"/>',
    "tag": '<path d="M3 12V4h8l9 9-8 8z"/><circle cx="7.5" cy="8.5" r="1.4"/>',
    "card": '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18M7 15h4"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "shield": '<path d="M12 3l7 3v5c0 4.6-3 8.4-7 10-4-1.6-7-5.4-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    "camera": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
}


def why(heading="Detailing made easy"):
    cards = "".join(f"""<div class="why-c"><span class="why-i"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[i]}</svg></span>
      <h3>{e(t)}</h3><p>{e(d)}</p><a class="tlink" href="{h}">{e(lt)} &rarr;</a></div>""" for i, t, d, lt, h in WHY)
    return f"""<section class="band" id="why"><div class="wrap">
  <div class="head"><h2>{e(heading)}</h2></div>
  <div class="why">{cards}</div>
</div></section>"""


TRAVEL_TOWNS = {  # $50 travel fee areas: names and ZIP codes, used by the instant estimate
    "Magnolia": ["77354", "77355"], "The Woodlands": ["77380", "77381", "77382", "77384", "77385", "77387"],
    "Katy": ["77449", "77450", "77491", "77492", "77493", "77494"], "Humble": ["77338", "77339", "77345", "77346", "77347", "77396"],
    "Sugar Land": ["77478", "77479", "77487", "77496", "77498"], "Pearland": ["77581", "77584", "77588"]}
TRAVEL_FEE = 50
MEMBER_SIGNUP = 99


def quote():
    pk = "".join(f'<option>{e(p["name"])}</option>' for p in PACKAGES)
    est = {"sizes": SIZES, "semi": SEMI["price"], "fee": TRAVEL_FEE, "towns": TRAVEL_TOWNS, "signup": MEMBER_SIGNUP,
           "plans": [PLANS[0][1], PLANS[0][1], PLANS[1][1], PLANS[2][1]],  # by vehicle size: car, SUV, 3rd-row/truck, minivan
           "pkgs": {p["name"]: [float(x) for x in p["prices"]] for p in PACKAGES},
           "adds": [{"id": a["id"], "name": a["name"], "price": a["price"], "no": a.get("no", []), "group": a.get("group", "")} for a in ADDONS]}
    sizes = "".join(f'<option value="{i}">{e(n)}</option>' for i, n in enumerate(SIZES)) + '<option value="9">Large van (Sprinter, Transit)</option><option value="8">Semi truck</option>'
    chips = "".join(f'<label class="qchip"><input type="checkbox" name="extras" value="{e(a["name"])}" data-id="{a["id"]}"><span>{e(a["name"])} <i>+${a["price"]}</i></span></label>' for a in ADDONS)
    return f"""<section class="band paper" id="quote"><div class="wrap qwrap">
  <div class="qintro">
    <span class="eyebrow">Instant quote</span>
    <h2>Get your price in seconds</h2>
    <p class="lede">Enter your vehicle and what it needs. Your estimate updates as you go. Send it to us with photos and we'll lock in an exact price, usually same day.</p>
    <p class="qalt">Prefer to text? <a data-phone="sms" href="#">Send photos by text</a></p>
  </div>
  <form class="qform" id="qform" action="https://formsubmit.co/{QUOTE_EMAIL}" method="POST" enctype="multipart/form-data" data-est="{e(json.dumps(est, separators=(',', ':')))}">
    <input type="hidden" name="_subject" value="New quote request from glosslinetx.com">
    <input type="hidden" name="_template" value="table">
    <input type="hidden" name="came_from" data-src>
    <input type="hidden" name="_next" value="{SITE}/?quote=sent#quote">
    <input type="hidden" name="instant_estimate" data-qestv>
    <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div class="qrow">
      <label>Vehicle (year, make, model)<input name="vehicle" placeholder="e.g. 2021 Toyota Highlander" autocomplete="off" required></label>
      <label>Number of vehicles<select name="vehicles"><option>1</option><option>2</option><option>3</option><option>4+ / fleet</option></select></label>
    </div>
    <div class="qrow">
      <label>Vehicle size<select name="vehicle_size" data-qsize>{sizes}</select><small class="qhint" data-qhint>Type your vehicle and we'll pick this for you.</small></label>
      <label>Service<select name="service">{pk}<option>Maintenance membership</option><option>Hand Wash Membership (exterior only)</option><option>5-year ceramic coating</option><option selected>Not sure, recommend one</option></select></label>
    </div>
    <fieldset class="qx"><legend>Anything extra? <span>(optional)</span></legend><div class="qchips">{chips}</div></fieldset>
    <label>ZIP code or city<input name="location" autocomplete="postal-code" placeholder="e.g. 77379 or Spring" required></label>
    <div class="qest" data-qest aria-live="polite"></div>
    <div class="qrow">
      <label>Full name<input name="name" autocomplete="name" required></label>
      <label>Phone<input name="phone" type="tel" autocomplete="tel" required></label>
    </div>
    <div class="qrow">
      <label>Email<input name="email" type="email" autocomplete="email"></label>
      <label>Preferred date<input name="preferred_date" type="date"></label>
    </div>
    <label>Tell us about the condition<textarea name="details" rows="3" placeholder="Stains, pet hair, smells, scratches, anything we should know"></textarea></label>
    <label class="qfile">Photos (optional, up to 5)<input name="attachment" type="file" accept="image/*" multiple></label>
    <fieldset class="qpref"><legend>Best way to reach you</legend>
      <label><input type="radio" name="contact_by" value="Text" checked> Text</label>
      <label><input type="radio" name="contact_by" value="Call"> Call</label>
      <label><input type="radio" name="contact_by" value="Email"> Email</label>
    </fieldset>
    <button class="btn pri" type="submit">Send my quote</button>
    <p class="qnote" role="status" aria-live="polite"></p>
    <p class="qfine">We only use your details to send your quote. No spam.</p>
  </form>
</div></section>"""


def email_offer():
    return f"""<section class="band paper" id="offer10"><div class="wrap e10">
  <div><span class="eyebrow">Members of our list save</span>
    <h2>10% off your first detail</h2>
    <p class="lede">Get your code by email right away. No spam.</p></div>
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


def review_cards(n=3, offset=1):
    cards = "".join(f"""<figure class="rcard"><div class="rstars" aria-label="5 out of 5 stars">{STAR*5}</div>
      <blockquote>“{e(q)}”</blockquote><figcaption><b>{e(nm)}</b> · Google review</figcaption></figure>""" for nm, q in [REVIEWS[(offset + k) % len(REVIEWS)] for k in range(n)])
    return f"""<section class="band paper" id="reviews"><div class="wrap">
  <div class="head split"><div style="display:grid;gap:12px"><span class="eyebrow">Reviews</span><h2>Rated 5.0 from 700+ Google reviews</h2></div>
    <a class="tall" href="{GOOGLE_REVIEWS_URL}" target="_blank" rel="noopener">Read more reviews &#8599;</a></div>
  <div class="rcards">{cards}</div>
</div></section>"""


def showcase():
    return f"""<section class="band" id="results"><div class="wrap">
  <div class="head"><span class="eyebrow">Real results</span><h2>Before and after</h2><p class="lede">Drag the slider. Real cars, no filters.</p></div>
  <div class="bas three">{''.join(ba_fig(st, cp) for st, cp in HERO_BA)}</div>
</div></section>"""


def steps():
    return """<section class="band" id="how"><div class="wrap">
  <div class="head"><span class="eyebrow">How to book</span><h2>Three steps to a clean car</h2></div>
  <div class="steps">
    <div class="step"><span class="n">1</span><h3>Book online</h3><p>Pick a package and a time.</p></div>
    <div class="step"><span class="n">2</span><h3>We come to you</h3><p>No hose or outlet needed.</p></div>
    <div class="step"><span class="n">3</span><h3>Pay when it's done</h3><p>After you see the result.</p></div>
  </div>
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
    hood_chips = "".join(f'<a href="/{h["slug"]}/"{" class=\"here\" aria-current=\"page\"" if h["slug"] == here else ""}>{e(h.get("title", h["name"]))}</a>' for h in HOODS)
    chips = "".join(f'<a href="/{c["slug"]}/"{" class=\"here\" aria-current=\"page\"" if c["slug"] == here else ""}>{e(c["name"])}</a>' for c in CITIES)
    return f"""<section class="band dark" id="area"><div class="wrap area">
  <div><span class="eyebrow">Service area</span>
    <h2 style="margin-top:14px">We come to you across greater Houston</h2>
    <p class="lede" style="margin-top:16px">Not on the list? Ask us.</p>
    <div class="cities">{chips}</div>
    <p class="hoods">Neighborhoods:</p>
    <div class="cities hoodl">{hood_chips}</div>
    <p class="feenote">{e(FEE_NOTE)}</p></div>
  {area_map(here)}
</div></section>"""


def faq(items):
    qs = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items)
    return f"""<section class="band paper" id="faq"><div class="wrap">
  <div class="head"><span class="eyebrow">FAQ</span><h2>Questions</h2></div>
  <div class="faq">{qs}</div>
</div></section>"""


def book(line="Book online in about a minute. We come to you."):
    return f"""<section class="band" id="book"><div class="wrap book">
  <h2>Ready for a clean car?</h2>
  <p class="lede">{e(line)}</p>
  <div class="ctas" style="justify-content:center"><a class="btn pri book-link" href="#book" style="min-width:240px">Book online now</a></div>
</div></section>"""


def hero(kicker, h1, sub, place="Houston", crumbs=None, go=("See my price", "#packages")):
    cr = f'<div class="crumbs">{crumbs}</div>' if crumbs else ""
    return f"""<header class="shero" id="top"><div class="wrap">
  <div class="sh-l">{cr}
    <h1><span class="h1k">{e(kicker)}</span>{e(h1)}</h1>
    <p class="sh-sub">{e(sub)}</p>
    {finder(place, go)}
  </div>
  <div class="sh-r"><picture><source media="(max-width:800px)" srcset="/img/work/hero-amg-800.webp"><img src="/img/work/hero-amg-1290.webp" alt="A gray Mercedes-AMG sedan and SUV with a fresh, glossy finish after a Glossline detail" width="1290" height="806" fetchpriority="high"></picture></div>
</div></header>
"""


def homepage():
    out = head("Mobile Car Detailing Houston, TX | We Come to You | Glossline",
               f"Mobile car detailing at your home or office in Houston, Spring, Cypress, Tomball and Katy. We bring water and power. Packages from ${LOW_PRICE}. 700+ five-star reviews.",
               "/", [faq_ld(FAQS)])
    out += hero("Mobile car detailing in Houston, TX", "We come to you.",
                "Showroom-level detailing at your home or office. We bring water and power.")
    out += coat_banner() + why() + review_cards() + showcase() + recent_work() + packages() + membership() + steps() + quote() + area() + faq(FAQS) + email_offer() + book() + foot()
    return out


def price_fill(t):
    """Fill {ww} style price tags with the current small-car price."""
    pk = {p["name"]: p["prices"][0] for p in PACKAGES}
    for k, n in dict(ww="Wash & Wax", int="Interior Only", ess="Essential Detail", dlx="Deluxe Detail", sup="Supreme Detail").items():
        t = t.replace("{" + k + "}", pk[n])
    return t


def local_faq_html(items):
    qs = "".join(f"<details><summary>{e(q)}</summary><p>{a}</p></details>" for q, a in items)
    return f"""<section class="band paper" id="faq"><div class="wrap">
  <div class="head"><span class="eyebrow">FAQ</span><h2>Local questions</h2><p class="lede">Prices, payment and everything else: <a href="/#faq">see the full FAQ</a>.</p></div>
  <div class="faq">{qs}</div>
</div></section>"""


def strip_tags(t):
    return re.sub(r"<[^>]+>", "", t)


def local_section(slug, name, photo):
    """The part of a city page that is unique to that place. Text lives in tools/local_content.py."""
    L = LOCAL[slug]
    cards = "".join(f'<div class="why-c"><h3>{t}</h3><p>{price_fill(d)}</p></div>' for t, d in L["cards"])
    paras = "".join(f"<p>{price_fill(p)}</p>" for p in L["paras"])
    return f"""<section class="band"><div class="wrap twocol">
  <div class="prose">
    <span class="eyebrow">Serving {e(name)}</span>
    <h2>{L["h2"]}</h2>
    {paras}
    <div class="lpick"><h3>{L["pick"][0]}</h3><p>{price_fill(L["pick"][1])}</p></div>
  </div>
  <img src="/img/work/{photo}.webp" alt="{e(dict(WORK).get(photo, "A vehicle freshly detailed by Glossline"))}" loading="lazy" width="900" height="675">
</div></section>
<section class="band" id="local"><div class="wrap">
  <div class="head"><h2>What cars in {e(name)} deal with</h2></div>
  <div class="why">{cards}</div>
</div></section>
"""


def city_page(c):
    """City pages. Also used for the Heights (place=...), which has its own location."""
    n = c["name"]; t = c.get("title", n); L = LOCAL[c["slug"]]
    hood = c.get("city")  # set for neighborhoods
    where = f"{t}, Houston" if hood else f"{n}, TX"
    path = f"/{c['slug']}/"
    trail = [("Home", "/")] + ([("Houston", "/houston/")] if hood else []) + [(f"Mobile detailing in {n}", path)]
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": a, "item": SITE + u} for i, (a, u) in enumerate(trail)]}
    svc_ld = {"@context": "https://schema.org", "@type": "Service", "serviceType": "Mobile car detailing",
              "name": f"Mobile car detailing in {where}", "provider": {"@id": SITE + "/#business"},
              "areaServed": {"@type": "Place" if hood else "City", "name": f"{where}, TX" if hood else where},
              "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": min(float(p["prices"][0]) for p in PACKAGES),
                         "highPrice": max(float(p["prices"][-1]) for p in PACKAGES), "offerCount": len(PACKAGES)}}
    lfaq = [(q, price_fill(a)) for q, a in L["faq"]]
    fee = "$50 travel fee, waived for 2+ vehicles." if c.get("fee") else "No travel fee."
    out = head(f"Mobile Car Detailing in {where} | Glossline",
               f"Mobile car detailing in {where} at your home or office. Packages from ${LOW_PRICE}. {fee} 700+ five-star reviews. Book online.",
               path, [crumbs, svc_ld, faq_ld([(q, strip_tags(a)) for q, a in lfaq])])
    out += hero(f"Mobile car detailing in {where}", "We come to you.", c["intro"], n,
                " / ".join([f'<a href="{u}">{e(a)}</a>' for a, u in trail[:-1]] + [e(t)]))
    out += coat_banner(t) + local_section(c["slug"], n, c["photo"])
    out += packages(f"Detailing prices in {n}")
    if hood:
        out += membership(f"Membership plans in {n}", "Every 2 weeks comes with a free 5-year ceramic coating on a 12-month plan.")
    order = [x["slug"] for x in CITIES]
    out += review_cards(2, offset=order.index(c["slug"]) if c["slug"] in order else 3) + local_faq_html(lfaq) + area(c["slug"])
    out += book(f"Book a mobile detail in {n} in about a minute.")
    if not hood:  # these sections live on the home page, so point the links there
        out = out.replace('href="#membership"', 'href="/#membership"')
    return out + foot()


HOOD_EXTRA = {'falls-at-champion-forest': ('Can you get through the gate at Falls at Champion Forest?', "Yes. Add your gate code or gate instructions when you book, and we'll come straight to your driveway.", ['gleannloch-farms', 'louetta', 'cypresswood']), 'spring-creek-estates': ('Can you detail several cars at one house?', "Yes. Add each vehicle when you book and we'll detail them all in the same visit.", ['willowcreek-ranch', 'timberlake-village', 'treeline']), 'treeline': ('Do you come to Treeline North too?', 'Yes. We detail in Treeline and Treeline North. Add any gate instructions when you book.', ['wildwood-at-northpointe', 'lakes-at-northpointe', 'spring-creek-estates']), 'benders-landing': ("Is there a travel fee for Bender's Landing?", "No. There's no travel fee for Bender's Landing.", ['gleannloch-farms', 'northgate-forest', 'willowcreek-ranch']), 'willowcreek-ranch': ('Can you detail cars on an acreage property?', 'Yes. We bring our own water and power, so we can work anywhere on the property we can safely reach the car. Add gate instructions when you book.', ['timberlake-village', 'gleannloch-farms', 'wildwood-at-northpointe']), 'gleannloch-farms': ('Can you detail a daily driver and a weekend car in the same visit?', 'Yes. Add each vehicle when you book. Each one can also have its own membership plan.', ['northgate-forest', 'wildwood-at-northpointe', 'louetta']), 'northgate-forest': ('Can you get into the gated part of Northgate Forest?', "Yes. Add your gate code or let the gate know when you book, and we'll come right to your driveway.", ['gleannloch-farms', 'willowbrook', 'louetta']), 'timberlake-village': ('Do you detail work trucks?', 'Yes. Pick 3rd-row SUV / truck when you book. Wheels, wheel wells and door jambs are all part of the Deluxe Detail.', ['willowcreek-ranch', 'wildwood-at-northpointe', 'lakewood-forest']), 'wildwood-at-northpointe': ('Is there a travel fee for Wildwood at Northpointe?', "No. Wildwood at Northpointe is in our main Tomball area, so there's no travel fee.", ['lakes-at-northpointe', 'lakewood-grove', 'willowcreek-ranch']), 'coles-crossing': ("Can you detail my car on a weekday while I'm at work?", "Yes. Pick any open weekday time when you book online. You don't need to be home.", ['towne-lake', 'cypress-creek-estates', 'timberlake-estates']), 'river-oaks': ('Can you detail luxury and exotic cars?', 'Yes. Every car gets the same careful hand detail, and the ceramic coating is a great way to protect expensive paint.', ['memorial', 'the-heights', 'city-centre']), 'memorial': ('Can you detail the family SUV and the minivan?', 'Yes. Minivan and 3rd-row SUV prices are listed up front, and kid messes and pet hair are exactly what the Deluxe Detail is for.', ['city-centre', 'river-oaks', 'the-heights']), 'the-heights': ('I only have street parking. Can you still detail my car?', 'Yes, as long as the car is legally parked and we can safely reach every side of it.', ['river-oaks', 'memorial', 'city-centre']), 'city-centre': ('Can you detail my car in my office or apartment garage?', 'Usually, yes. We bring our own water and power. Check that your garage allows it, and tell us your spot when you book.', ['memorial', 'river-oaks', 'the-heights']), 'willowbrook': ("Can you detail my car while I'm at work?", "Yes. Book with your work address and tell us where the car is parked. You don't need to be there.", ['louetta', 'cypresswood', 'mill-ridge-north']), 'cypresswood': ('Do you remove pet hair?', 'Yes. Add light or heavy pet hair removal when you book, depending on how much fur there is.', ['louetta', 'willowbrook', 'heatherwood-village']), 'louetta': ('Can you get kid spills out of the seats?', 'Yes. Add seat shampoo when you book, or pick the Deluxe Detail for the whole interior.', ['cypresswood', 'heatherwood-village', 'lakewood-forest']), 'lakes-at-northpointe': ('Can you get into the gated part of Lakes at Northpointe?', "Yes. Add your gate code or gate instructions when you book, and we'll come right to your driveway.", ['lakewood-grove', 'heatherwood-village', 'lakewood-forest']), 'lakewood-grove': ('My car is parked under trees all day. Will a ceramic coating help?', 'Yes. It makes sap, pollen and bird droppings easier to wash off and less likely to stain the paint.', ['lakes-at-northpointe', 'lakewood-forest', 'heatherwood-village']), 'lakewood-glen': ('Can you detail more than one car at my house?', "Yes. Add each vehicle when you book and we'll do them in the same visit.", ['heatherwood-village', 'mill-ridge-north', 'lakewood-forest']), 'heatherwood-village': ('Do you need my driveway, or can you work on the street?', 'Either works, as long as we can safely reach every side of the car. A driveway is easiest.', ['lakewood-glen', 'lakewood-forest', 'lakes-at-northpointe']), 'lakewood-forest': ('How soon can I get a spot?', 'Check open times when you book online. Same-day detailing is a $30 add-on when a spot is open.', ['heatherwood-village', 'lakewood-grove', 'louetta']), 'mill-ridge-north': ('Will you use my water or electricity?', 'No. Our van brings its own water and power, so all we need is the car.', ['lakewood-glen', 'cypress-creek-estates', 'willowbrook']), 'cypress-creek-estates': ('Do you detail trucks and big SUVs?', 'Yes. Pick 3rd-row SUV / truck when you book. Prices are listed up front.', ['timberlake-estates', 'mill-ridge-north', 'lakewood-glen']), 'timberlake-estates': ('My driveway is long. Where should the car be parked?', 'Anywhere on the driveway with room to walk all the way around it.', ['cypress-creek-estates', 'lakewood-glen', 'mill-ridge-north']), 'towne-lake': ('Can you help with water spots after a day on the lake?', 'Yes. We clean the paint and glass, and a ceramic coating helps water bead off so spots are less likely to form.', ['bridgeland', 'timberlake-estates', 'cypress-creek-estates']), 'bridgeland': ('Should I ceramic coat a brand-new car?', "Yes. New paint is the best time to coat it, before swirls and stains set in. It's free with the every-2-weeks membership.", ['towne-lake', 'timberlake-estates', 'cypress-creek-estates']), 'tomball-apartments': ('Do I need to be home while you detail my car?', "No. Tell us your building and parking spot when you book, and we'll text you when it's done.", ['lakewood-forest', 'lakes-at-northpointe', 'heatherwood-village'])}


def hood_page(h):
    n = h["name"]; t = h.get("title", n); path = f"/{h['slug']}/"
    hidx = {x["slug"]: x for x in HOODS}
    city_slug = h["city"].lower().replace(" ", "-")
    near_links = [f'<a href="/{x}/">{e(hidx[x].get("title", hidx[x]["name"]))}</a>' for x in HOOD_EXTRA[h["slug"]][2] if x in hidx]
    near_links.append(f'<a href="/{city_slug}/">the rest of {e(h["city"])}</a>')
    near_html = '<p class="nearby"><b>Also nearby:</b> ' + ", ".join(near_links) + "</p>"
    apts_html = (f'<p><b>We come to communities like</b> {e(", ".join(h["apts"][:-1]))} and {e(h["apts"][-1])}. Check your community\'s rules on car care in the lot.</p>') if h.get("apts") else ""
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": f"Mobile detailing in {t}", "item": SITE + path}]}
    lo_w = min(w for _, w, _ in PLANS)
    hfaq = [(("Do you detail cars at Tomball apartments?", "Yes. We detail in apartment parking lots and garages all over Tomball, with our own water and power. No travel fee.")
             if h.get("apts") else (f"Do you come to {t}?", f"Yes. We detail cars all over {n}, including {h['near']}." + ("" if h.get("fee_note") else " No travel fee."))),
            (f"How does the free ceramic coating work?",
             "Join the every-2-weeks membership with a 12-month commitment, billed monthly, and we ceramic coat your vehicle for free (a $999 to $1,500 value). No sign-up fee. Cancel before 12 months and you pay the unused part of the coating value, prorated by month. One vehicle per plan."),
            ] + [HOOD_EXTRA[h["slug"]][:2]] + [f for f in FAQS if f[0] in ("How does the membership work?", "What is the final price of my detail?", "Do I need to be home during the detail?", "Do I pay before or after?")]
    svc = {"@context": "https://schema.org", "@type": "Service", "serviceType": "Mobile car detailing",
           "name": f"Mobile car detailing and maintenance membership in {t}, {h['city']}, TX", "provider": {"@id": SITE + "/#business"},
           "areaServed": {"@type": "Place", "name": f"{t}, {h['city']}, TX"}}
    out = head(f"Mobile Detailing in {t}, {h['city']} | Glossline",
               f"Mobile car detailing in {t}, {h['city']}, TX. Join the every-2-weeks membership and get a free 5-year ceramic coating. Plans from ${lo_w} a month. 5.0 stars, 700+ reviews.",
               path, [crumbs, faq_ld(hfaq), svc])
    out += hero(f"Mobile detailing in {t}", h.get("h1", f"Free ceramic coating for {t} members."),
                f"Join the every-2-weeks membership and we coat your car for free. From ${lo_w} a month for 2 visits.", n,
                f'<a href="/">Home</a> / <a href="/{h["city"].lower()}/">{e(h["city"])}</a> / {e(t)}', ("See membership plans", "#membership"))
    out += coat_banner(t)
    out += f"""<section class="band"><div class="wrap twocol">
  <div class="prose">
    <span class="eyebrow">Serving {e(t)}</span>
    <h2>Why {e(t)} drivers go member</h2>
    <p>{e(h['intro'])}</p>
    <p>{e(h['why'])}</p>
    {apts_html}
    {near_html}
    <ul class="mlist"><li><b>Free 5-year ceramic coating</b> on the every-2-weeks plan</li><li><b>From ${lo_w}/month</b> for 2 visits a month</li><li><b>15% off add-ons</b> and first pick of times</li>{"" if h.get("fee_note") else f"<li><b>No travel fee</b> in {e(t)}</li>"}</ul>
    <div class="ctas"><a class="btn pri" href="#membership">Pick my plan</a><a class="btn line book-link" href="#book">Book a one-time detail</a></div>
  </div>
  <img src="/img/work/{h['photo']}.webp" alt="A vehicle freshly detailed by Glossline" loading="lazy" width="900" height="675">
</div></section>
"""
    out += membership(f"Membership plans in {t}", "Every 2 weeks comes with a free 5-year ceramic coating.")
    out += review_cards(offset=[x["slug"] for x in HOODS].index(h["slug"])) + why() + packages(f"One-time detail prices in {t}") + steps() + quote() + area(h["slug"]) + faq(hfaq) + email_offer()
    out += book(f"Book in {t} in about a minute. We come to you.") + foot()
    return out

SERVICES = [
    dict(slug="ceramic-coating", name="Ceramic coating", kicker="Mobile ceramic coating",
         title="Mobile Ceramic Coating in Houston | 5-Year Coating | Glossline",
         desc="5-year ceramic coating applied at your home in Houston, Tomball, Spring and Cypress. From $999, or free with the every-2-weeks membership. 700+ five-star reviews.",
         h1="5-year ceramic coating at your home.", sub="Long-lasting gloss and protection. From $999, or free with the every-2-weeks membership.",
         go=("See coating prices", "#svc"), photo="066", alt="Blue Corvette Stingray with a glossy ceramic-coated finish",
         lead="Ceramic coating bonds to your paint and protects it for years. Water beads off, dirt rinses away easier and the shine lasts. We do the full prep and coating in your driveway.",
         items=["Hand wash", "Iron and clay bar decontamination", "Single-stage paint correction", "Prep wipe", "Hand-applied 5-year ceramic coating", "Tire shine"],
         price="From $999", prices="$999 small car · $1,149 mid-size SUV · $1,299 truck · $1,349 minivan · $1,500 3rd-row SUV",
         extra="Free when you join the every-2-weeks membership for 12 months. No sign-up fee.",
         cta=("Book a coating", "#book"),
         faq=[("How long does the ceramic coating last?", "Our coating is rated for 5 years with regular washes. It's the only coating we offer."),
              ("How much does ceramic coating cost?", "$999 for a small car, $1,149 for a mid-size SUV, $1,299 for a truck, $1,349 for a minivan and $1,500 for a 3rd-row SUV."),
              ("Can I get the ceramic coating for free?", "Yes. Join the every-2-weeks membership on a 12-month commitment, billed monthly, and the coating is free. No sign-up fee."),
              ("Do you correct the paint first?", "Yes. Every coating includes decontamination and a single-stage paint correction before the coating goes on."),
              ("Can you coat my car at home?", "Yes. We bring water and power and do the whole job in your driveway or garage.")]),
    dict(slug="interior-detailing", name="Interior detailing", kicker="Mobile interior detailing",
         title="Mobile Interior Car Detailing in Houston | Glossline",
         desc="Mobile interior car detailing at your home or office: seat shampoo, full vacuum, dash and console, leather, mats and windows. Interior Only from $315. 700+ five-star reviews.",
         h1="Interior detailing that feels new again.", sub="Every surface inside, deep cleaned at your home or office. From $315.",
         go=("See interior prices", "#svc"), photo="lambo-interior", alt="Glossline technician detailing a car interior",
         lead="Crumbs, dust, stains and smells, gone. We clean every surface inside your car without you leaving home.",
         items=["Panels, dash and console dusted", "Compressed-air blowout of cupholders and crevices", "Full interior vacuum", "Seat shampoo (hot water extraction)", "Leather seats exfoliated", "Floor mats cleaned", "Interior windows"],
         price="From $315", prices="$315 small car · $325 mid-size SUV · $350 truck · $355 3rd-row SUV · $400 minivan",
         extra="Seat shampoo is included. Add pet hair removal (from $35) if you need it. Want the outside too? The Supreme Detail does both, shampoo included.",
         cta=("Book interior detailing", "#book"), ba=[("seat-tan", "Cloth seat, stain removal"), ("console-glossy", "Console and cupholders"), ("rear-bench", "Back seat shampoo")],
         faq=[("How much is an interior detail?", "Interior Only, our deep clean with seat shampoo included, is $315 for a small car, $325 for a mid-size SUV, $350 for a truck, $355 for a 3rd-row SUV and $400 for a minivan."),
              ("Can you get stains out of my seats?", "Yes. Interior Only and the Supreme Detail include seat shampoo, a deep hot water extraction of cloth seats. For heavily stained seats, add the $100 heavy stain add-on and text us photos. Most stains and odors lift out."),
              ("Do you clean leather?", "Yes. Leather seats are exfoliated in every interior detail. Add leather conditioner ($50) to keep them soft."),
              ("How long does an interior detail take?", "Most take 2 to 3 hours, depending on size and condition."),
              ("Do I need to be home?", "No. Leave the car unlocked or leave the keys where we agree, and we'll text you when it's done.")]),
    dict(slug="pet-hair-removal", name="Pet hair removal", kicker="Pet hair removal",
         title="Car Pet Hair Removal in Houston | Mobile | Glossline",
         desc="Dog and cat hair removed from your car's seats and carpet at your home. Light pet hair $35, heavy $75. Add to any interior detail. 700+ five-star reviews.",
         h1="Dog hair out. For good.", sub="Fur pulled out of seats and carpet at your home. From $35.",
         go=("See pet hair prices", "#svc"), photo="003", alt="Clean SUV after a full Glossline detail",
         lead="Dog and cat hair weaves into carpet and cloth seats, so a vacuum alone won't get it. We use rubber tools, brushes and a lot of patience to pull it out.",
         items=["Seats and carpets", "Cargo area and trunk", "Floor mats", "Seat seams and crevices"],
         price="From $35", prices="Light pet hair $35 · Heavy, woven-in fur $75",
         extra="Pet hair removal is an add-on to Interior Only and every inside-and-out detail.",
         cta=("Book pet hair removal", "#book"), ba=[("pet-hair", "Pet hair removal"), ("stained-bench", "Rear bench shampoo"), ("cloth-seat", "Water stains lifted")],
         faq=[("How much does pet hair removal cost?", "Light pet hair is $35. Heavy fur that's woven deep into carpet and seats is $75. It's added to an interior package."),
              ("Which package should I pair it with?", "Interior Only if the outside is fine, or the Deluxe Detail for inside and out."),
              ("Can you remove all the hair?", "We get out nearly all of it. Very old, deeply woven fur can take extra time, which is what the heavy option covers."),
              ("Do you also remove pet smells?", "Interior Only and the Supreme Detail include seat shampoo, which lifts odors from cloth seats along with the hair.")]),
    dict(slug="fleet-detailing", name="Fleet detailing", kicker="Fleet and multi-car detailing",
         title="Mobile Fleet Detailing in Houston | Glossline",
         desc="Mobile fleet detailing for company cars, trucks and vans in Houston, Tomball, Spring and Cypress. We detail on site with our own water and power. Get a custom quote.",
         h1="Fleet detailing on your lot.", sub="Company cars, work trucks and vans, cleaned on site. Custom quotes, usually same day.",
         go=("Get a fleet quote", "#quote"), photo="fleet-trucks", alt="A group of white company pickup trucks detailed by Glossline",
         gallery=[("fleet-f150s", "A row of white company Ford F-150s after an on-site fleet wash"), ("fleet-wrapped-truck", "A company-wrapped Chevy work truck after a detail"), ("fleet-service-van", "A white utility service van cleaned on site"), ("fleet-ram", "A white Ram work truck detailed at the yard"), ("fleet-flatbed", "A flatbed work truck with a headache rack after a wash"), ("rv-tech-ladder", "Glossline technician washing a large trailer from a ladder")],
         lead="Clean vehicles make your company look good. We come to your office, yard or lot with our own water and power, so your vehicles never leave.",
         items=["Company cars, work trucks and vans", "Exterior washes and full details", "Weekly, every-2-weeks or monthly schedules", "One invoice for the whole fleet"],
         price="Custom quote", prices="Pricing depends on the number of vehicles, their size and how often we come.",
         extra="Tell us how many vehicles you have and how often you want them done, and we'll send a quote.",
         cta=("Get a fleet quote", "#quote"),
         faq=[("Do you detail company vehicles on site?", "Yes. We bring our own water and power and work at your office, yard or lot."),
              ("How much does fleet detailing cost?", "It depends on the number of vehicles, their size and how often we come. Send a quote request and we'll reply, usually the same day."),
              ("Can you set up a regular schedule?", "Yes. Weekly, every 2 weeks or monthly, whatever keeps your fleet clean."),
              ("Do you detail dealer and rental lots?", "Yes. Send us the number of vehicles and what they need.")]),
    dict(slug="commercial-vehicle-detailing", name="Commercial van, truck & car detailing", kicker="Commercial vehicle detailing",
         title="Commercial Van & Truck Detailing in Houston | Glossline",
         desc="Mobile detailing for work vans, trucks, shuttles and wrapped vehicles at your shop or yard. Wrap-safe washing. Book one or get a fleet quote.",
         h1="Your work vehicle is your billboard.", sub="Work vans, trucks, shuttles and company cars detailed at your shop or yard. Wrap-safe, with our own water and power.",
         go=("Get a commercial quote", "#quote"), photo="com-wrapped-shuttle", alt="A company-wrapped shuttle bus after a Glossline commercial detail",
         gallery=[("com-sprinters", "Two Mercedes Sprinter vans detailed on site"), ("com-shuttle-fleet", "A row of company shuttles washed at the lot"), ("com-wrapped-carts", "Company-wrapped electric shuttles after a wash"), ("com-wrapped-transit", "A wrapped Ford Transit work van after a detail"), ("com-wrapped-van-kia", "A wrapped company van and car detailed together"), ("com-black-sprinter", "A black Sprinter passenger van after an interior and exterior detail"), ("com-transit-highroof", "A white high-roof Ford Transit after a wash"), ("com-utility-van", "A white utility body service truck after a detail"), ("fleet-wrapped-truck", "A company-wrapped Chevy work truck after a detail")],
         lead="Customers see your vehicle before they meet your crew. We wash wraps and logos safely by hand, clean out cabs and cargo areas, and keep work vans, trucks and company cars looking sharp without pulling them off the road for long.",
         items=["Work vans: cargo, high-roof Transits, Sprinters and ProMasters", "Utility body, box and service trucks", "Shuttles and passenger vans", "Company cars and pickups", "Wrap-safe hand wash: no harsh brushes, no high pressure on edges", "Cabs vacuumed and wiped down, cargo areas swept and rinsed", "One vehicle or the whole fleet, on a schedule or one time"],
         price="Book or quote", prices="Single vehicles book online by size. Wrapped vans, shuttles and multiple vehicles get a custom quote, usually the same day.",
         extra="We work at your shop, yard or job site with our own water and power, early mornings included, so vehicles are ready when your crew rolls out.",
         cta=("Get a commercial quote", "#quote"),
         faq=[("Do you wash wrapped vehicles?", "Yes. We hand wash wraps with pH-neutral soap and keep high pressure away from the edges so they don't lift."),
              ("Can you come before my crew leaves?", "Yes. We can start early at your shop or yard so vehicles are clean before the workday."),
              ("Do you clean out cargo areas?", "Yes. We sweep, wipe and rinse cargo areas and clean the cab inside."),
              ("How much does it cost?", "Single vehicles can be booked online by size. Wrapped vans, shuttles and multiple vehicles get a custom quote, usually the same day."),
              ("Do you do recurring service?", "Yes. Weekly, every 2 weeks or monthly, with one invoice for all your vehicles.")]),
    dict(slug="paint-correction", name="Paint correction", kicker="Paint correction",
         title="Paint Correction in Houston | Swirl Removal | Glossline",
         desc="2-step machine paint correction that removes swirls, water spots and light scratches. Small cars from $750, mid-size from $1,200, large SUVs from $1,500.",
         h1="Swirls out. Gloss back.", sub="Machine polishing that removes swirls, water spots and light scratches. Full 2-step correction from $750.",
         go=("See paint correction prices", "#svc"), photo="", alt="",
         lead="Automatic car washes and dirty towels leave fine scratches that make paint look dull and hazy in the sun. We measure the paint, then machine-polish the damage out panel by panel so the finish looks deep and glossy again.",
         items=["Hand wash, iron and clay bar decontamination", "Paint thickness checked before we polish", "Trim and rubber taped off", "Step 1: machine compound to cut out swirls and scratches", "Step 2: finishing polish for full clarity and gloss", "Inspected panel by panel under swirl-finder lights", "Finished with a paint sealant (or upgrade to ceramic coating)"],
         price="From $750", prices="Small (Mustang, Camry, sedans) from $750 · Medium (F-150, Range Rover, mid-size SUVs) from $1,200 · Large (full-size trucks and SUVs) from $1,500 · Add a 5-year ceramic coating for $700",
         extra="Deep scratches you can catch with a fingernail can be improved but not always removed. Most cars take 1 to 2 days. Text us photos for an exact price.",
         cta=("Book paint correction", "#book"),
         faq=[("How much does paint correction cost?", "Every job is a full 2-step correction. Small cars start at $750, mid-size vehicles at $1,200 and full-size trucks and SUVs at $1,500. Paint condition and clear coat hardness can raise the price."),
              ("What is a 2-step correction?", "First we machine-compound the paint to cut out swirls and scratches. Then we polish it to bring back full clarity and gloss."),
              ("Will it remove all scratches?", "It removes swirls, water spots and light scratches. Scratches deep enough to catch a fingernail can be improved but not always fully removed."),
              ("Should I get a ceramic coating after?", "It's the best way to protect the corrected paint. Add a 5-year ceramic coating for $700."),
              ("Do you do it at my home?", "Yes, in a garage or shaded driveway. We bring our own power and lights.")]),
    dict(slug="engine-bay-cleaning", name="Engine bay cleaning", kicker="Engine bay detailing",
         title="Engine Bay Cleaning in Houston | From $100 | Glossline",
         desc="Mobile engine bay cleaning and detailing at your home: degrease, safe rinse, dress plastics and hoses. From $100, or add it to any detail. 700+ five-star reviews.",
         h1="A clean engine bay, done safely.", sub="Degreased, rinsed and dressed at your home or office. From $100, or add it to any detail.",
         go=("See engine bay prices", "#svc"), photo="engine-bay", alt="A Nissan V6 engine bay after a Glossline engine detail",
         lead="Dust, leaves and grease build up under the hood. We cover sensitive parts, degrease, rinse with low pressure and dress the plastics and hoses so it looks close to new.",
         items=["Sensitive electronics covered first", "Degreaser on the engine, hoses and fender wells", "Brush agitation in the tight spots", "Low-pressure rinse", "Blow-dry with compressed air", "Plastics and hoses dressed with a no-shine protectant"],
         price="From $100", prices="Engine bay cleaning from $100 · Very greasy or neglected engines may cost more. Text us a photo for an exact price.",
         extra="Book it on its own or add it to any package as an add-on when you book.",
         cta=("Book engine bay cleaning", "#book"), ba=[("engine-nissan", "Nissan Maxima engine bay"), ("engine-toyota", "Toyota engine bay"), ("engine-corolla", "Corolla engine bay")],
         faq=[("How much is an engine bay cleaning?", "It starts at $100. Very greasy or neglected engines can cost more. Text us a photo and we'll confirm the price."),
              ("Is it safe to wash my engine?", "Yes, when it's done right. We cover the alternator, fuse box and air intake, use low pressure and dry everything with compressed air."),
              ("Can I add it to a detail?", "Yes. It's available as an add-on with any package when you book online."),
              ("Do you do it at my home?", "Yes. We bring our own water and power.")]),
    dict(slug="golf-cart-atv-detailing", name="Golf cart, ATV & side-by-side", kicker="Powersports detailing",
         title="Golf Cart, ATV & UTV Detailing in Houston | Glossline",
         desc="Mobile golf cart, 4-wheeler and side-by-side (UTV) detailing at your home: mud removed, seats and dash cleaned, plastics dressed. Golf cart $99, ATV $125, side-by-side $175.",
         h1="Mud off. Shine back.", sub="Golf carts, 4-wheelers and side-by-sides detailed at your home. Golf cart $99, ATV $125, side-by-side $175.",
         go=("See powersports prices", "#svc"), photo="utv-canam", alt="A muddy Can-Am side-by-side before a Glossline powersports detail",
         lead="Mud, clay and dust get packed into every corner of a cart or UTV. We foam and rinse the body, frame and wheels, clean the seats and dash, and dress the plastics so it looks right again.",
         items=["Foam wash of the body, frame and wheel wells", "Caked mud and clay removed from the undercarriage", "Wheels and tires cleaned and dressed", "Seats, floor and dash wiped down and cleaned", "Plastics and trim dressed with UV protectant", "Windshield and roof cleaned"],
         price="From $99", prices="Golf cart $99 · 4-wheeler / ATV $125 · Side-by-side / UTV $175 · Heavy mud +$50 · Add a vehicle detail the same visit and save $20",
         extra="Bring it out to the driveway and we bring our own water and power. Lifted or 4-seat side-by-sides with heavy clay may cost more; text us a photo.",
         cta=("Book a powersports detail", "#book"),
         faq=[("How much is a golf cart detail?", "A golf cart detail is $99. A 4-wheeler is $125 and a side-by-side is $175. Heavy mud adds $50."),
              ("Do you come to my home?", "Yes. We bring our own water and power, so we just need driveway space."),
              ("Can you clean my cart and my car on the same visit?", "Yes. Add a vehicle detail on the same visit and we take $20 off."),
              ("Do you clean very muddy side-by-sides?", "Yes. Heavy mud and clay adds $50. Text us a photo if it's extreme.")]),
    dict(slug="headlight-restoration", name="Headlight restoration", kicker="Headlight restoration",
         title="Headlight Restoration in Houston | $125 a Pair | Glossline",
         desc="Mobile headlight restoration at your home: yellow, foggy headlights wet-sanded, polished and UV sealed. $125 for the pair. 700+ five-star reviews.",
         h1="Clear headlights again.", sub="Yellow, foggy headlights sanded, polished and UV sealed at your home. $125 for the pair.",
         go=("See headlight pricing", "#svc"), photo="", alt="",
         lead="Sun turns headlight lenses yellow and cloudy, which cuts how far you can see at night. We remove the damaged layer, polish the lens clear and seal it so it stays that way.",
         items=["Paint and trim taped off", "Oxidized layer wet-sanded off", "Lens machine-polished clear", "UV-protective sealant applied", "Done at your home or office in about an hour"],
         price="$125 a pair", prices="Headlight restoration $125 for the pair · Add it to any detail when you book",
         extra="Restoration fixes outside haze and yellowing. Moisture or damage inside the lens can't be fixed by polishing.",
         cta=("Book headlight restoration", "#book"),
         faq=[("How much is headlight restoration?", "$125 for both headlights."),
              ("How long does it last?", "We finish with a UV sealant so the lenses stay clear much longer than a quick polish."),
              ("Can you fix fog inside the headlight?", "No. Restoration fixes the outside of the lens. Moisture inside means the seal has failed."),
              ("Can I add it to a detail?", "Yes. Add it to any package when you book.")]),
    dict(slug="upholstery-cleaning", name="Couch & upholstery cleaning", kicker="In-home upholstery cleaning",
         title="Couch & Upholstery Cleaning in Houston | Glossline",
         desc="Couch and upholstery cleaning at your home with hot water extraction. Sofa from $150, loveseat $110, sectional from $250. Stairs included.",
         h1="Couch cleaning at your home.", sub="Hot water extraction for sofas, sectionals, chairs and carpeted stairs. Sofa from $150.",
         go=("See upholstery prices", "#svc"), photo="couch-clean", alt="A cream fabric chaise lounge after a Glossline upholstery cleaning",
         lead="The same deep shampoo we use on car seats works on your furniture. We come to your home, pre-treat stains, scrub and extract the dirt out of the fabric, then leave it to dry.",
         items=["Stains pre-treated", "Fabric scrubbed with a soft brush", "Hot water extraction until the water runs clear", "Cushions done front and back", "Carpeted staircase cleaned (included with a sofa or sectional)", "Furniture left to air dry, usually 4 to 8 hours"],
         price="Sofa from $150", prices="Loveseat $110 · Sofa from $150 · Sectional from $250 · Chair or ottoman $50 · Carpeted staircase included with any sofa or sectional",
         extra="Heavy pet stains, urine or very large sectionals may cost more. Text us photos and we'll confirm your price before we come out.",
         cta=("Book couch cleaning", "#book"), ba=[("couch-chaise", "Fabric chaise lounge"), ("couch-cushion", "Couch cushion")],
         faq=[("How much does couch cleaning cost?", "A loveseat is $110, a sofa starts at $150, a sectional starts at $250 and a chair or ottoman is $50. Heavy pet stains or very large pieces may cost more."),
              ("Do you clean stairs?", "Yes. Carpeted stairs are included when you book a sofa or sectional cleaning."),
              ("Do you come to my home?", "Yes. We clean your furniture where it sits, in your home."),
              ("How long does it take to dry?", "Usually 4 to 8 hours. Fans and open windows help."),
              ("Can you get pet stains out?", "Most stains lift out with hot water extraction. Text us photos so we can tell you what to expect.")]),
    dict(slug="window-tinting", name="Window tinting", kicker="Window tinting",
         title="Window Tinting in Tomball | Carbon Tint | Glossline",
         desc="Professional window tint installed at our Tomball shop: color-stable carbon film that won't turn purple, cuts glare and blocks 99% of UV. Sedan $399, SUV or truck $449.",
         h1="Clean, legal window tint.", sub="Carbon film installed at our Tomball shop. Sedan $399, SUV or truck $449.",
         go=("See tint prices", "#svc"), photo="", alt="",
         lead="Tint keeps your car cooler, cuts glare and protects your interior from the sun. We use a carbon film that won't fade or turn purple, cut it to fit your car and install it in a clean shop.",
         items=["Color-stable carbon film that won't turn purple", "Blocks 99% of UV rays", "Cut to fit your exact windows", "Glass deep cleaned before install", "Installed at our shop: 11424 Spring Cypress Rd, Unit A3, Tomball", "Texas-legal shades explained before we start"],
         price="From $399", prices="Sedan or coupe, all sides and back $399 · SUV or truck, all sides and back $449 · Front 2 windows $179 · Windshield sun strip $69 · Old tint removal +$85 to $199",
         extra="Want the best heat rejection? See our ceramic tint. Install usually takes 2 to 3 hours. Don't roll the windows down for 3 to 5 days.",
         cta=("Book window tint", "#book"),
         faq=[("How much is window tint?", "$399 for a sedan or coupe and $449 for an SUV or truck, all side windows and the back glass. Front 2 windows only are $179."),
              ("What tint is legal in Texas?", "Front side windows must let in at least 25% of light. The windshield can have a strip above the AS-1 line or the top 5 inches. We'll go over your options before we install."),
              ("Do you tint at my home?", "No. Tint is installed at our shop in Tomball, where it's clean and dust-free."),
              ("Can you remove my old tint first?", "Yes. Old tint removal is added to the price. See our window tint removal page.")]),
    dict(slug="ceramic-tint", name="Ceramic window tint", kicker="Ceramic tint",
         title="Ceramic Window Tint in Tomball | Glossline",
         desc="Premium ceramic window tint installed at our Tomball shop: blocks heat and 99% of UV without dark film. Sedan $649, SUV or truck $749.",
         h1="Cooler car. Same clear view.", sub="Ceramic film that blocks heat, not your view. Sedan $649, SUV or truck $749.",
         go=("See ceramic tint prices", "#svc"), photo="", alt="",
         lead="Ceramic tint uses nano-ceramic particles to block infrared heat, so your car stays cooler in the Houston sun even with a lighter shade. It won't fade or turn purple and doesn't interfere with phone, GPS or radio signals.",
         items=["Nano-ceramic film with top heat rejection", "Blocks 99% of UV rays", "Stays cooler even in lighter, legal shades", "No signal interference with phone, GPS or radio", "Won't fade or turn purple", "Installed at our shop: 11424 Spring Cypress Rd, Unit A3, Tomball"],
         price="From $649", prices="Sedan or coupe, all sides and back $649 · SUV or truck, all sides and back $749 · Clear ceramic windshield $349 · Front 2 windows $279 · Sunroof $149 · Old tint removal +$85 to $199",
         extra="The clear ceramic windshield film blocks heat without darkening your view. Install usually takes 3 to 4 hours. Don't roll the windows down for 3 to 5 days.",
         cta=("Book ceramic tint", "#book"),
         faq=[("How much is ceramic tint?", "$649 for a sedan or coupe and $749 for an SUV or truck, all side windows and the back glass. A clear ceramic windshield is $349."),
              ("Is ceramic tint worth it?", "In Houston heat, yes. It blocks far more heat than regular tint, even in a lighter shade, so your car stays cooler and your A/C works less."),
              ("Can I tint my windshield in Texas?", "A clear ceramic film that keeps the windshield light is popular because it blocks heat without darkening your view. We'll go over Texas rules before we install."),
              ("Do you tint at my home?", "No. Tint is installed at our shop in Tomball, where it's clean and dust-free.")]),
    dict(slug="window-tint-removal", name="Window tint removal", kicker="Window tint removal",
         title="Window Tint Removal in Tomball | Glossline",
         desc="Old, bubbled or purple window tint removed at our Tomball shop: film and glue gone, glass cleaned, rear defroster lines protected. Sedan $150, SUV or truck $199.",
         h1="Bubbled tint, gone.", sub="Old film and glue removed at our shop on Spring Cypress Rd. Sedan $150, SUV or truck $199.",
         go=("See tint removal prices", "#svc"), photo="", alt="",
         lead="Old tint turns purple, bubbles and peels. We steam the film off, take off every bit of glue and clean the glass, taking care with the rear defroster lines.",
         items=["Film steamed and peeled off", "All adhesive removed", "Rear defroster lines protected", "Glass cleaned inside and out", "Done at our shop: 11424 Spring Cypress Rd, Unit A3, Tomball"],
         price="From $45", prices="Sedan or coupe, all windows $150 · SUV or truck, all windows $199 · Back windshield only $85 · Single side window $45",
         extra="Tint removal is done at our shop only, not at your home. Most cars take about 1.5 to 2 hours.",
         cta=("Book at our shop", "#book"),
         faq=[("How much is window tint removal?", "$150 for all windows on a sedan or coupe, $199 for an SUV or truck, $85 for the back windshield only and $45 for a single side window."),
              ("Do you do tint removal at my home?", "No. Tint removal is done at our shop at 11424 Spring Cypress Rd, Unit A3, Tomball, TX 77377."),
              ("Will it damage my rear defroster?", "We take care with the defroster lines and use steam, not razors, on the back glass."),
              ("How long does it take?", "About 1.5 hours for a sedan and about 2 hours for an SUV or truck.")]),
    dict(slug="rv-detailing", name="RV detailing", kicker="Mobile RV exterior detailing",
         title="Mobile RV Washing & Waxing in Houston | Glossline",
         desc="Mobile RV exterior wash from $12 per foot, or wash and hand wax for $25 per foot. Instant quote by length. We come to your home or storage lot. 700+ five-star reviews.",
         h1="RV washing and waxing, by the foot.", sub="Exterior only, at your home or storage lot. Wash $12/ft, wash and hand wax $25/ft.",
         go=("Get my RV price", "#calc"), photo="rv-class-a", alt="A Class A motorhome after a Glossline exterior wash and hand wax",
         gallery=[("rv-tech-ladder", "Glossline technician washing a fifth wheel from a ladder"), ("rv-fifth-wheel", "Fifth wheel RV after an exterior wash"), ("rv-motorhome", "Motorhome detailed on site"), ("rv-side", "Motorhome side panels with a fresh hand wax"), ("rv-awning", "Fifth wheel with the awning out after a wash"), ("rv-shade", "Toy hauler RV washed in a shaded driveway")],
         lead="Your RV takes a beating from sun, road film and black streaks. We wash it top to bottom by hand and, with the wax package, hand wax every painted and gelcoat panel.",
         items=["Roof rinse and black streak removal", "Hand wash, top to bottom", "Wheels, tires and tire shine", "Windows and mirrors", "Wash + Wax adds a hand-applied wax on all painted and gelcoat sides"],
         price="From $12 per foot", prices="RV Exterior Wash $12 per foot · RV Wash + Hand Wax $25 per foot · $250 minimum",
         extra="Measure from the front bumper to the back bumper. Exterior only, interiors not included.",
         cta=("Get my RV price", "#calc"),
         calc=dict(kind="rv", rates=[["RV Exterior Wash", 12], ["RV Wash + Hand Wax", 25]], minimum=250),
         faq=[("How much does it cost to wash an RV?", "The RV Exterior Wash is $12 per foot and the Wash + Hand Wax is $25 per foot, with a $250 minimum. A 30-foot RV is $360 to wash or $750 to wash and hand wax."),
              ("How do I measure my RV?", "Measure from the front bumper to the back bumper, or use the length on your registration or spec sheet."),
              ("Do you clean RV interiors?", "No, RV detailing is exterior only."),
              ("Where do you wash my RV?", "At your home or your storage lot, as long as we're allowed to wash there.")]),
    dict(slug="heavy-equipment-detailing", name="Heavy equipment detailing", kicker="Heavy equipment cleaning",
         title="Heavy Equipment Cleaning in Houston | Glossline",
         desc="Mobile heavy equipment cleaning on your jobsite or yard: excavators, loaders, dozers, skid steers, backhoes and forklifts. Degrease, wash and cab detail. Get an instant quote.",
         h1="Heavy equipment, cleaned on site.", sub="Excavators, loaders, dozers, skid steers and more, degreased and washed at your jobsite or yard.",
         go=("Get an instant quote", "#calc"), photo="", alt="",
         lead="Clean equipment lasts longer, is easier to inspect and holds its resale value. We degrease and wash it where it's parked, and detail the cab if you want.",
         items=["Mud and caked dirt removed", "Degreaser on the engine area, tracks and arms", "Hand and pressure wash", "Glass and mirrors cleaned", "Optional cab interior detail"],
         price="From $350 per machine", prices="Skid steer or forklift from $350 · Mini excavator or tractor from $450 · Backhoe from $650 · Wheel loader or dozer from $850 · Full-size excavator from $1,000",
         extra="Prices are per machine for a standard clean. Heavy mud or grease adds to the price. 3 or more machines in one visit get 10% off.",
         cta=("Get an instant quote", "#calc"),
         calc=dict(kind="equip", types=[["Skid steer", 350], ["Forklift", 350], ["Compact track loader", 400], ["Mini excavator", 450], ["Tractor", 450], ["Backhoe", 650], ["Wheel loader", 850], ["Dozer", 850], ["Full-size excavator", 1000]],
                   cond=[["Light dirt", 1], ["Moderate mud or grease", 1.25], ["Heavy, caked-on mud or grease", 1.5]], cab=175, bulk=0.1),
         faq=[("How much does heavy equipment cleaning cost?", "It starts at $350 for a skid steer or forklift and goes up to $1,000+ for a full-size excavator. Heavy mud or grease adds to the price. Use the instant quote for your machines."),
              ("Do you come to the jobsite?", "Yes. We clean your equipment where it's parked, at your jobsite or yard."),
              ("Do you clean the cab?", "Yes. Add a cab interior detail to any machine."),
              ("Do you offer discounts for fleets?", "Yes. 3 or more machines in one visit get 10% off, and we can set up a regular schedule.")]),
    dict(slug="pressure-washing", name="Driveway & sidewalk pressure washing", kicker="Driveway and sidewalk pressure washing",
         title="Driveway Pressure Washing in Tomball & Spring | Glossline",
         desc="Driveway, sidewalk and patio pressure washing in Tomball and Spring. Oil, mildew and dirt lifted. 2-car driveway $225, 3-car $299.",
         h1="Driveways that look brand new.", sub="Driveways, sidewalks and patios surface-cleaned and rinsed. 2-car driveway $225.",
         go=("Get my price", "#calc"), photo="", alt="",
         lead="Mildew, tire marks, oil spots and dirt make concrete look old. We pre-treat, clean with a rotary surface cleaner for an even, streak-free finish, then rinse the edges and joints.",
         items=["Oil and rust spots pre-treated", "Rotary surface cleaner for even, no-stripe results", "Edges, joints and curbs detailed", "Mildew and algae treated", "Full rinse and cleanup"],
         price="2-car driveway $225", prices="2-car driveway $225 · 3-car driveway $299 · Front sidewalk and walkway $99 · Patio or pool deck from $175 · Large or custom areas $0.40 per sq ft · $199 minimum",
         extra="Big jobs, commercial lots, heavy oil stains or house washing? Send us a custom quote request with photos.",
         cta=("Book pressure washing", "#book"),
         calc=dict(kind="pw", items=[["2-car driveway", 225], ["3-car driveway", 299], ["Front sidewalk and walkway", 99], ["Patio or pool deck", 175]], sqft=0.40, minimum=199),
         faq=[("How much does driveway pressure washing cost?", "A 2-car driveway is $225 and a 3-car driveway is $299. A front sidewalk and walkway is $99. Larger areas are $0.40 per square foot, with a $199 minimum."),
              ("Can you remove oil stains?", "We pre-treat oil and rust spots. Old, deep stains often fade a lot but may not come out completely. Send a photo and we'll tell you what to expect."),
              ("Do I need to be home?", "No. We need access to the area and an outside water spigot."),
              ("Do you do commercial pressure washing?", "Yes. Send a custom quote request with the size and photos.")]),
]


def calc_section(v):
    c = v["calc"]
    data = e(json.dumps(c, separators=(",", ":")))
    if c["kind"] == "rv":
        opts = "".join(f'<option value="{r}">{e(n)} (${r}/ft)</option>' for n, r in c["rates"])
        fields = f"""<div class="qrow"><label>RV length (feet)<input type="number" min="15" max="50" value="30" data-c="len"></label>
      <label>Package<select data-c="rate">{opts}</select></label></div>"""
        note = f"Price = length × rate per foot. ${c['minimum']} minimum."
    elif c["kind"] == "pw":
        chips = "".join(f'<label class="qchip"><input type="checkbox" data-pi="{p}"{" checked" if i == 0 else ""}><span>{e(n)} <i>${p}</i></span></label>' for i, (n, p) in enumerate(c["items"]))
        fields = f"""<fieldset class="qx"><legend>What needs cleaning?</legend><div class="qchips">{chips}</div></fieldset>
    <div class="qrow"><label>Extra area (sq ft, optional)<input type="number" min="0" step="50" value="0" data-c="sq"></label><label>&nbsp;<small class="qhint">Patios, side yards or larger areas at ${c['sqft']:.2f}/sq ft</small></label></div>"""
        note = f"Pick your areas. ${c['minimum']} minimum. We confirm the final price on site or from photos."
    else:
        opts = "".join(f'<option value="{p}">{e(n)}</option>' for n, p in c["types"])
        conds = "".join(f'<option value="{m}">{e(n)}</option>' for n, m in c["cond"])
        fields = f"""<div class="qrow"><label>Machine<select data-c="type">{opts}</select></label>
      <label>Condition<select data-c="cond">{conds}</select></label></div>
    <div class="qrow"><label>Number of machines<input type="number" min="1" max="50" value="1" data-c="qty"></label>
      <label class="qchk"><input type="checkbox" data-c="cab"> Add cab interior detail (+${c['cab']} each)</label></div>"""
        note = "Per machine price × condition. 3 or more machines get 10% off. We confirm the final price from photos."
    return f"""<section class="band paper" id="calc"><div class="wrap qwrap">
  <div class="qintro"><span class="eyebrow">Instant quote</span><h2>Your price in seconds</h2>
    <p class="lede">{e(note)}</p><p class="qalt">Ready to book or have questions? <a data-phone="sms" href="#">Text us</a> or <a href="#quote">send a quote request</a>.</p></div>
  <div class="qform calc" data-calc="{data}">
    {fields}
    <div class="calc-out"><span>Your estimate</span><b data-c="out">$0</b><small data-c="detail"></small></div>
  </div>
</div></section>
<script>(function(){{var b=document.querySelector('[data-calc]');if(!b)return;var c=JSON.parse(b.dataset.calc);
function g(k){{return b.querySelector('[data-c="'+k+'"]')}}function f(n){{return '$'+Math.round(n).toLocaleString()}}
function run(){{var t,d;if(c.kind==='rv'){{var L=Math.max(0,+g('len').value||0),r=+g('rate').value;t=Math.max(c.minimum,L*r);d=L+' ft × $'+r+'/ft'+(L*r<c.minimum?' (minimum applies)':'');}}
else if(c.kind==='pw'){{var sum=0,n=0;b.querySelectorAll('[data-pi]').forEach(function(x){{if(x.checked){{sum+=+x.dataset.pi;n++;}}}});var sq=Math.max(0,+g('sq').value||0);sum+=sq*c.sqft;t=Math.max(c.minimum,sum);d=(n?n+' area'+(n>1?'s':''):'')+(sq?(n?' + ':'')+sq+' sq ft':'')+(sum<c.minimum?' ($'+c.minimum+' minimum)':'');}}
else{{var p=+g('type').value,m=+g('cond').value,q=Math.max(1,+g('qty').value||1),cab=g('cab').checked?c.cab:0,u=p*m+cab;t=u*q;var off=q>=3?t*c.bulk:0;t-=off;d=q+' × '+f(u)+(off?' − 10% fleet discount':'');}}
g('out').textContent=f(t);g('detail').textContent=d;}}
b.addEventListener('input',run);b.addEventListener('change',run);run();}})();</script>
"""




def svc_links(cur=None):
    return '<p class="nearby"><b>Other services:</b> ' + ", ".join(f'<a href="/{x["slug"]}/">{e(x["name"])}</a>' for x in SERVICES if x["slug"] != cur) + ', <a href="/semi-truck-interior/">Semi truck interior</a></p>'


def service_page(v):
    path = f"/{v['slug']}/"
    inc = "".join(f"<li><b>{e(i)}</b></li>" for i in v["items"])
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": v["name"], "item": SITE + path}]}
    svc = {"@context": "https://schema.org", "@type": "Service", "serviceType": v["name"], "name": f"Mobile {v['name'].lower()}",
           "provider": {"@id": SITE + "/#business"}, "description": v["lead"],
           "areaServed": [{"@type": "City", "name": c["name"] + ", TX"} for c in CITIES]}
    out = head(v["title"], v["desc"], path, [crumbs, faq_ld(v["faq"]), svc])
    out += hero(v["kicker"], v["h1"], v["sub"], "Houston", f'<a href="/">Home</a> / {e(v["name"])}', v["go"])
    if v["slug"] == "ceramic-coating":
        out += coat_banner()
    cta = f'<a class="btn pri{" book-link" if v["cta"][1] == "#book" else ""}" href="{v["cta"][1]}">{e(v["cta"][0])}</a>'
    img_html = f'<img src="/img/work/{v["photo"]}.webp" alt="{e(v["alt"])}" loading="lazy" width="900" height="675">' if v.get("photo") else '<div class="pbox"><p class="mh">Prices</p>' + "".join(f"<p>{e(x)}</p>" for x in v["prices"].split(" · ")) + "</div>"
    out += f"""<section class="band" id="svc"><div class="wrap twocol">
  <div class="prose">
    <span class="eyebrow">{e(v['name'])}</span>
    <h2>{e(v['price'])}</h2>
    <p>{e(v['lead'])}</p>
    <ul class="mlist">{inc}</ul>
    {"" if not v.get("photo") else f'<p class="feeline">{e(v["prices"])}</p>'}
    <p>{e(v['extra'])}</p>
    <div class="ctas">{cta}<a class="btn line" href="/#packages">See all packages</a></div>
    {svc_links(v['slug'])}
  </div>
  {img_html}
</div></section>
"""
    if v.get("calc"):
        out += calc_section(v)
    if v.get("gallery"):
        out += '<section class="band" id="work"><div class="wrap"><div class="head"><span class="eyebrow">Real jobs</span><h2>Our recent work</h2></div><div class="wk">' + "".join(f'<figure class="wk-i"><img src="/img/work/{st}.webp" alt="{e(al)}" loading="lazy" width="900" height="675"></figure>' for st, al in v["gallery"]) + "</div></div></section>"
    if v.get("ba"):
        out += f"""<section class="band" id="results"><div class="wrap">
  <div class="head"><span class="eyebrow">Real results</span><h2>Before and after</h2><p class="lede">Drag the slider. Real cars, no filters.</p></div>
  <div class="bas three">{''.join(ba_fig(st, cp) for st, cp in v['ba'])}</div>
</div></section>"""
    out += review_cards(offset=[x["slug"] for x in SERVICES].index(v["slug"]) + 1)
    if v["slug"] == "ceramic-coating":
        out += membership("Get the coating free", "Join every 2 weeks for 12 months and we coat your car for free.")
    elif v["slug"] == "commercial-vehicle-detailing":
        out += packages("Single vehicle prices") + quote()
    elif v["slug"] in ("fleet-detailing", "rv-detailing", "heavy-equipment-detailing", "pressure-washing"):
        out += quote()
    elif v["slug"] in ("upholstery-cleaning", "window-tint-removal", "engine-bay-cleaning", "headlight-restoration", "golf-cart-atv-detailing", "paint-correction", "window-tinting", "ceramic-tint"):
        pass
    else:
        out += packages(f"{v['name']} prices")
    out += why() + steps() + area() + faq(v["faq"]) + email_offer()
    if v["slug"] != "fleet-detailing" and v["slug"] != "ceramic-coating":
        pass
    out += book(f"Book {v['name'].lower()} in about a minute. We come to you.") + foot()
    return out


EXT = dict(price=59, bug=10, radius=5, addr="11424 Spring Cypress Rd, Unit A3, Tomball, TX 77377",
           items=["Hand wash", "Spray wax", "Wheels cleaned", "Tire shine", "Exterior windows"])
EXT_FAQ = [
    ("Who can book the Driveway Wash?", "It's only for homes and offices within 5 miles of our shop at 11424 Spring Cypress Rd, Unit A3, Tomball, TX 77377. Not sure if you're in range? Text us your address and we'll tell you."),
    ("What's included?", "A hand wash, spray wax, wheels cleaned, tire shine and exterior windows. Bug removal is $10 extra."),
    ("Is it the same price for SUVs and trucks?", "Yes. It's $59 for any size vehicle."),
    ("How is it different from Wash & Wax?", "Wash & Wax adds wheel wells and door jambs and is available across our whole service area. The Driveway Wash is a lighter $59 wash for neighbors close to our shop."),
    ("Do I need to be home?", "No. Leave the car where we can reach every side of it. We bring our own water and power, and you pay after."),
]


def exterior_page():
    path = "/exterior-wash/"
    inc = "".join(f"<li><b>{e(i)}</b></li>" for i in EXT["items"])
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Driveway Wash", "item": SITE + path}]}
    svc = {"@context": "https://schema.org", "@type": "Service", "serviceType": "Mobile exterior hand wash (Driveway Wash)",
           "name": "Driveway Wash", "provider": {"@id": SITE + "/#business"},
           "description": "Hand wash, spray wax, wheels cleaned, tire shine and exterior windows at your home or office, within 5 miles of our shop at 11424 Spring Cypress Rd, Unit A3, Tomball, TX 77377. Bug removal $10 extra.",
           "offers": {"@type": "Offer", "price": EXT["price"], "priceCurrency": "USD"}}
    out = head("Driveway Wash $59 | Mobile Hand Wash & Spray Wax | Glossline",
               "Driveway Wash: mobile hand wash and spray wax for $59, any size vehicle: wheels, tire shine and exterior windows. Bug removal +$10. Within 5 miles of our shop.",
               path, [crumbs, faq_ld(EXT_FAQ), svc])
    out += hero("Driveway Wash", f"${EXT['price']} hand wash & spray wax.",
                f"Any size vehicle, at your home or office. Only within {EXT['radius']} miles of our shop on Spring Cypress Rd.", "Houston",
                f'<a href="/">Home</a> / Driveway Wash', ("See what's included", "#included"))
    out += f"""<section class="band" id="included"><div class="wrap twocol">
  <div class="prose">
    <span class="eyebrow">Neighbors only</span>
    <h2>Driveway Wash: ${EXT['price']}</h2>
    <p>We come to your driveway with our own water and power and wash your car by hand. You pay after.</p>
    <ul class="mlist">{inc}<li><b>Bug removal</b> +${EXT['bug']}</li></ul>
    <p class="feeline">Only available within {EXT['radius']} miles of our shop at <a href="https://www.google.com/maps/search/?api=1&amp;query={EXT['addr'].replace(' ', '+').replace(',', '%2C')}" target="_blank" rel="noopener">{e(EXT['addr'])}</a>. Not sure if you're in range? <a data-phone="sms" href="#">Text us your address</a>.</p>
    <p>Want wheel wells and door jambs too? See <a href="/#packages">Wash &amp; Wax</a>.</p>
    <p>Want it every 2 weeks, anywhere we serve? Join the <a href="/#wash-membership">Hand Wash Membership</a> from $89 a month.</p>
    <div class="ctas"><a class="btn pri book-link" href="#book">Book the Driveway Wash</a><a class="btn line" href="/#packages">See all packages</a></div>
  </div>
  <img src="/img/work/045.webp" alt="Green BMW M4 after an exterior hand wash" loading="lazy" width="900" height="675">
</div></section>
"""
    out += review_cards() + why() + steps() + faq(EXT_FAQ) + email_offer()
    out += book(f"Book your ${EXT['price']} Driveway Wash in about a minute.") + foot()
    return out



PRICE_FAQ = [
    ("How much does a full car detail cost in Houston?", "At Glossline, a full inside-and-out mobile detail is $250 to $525. The Essential Detail starts at $250 for a small car, the Deluxe at $300 and the Supreme at $425. SUVs, trucks and minivans cost more because there's more car to clean."),
    ("Why does an SUV cost more than a car?", "More seats, more carpet, a bigger cargo area and more paint to wash and wax. A 3rd-row SUV or minivan can take an extra hour or more compared with a small car."),
    ("Is there a travel fee?", "Only for Magnolia, The Woodlands, Katy, Humble, Sugar Land and Pearland: $50 per visit, waived when you book 2 or more vehicles. Everywhere else in our area there's no travel fee."),
    ("Do you charge extra for pet hair or stains?", "Only when there's a lot of it. Light pet hair removal is $35 and heavy is $75. Heavy seat stains, heavy headliner stains and excessive sand are $100 each. Text us photos and we'll tell you before we book."),
    ("Is the price I see the price I pay?", "Yes, unless the car needs something you didn't book, like heavy pet hair. If we find that on site, we show you and ask before doing any extra work."),
    ("Do I pay before or after?", "After. You pay when the detail is done and you're happy with it."),
    ("How much is a ceramic coating?", "Our 5-year ceramic coating is $999 for a small car, $1,149 for a mid-size SUV, $1,299 for a truck, $1,349 for a minivan and $1,500 for a 3rd-row SUV. It's free with the every-2-weeks membership on a 12-month commitment."),
]


def price_page():
    path = "/car-detailing-cost-houston/"
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Car detailing cost in Houston", "item": SITE + path}]}
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "How much does car detailing cost in Houston? (2026 price guide)",
           "author": {"@id": SITE + "/#business"}, "publisher": {"@id": SITE + "/#business"}, "datePublished": "2026-12-12", "dateModified": "2026-12-12"}
    adds = "".join(f"<li><b>{e(a['name'])}</b>: ${a['price']}</li>" for a in ADDONS)
    m = PLANS
    out = head("Car Detailing Cost in Houston: 2026 Price Guide | Glossline",
               "Real 2026 car detailing prices in Houston: full details from $250, interior from $315, ceramic coating from $999. What changes the price, add-ons, travel fees and memberships.",
               path, [crumbs, art, faq_ld(PRICE_FAQ)])
    out += hero("Car detailing cost in Houston", "Every price, out in the open.",
                "A full mobile detail costs $250 to $525 depending on your vehicle and package. Here's exactly what you get and what changes the price.",
                "Houston", '<a href="/">Home</a> / Car detailing cost', ("See every price", "#packages"))
    out += f"""<section class="band"><div class="wrap prose">
  <span class="eyebrow">The short answer</span>
  <h2>How much does a car detail cost?</h2>
  <p>At Glossline, a full inside-and-out detail is <b>$250 to $525</b>. Inside only is <b>$315 to $400</b>, and outside only is <b>$175 to $300</b>. We come to your home or office, with our own water and power, and you pay after.</p>
  <p>Most detailers make you call for a quote. We'd rather show you every price, so you can decide before you ever talk to us.</p>
</div></section>
"""
    out += packages("Every package and price")
    out += f"""<section class="band"><div class="wrap prose">
  <span class="eyebrow">What changes the price</span>
  <h2>Four things move the price</h2>
  <p><b>1. The size of your vehicle.</b> A minivan or 3rd-row SUV has more seats, more carpet and more paint than a small car, so it takes longer. That's why each package has four prices.</p>
  <p><b>2. The package.</b> The Essential is a solid inside-and-out clean. The Deluxe adds detail work like leather, headliner spots, door jambs and mats. The Supreme adds seat and carpet shampoo, a clay bar and hand wax.</p>
  <p><b>3. How much extra work the car needs.</b> Most cars need nothing extra. If yours has a lot of pet hair, heavy stains or sand, these add-ons cover the extra time:</p>
  <ul class="mlist">{adds}</ul>
  <p><b>4. Where you are.</b> There's no travel fee in most of our area. {e(FEE_NOTE)}</p>
  <p class="feeline">Not sure what your car needs? <a data-phone="sms" href="#">Text us a few photos</a> and we'll tell you the exact price before you book.</p>
</div></section>
<section class="band"><div class="wrap prose">
  <span class="eyebrow">Membership vs. one-time</span>
  <h2>Is a membership cheaper?</h2>
  <p>If you like your car clean all the time, yes. The membership is 2 visits a month for <b>${m[0][1]} a month</b> for cars, <b>${m[1][1]}</b> for SUVs and trucks and <b>${m[2][1]}</b> for 3rd-row SUVs and minivans. A single one-time Essential Detail on a small car is $250, so members get two visits for about the price of one.</p>
  <p>Sign up for 12 months and we add a <b>5-year ceramic coating free</b> and waive the $99 sign-up fee. <a href="/#membership">See the membership</a>.</p>
</div></section>
<section class="band"><div class="wrap prose">
  <span class="eyebrow">Ceramic coating</span>
  <h2>How much is a ceramic coating?</h2>
  <p>Our 5-year ceramic coating is $999 for a small car, $1,149 for a mid-size SUV, $1,299 for a truck, $1,349 for a minivan and $1,500 for a 3rd-row SUV. It makes the paint easier to wash, helps it shed water and protects it from sun and stains.</p>
  <p>It's worth it if you plan to keep the car for a few years and want it to stay glossy with less work. If you're selling soon, a Supreme Detail is usually the better spend. <a href="/ceramic-coating/">More about ceramic coating</a>.</p>
</div></section>
<section class="band"><div class="wrap prose">
  <span class="eyebrow">Cheap vs. professional</span>
  <h2>Why are some detailers so cheap?</h2>
  <p>A very low price usually means something is left out: less time on the car, no insurance if something gets damaged, or no reviews to stand behind. Ask any detailer three questions before you book:</p>
  <ul class="mlist"><li><b>Are you licensed and insured?</b> We are.</li><li><b>Can I see your reviews?</b> We have 700+ five-star Google reviews.</li><li><b>What exactly is included?</b> Every step of every package is listed on our site.</li></ul>
  <p>We're not the cheapest detailer in Houston, and we don't try to be. We'd rather do the job right and show you the price up front.</p>
  <div class="ctas"><a class="btn pri book-link" href="#book">Book online</a><a class="btn line" data-phone="sms" href="#">Text us photos</a></div>
</div></section>
"""
    out += review_cards() + faq(PRICE_FAQ)
    out += book("Book your detail online in about a minute. You'll see your exact price before you confirm.") + foot()
    return out

OFTEN_PATH = "/how-often-to-detail-car-houston/"
OFTEN_FAQ = [
    ("How often should I detail my car in Houston?", "For most drivers, a full interior and exterior detail every 3 to 4 months, with a wash every 2 weeks in between. Pets, kids, rideshare driving or parking outside under trees mean more often."),
    ("How often should I wash my car in Texas?", "About every 2 weeks. Houston sun and heat make bird droppings, bug splatter and tree sap harder to remove the longer they sit, so wash those off within a few days."),
    ("Is it bad to detail a car too often?", "Not if it's done right. Gentle hand washing and the right products don't hurt paint or interiors. What wears a car out is dirt, sun and spills left too long."),
    ("Does ceramic coating mean I can detail less often?", "It makes each wash faster and easier, and helps paint shed water, pollen and grime. You still need regular washes, but the car stays glossy with less work."),
    ("What's the easiest way to stay on schedule?", "A membership. We come every 2 weeks on a set schedule, so the car never gets to the point of needing a big rescue detail."),
]


def often_page():
    path = OFTEN_PATH
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "How often to detail your car in Houston", "item": SITE + path}]}
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "How often should you detail your car in Houston?",
           "author": {"@id": SITE + "/#business"}, "publisher": {"@id": SITE + "/#business"}, "datePublished": "2026-12-15", "dateModified": "2026-12-15"}
    m = PLANS; w = WASH_PLANS
    rows = [("Most commuters", "Every 3 to 4 months", "Every 2 weeks"),
            ("Pets or kids in the car", "Every 2 to 3 months", "Every 2 weeks, plus a vacuum"),
            ("Parked outside under trees", "Every 3 months", "Weekly in spring"),
            ("Rideshare or work vehicle", "Every 1 to 2 months", "Weekly"),
            ("Weekend or garage-kept car", "Every 6 months", "Monthly")]
    table = "".join(f"<tr><th scope=\"row\">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in rows)
    out = head("How Often Should You Detail Your Car in Houston? | Glossline",
               "Most Houston drivers need a full detail every 3 to 4 months and a wash every 2 weeks. A simple schedule by driver type, and why sun, heat and pollen change it.",
               path, [crumbs, art, faq_ld(OFTEN_FAQ)])
    out += hero("How often to detail your car in Houston", "Every 3 to 4 months, for most drivers.",
                "Plus a wash every 2 weeks. Here's a simple schedule, and what makes Houston cars need it more often.",
                "Houston", '<a href="/">Home</a> / How often to detail', ("See prices", "#packages"))
    out += f"""<section class="band"><div class="wrap prose">
  <span class="eyebrow">The short answer</span>
  <h2>How often should you detail your car?</h2>
  <p>For most Houston drivers, a <b>full detail every 3 to 4 months</b> and a <b>wash every 2 weeks</b> keeps a car clean, protects the paint and stops the inside from getting to the point where stains and odors set in.</p>
  <p>That's a starting point. How you use the car, where it's parked and who rides in it all change the answer.</p>
</div></section>
<section class="band"><div class="wrap prose">
  <span class="eyebrow">A simple schedule</span>
  <h2>Find your schedule</h2>
  <div class="ptable sched"><div class="ptwrap"><table><caption>How often to detail and wash, by how you use your car</caption>
  <thead><tr><th scope="col">If your car is…</th><th scope="col">Full detail</th><th scope="col">Wash</th></tr></thead><tbody>{table}</tbody></table></div></div>
</div></section>
<section class="band"><div class="wrap prose">
  <span class="eyebrow">Why Houston is different</span>
  <h2>What makes Houston cars need it more often</h2>
  <p><b>Sun and heat.</b> Bird droppings, bug splatter and tree sap are harder to remove the longer they bake on the paint. Wash them off within a few days instead of waiting for the next detail.</p>
  <p><b>Pollen and trees.</b> In spring, pollen coats every car parked outside. Cars parked under trees also collect sap and leaves all year, so they need washing more often.</p>
  <p><b>Lovebug season.</b> Lovebugs swarm in late spring and again in late summer. Their remains stick hard to the front of the car and are easiest to remove while they're fresh.</p>
  <p><b>Humidity.</b> Spills and damp carpet don't dry out fast in Houston air. Left alone, they can lead to odors, so clean them up quickly and keep the interior on schedule.</p>
</div></section>
<section class="band"><div class="wrap prose">
  <span class="eyebrow">Staying on schedule</span>
  <h2>The easy way to keep up</h2>
  <p>Most people mean to detail every few months and end up waiting a year. A membership fixes that: we come to you every 2 weeks on a set schedule.</p>
  <p>The maintenance membership is 2 details a month for <b>${m[0][1]} a month</b> for cars, <b>${m[1][1]}</b> for SUVs and trucks and <b>${m[2][1]}</b> for 3rd-row SUVs and minivans. Sign up for 12 months and we add a <b>5-year ceramic coating free</b>. If you only need the outside kept up, the Hand Wash Membership is 2 hand washes a month from <b>${w[0][1]} a month</b>.</p>
  <div class="ctas"><a class="btn pri" href="/#membership">See memberships</a><a class="btn line" href="/car-detailing-cost-houston/">See every price</a></div>
</div></section>
"""
    out += packages("One-time detail prices") + review_cards() + faq(OFTEN_FAQ)
    out += book("Book a detail online in about a minute. We come to you.") + foot()
    return out


COATVWAX_PATH = "/ceramic-coating-vs-wax/"
COATVWAX_FAQ = [
    ("Is ceramic coating better than wax?", "For protection that lasts, yes. Wax sits on top of the paint and wears off in weeks to a few months, faster in Houston heat. A ceramic coating bonds to the paint and our coating is rated for 5 years with regular washes."),
    ("How long does wax last in Texas?", "Spray wax lasts a few weeks. A hand wax lasts about 1 to 3 months. Strong sun, heat and frequent washing wear it off faster."),
    ("Can you put wax on top of a ceramic coating?", "You don't need to. Wax can hide the coating's water beading for a while without adding protection. Regular hand washes are all a coated car needs."),
    ("Does ceramic coating stop scratches and rock chips?", "No. It makes the paint easier to clean and helps it resist stains, but it won't stop rock chips or scratches from keys and brushes. Avoid automatic brush car washes."),
    ("Is ceramic coating worth it if I'm selling my car?", "Usually not. If you're selling in the next few months, a Supreme Detail with clay bar and hand wax gets the car looking its best for less."),
]


def coatvwax_page():
    path = COATVWAX_PATH
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Ceramic coating vs. wax", "item": SITE + path}]}
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "Ceramic coating vs. wax in Texas heat: which is better?",
           "author": {"@id": SITE + "/#business"}, "publisher": {"@id": SITE + "/#business"}, "datePublished": "2026-12-15", "dateModified": "2026-12-15"}
    pk = {p["name"]: p for p in PACKAGES}
    rows = [("Spray wax", "A few weeks", f"In the Essential and Deluxe Details, from ${pk['Essential Detail']['prices'][0]}"),
            ("Hand wax", "1 to 3 months", f"In Wash & Wax, from ${pk['Wash & Wax']['prices'][0]}, and the Supreme Detail"),
            ("Ceramic coating", "5 years, with regular washes", "From $999, or free with membership")]
    table = "".join(f"<tr><th scope=\"row\">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in rows)
    out = head("Ceramic Coating vs. Wax in Texas Heat | Glossline",
               "Wax lasts weeks to a few months in Houston heat. A ceramic coating lasts years. How they compare on protection, cost and upkeep, and which one fits your car.",
               path, [crumbs, art, faq_ld(COATVWAX_FAQ)])
    out += hero("Ceramic coating vs. wax", "Which one holds up in Texas heat?",
                "Wax looks great but wears off in weeks to months. A ceramic coating lasts years. Here's how to choose.",
                "Houston", '<a href="/">Home</a> / Ceramic coating vs. wax', ("Compare them", "#compare"))
    out += f"""<section class="band"><div class="wrap prose">
  <span class="eyebrow">The short answer</span>
  <h2>Which is better, ceramic coating or wax?</h2>
  <p>If you plan to keep your car for a few years, a <b>ceramic coating</b> is the better protection. It bonds to the paint, lasts years instead of weeks and makes every wash faster.</p>
  <p>If you're selling soon or just want a quick shine, <b>wax</b> does the job for less. It looks great, it just doesn't last, especially in Houston sun.</p>
</div></section>
<section class="band" id="compare"><div class="wrap prose">
  <span class="eyebrow">Side by side</span>
  <h2>How they compare</h2>
  <div class="ptable sched"><div class="ptwrap"><table><caption>Wax and ceramic coating at Glossline</caption>
  <thead><tr><th scope="col">Protection</th><th scope="col">Lasts</th><th scope="col">Price</th></tr></thead><tbody>{table}</tbody></table></div></div>
</div></section>
<section class="band"><div class="wrap prose">
  <span class="eyebrow">The difference</span>
  <h2>What wax does, and what a coating does</h2>
  <p><b>Wax</b> is a thin layer that sits on top of the paint. It adds gloss and helps water bead off, but heat, sun and washing wear it away. In a Houston summer, that happens fast.</p>
  <p><b>A ceramic coating</b> is a liquid that bonds to the paint and hardens into a tough, glossy layer. Water, pollen, sap and grime have a harder time sticking to it, so the car stays cleaner and rinses off easier. Our coating is rated for 5 years with regular washes.</p>
  <p>Before we coat, we wash, decontaminate with iron remover and a clay bar, and do a single-stage paint correction. That prep is included in the price, because a coating locks in whatever the paint looks like underneath.</p>
</div></section>
<section class="band"><div class="wrap prose">
  <span class="eyebrow">Be realistic</span>
  <h2>What a ceramic coating won't do</h2>
  <ul class="mlist"><li><b>It won't stop rock chips or scratches.</b> It makes paint easier to keep clean, not bulletproof.</li><li><b>It doesn't replace washing.</b> A coated car still needs regular hand washes. They just go faster.</li><li><b>It won't fix heavy swirls on its own.</b> If your paint is badly swirled, <a href="/paint-correction/">2-step paint correction</a> first gives the best result.</li></ul>
  <p>Avoid automatic brush car washes on a coated car. Hand washes keep the coating, and the paint under it, in the best shape.</p>
</div></section>
<section class="band"><div class="wrap prose">
  <span class="eyebrow">How to choose</span>
  <h2>Which one is right for you?</h2>
  <p><b>Selling in the next few months?</b> Get the <b>Supreme Detail</b>. The clay bar and hand wax get the car looking its best for less.</p>
  <p><b>Keeping the car for years?</b> Get the <b>ceramic coating</b>. It costs more up front but saves you from waxing over and over. <a href="/ceramic-coating/">See ceramic coating prices</a>.</p>
  <p><b>Want it clean all the time?</b> Join the <b>every-2-weeks membership</b> for 12 months and the ceramic coating is <b>free</b>. Then we keep it washed on schedule. <a href="/#membership">See the membership</a>.</p>
  <div class="ctas"><a class="btn pri book-link" href="#book">Book online</a><a class="btn line" data-phone="sms" href="#">Text us photos</a></div>
</div></section>
"""
    out += review_cards() + faq(COATVWAX_FAQ)
    out += book("Book a detail or ceramic coating online in about a minute. We come to you.") + foot()
    return out


def article_page(x):
    """Guide pages from tools/articles.py."""
    path = f"/{x['slug']}/"
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": x["crumb"], "item": SITE + path}]}
    art = {"@context": "https://schema.org", "@type": "Article", "headline": x["title"].split(" | ")[0], "description": x["desc"],
           "image": SITE + "/img/og.jpg", "mainEntityOfPage": SITE + path, "author": {"@id": SITE + "/#business"},
           "publisher": {"@id": SITE + "/#business"}, "datePublished": x["date"], "dateModified": x.get("updated", x["date"])}
    out = head(x["title"], x["desc"], path, [crumbs, art, faq_ld(x["faq"])])
    out += hero(x["kicker"], x["h1"], x["sub"], "Houston", f'<a href="/">Home</a> / {e(x["crumb"])}', ("See my price", "#packages"))
    for eyebrow, h2, body in x["sections"]:
        if isinstance(body, dict):
            th = "".join(f'<th scope="col">{e(c)}</th>' if c else "<td></td>" for c in body["head"])
            tr = "".join(f'<tr><th scope="row">{e(row[0])}</th>' + "".join(f"<td>{e(c)}</td>" for c in row[1:]) + "</tr>" for row in body["rows"])
            body = f'<div class="ptable sched"><div class="ptwrap"><table><caption>{e(body["caption"])}</caption><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></div>'
        out += f"""<section class="band"><div class="wrap prose">
  <span class="eyebrow">{e(eyebrow)}</span>
  <h2>{e(h2)}</h2>
  {price_fill(body)}
</div></section>
"""
    out += packages("Detail prices") + review_cards(2) + faq(x["faq"]) + book()
    return out.replace('href="#membership"', 'href="/#membership"') + foot()


SEMI = dict(price=350, items=[
    "Fridge cleaned inside and out", "Microwave cleaned inside and out", "Sleeper bunk and mattress vacuumed",
    "Cabinets, shelves and storage wiped down", "Dashboard, console and steering wheel detailed",
    "Seats cleaned and vacuumed", "Floors and mats vacuumed and scrubbed", "Door panels and steps cleaned",
    "Interior windows and mirrors, no streaks", "Cup holders, vents and crevices blown out"])
SEMI_FAQ = [
    ("How much is a semi truck interior detail?", "$350 for the full cab and sleeper interior. Very heavy jobs (lots of trash, mold or spills) may cost more. Text us photos and we'll confirm the price first."),
    ("Do you clean the fridge and microwave?", "Yes. We clean the fridge and microwave inside and out, plus the cabinets and storage in the sleeper."),
    ("Where do you do the detail?", "We come to you: your yard, your home or a truck stop parking spot where we're allowed to work. We bring our own water and power."),
    ("How long does it take?", "Most semi interiors take 3 to 5 hours depending on size and condition."),
    ("Do you detail fleets?", "Yes. If you have more than one truck, ask about fleet pricing and a regular schedule."),
]


def semi_page():
    path = "/semi-truck-interior/"
    inc = "".join(f"<li><b>{e(i)}</b></li>" for i in SEMI["items"])
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Semi truck interior detail", "item": SITE + path}]}
    svc = {"@context": "https://schema.org", "@type": "Service", "serviceType": "Mobile semi truck interior detailing",
           "name": "Semi Truck Interior Detail", "provider": {"@id": SITE + "/#business"},
           "description": "Full cab and sleeper interior detail for semi trucks, including the fridge and microwave inside and out. We come to you.",
           "areaServed": [{"@type": "City", "name": c["name"] + ", TX"} for c in CITIES],
           "offers": {"@type": "Offer", "price": SEMI["price"], "priceCurrency": "USD"}}
    out = head("Semi Truck Interior Detailing $350 | Glossline",
               f"Mobile semi truck interior detail for ${SEMI['price']}: cab and sleeper, fridge and microwave cleaned inside and out, bunk, cabinets, floors and windows. Houston, Tomball, Spring, Cypress.",
               path, [crumbs, faq_ld(SEMI_FAQ), svc])
    out += f"""<header class="shero" id="top"><div class="wrap">
  <div class="sh-l"><div class="crumbs"><a href="/">Home</a> / Semi truck interior</div>
    <h1><span class="h1k">Semi truck interior detail</span>Your cab and sleeper, like new.</h1>
    <p class="sh-sub">Fridge, microwave, bunk, cabinets, floors and dash, all cleaned where your truck is parked. ${SEMI['price']} for the interior.</p>
    <div class="ctas"><a class="btn pri book-link" href="#book">Book online</a><a class="btn line" data-phone="sms" href="#">Text us</a><a class="btn line" data-phone="tel" href="#">Call <span class="num"></span></a></div>
    <p class="grate"><span class="rstars">{STAR*5}</span><b>5.0</b> from 700+ Google reviews · You pay after</p>
  </div>
  <div class="sh-r"><img src="/img/work/semi-cab-1200.webp" srcset="/img/work/semi-cab-700.webp 700w, /img/work/semi-cab-1200.webp 1200w" sizes="(max-width:800px) 100vw, 50vw" alt="A clean Freightliner semi truck cab after a Glossline interior detail: dash, steering wheel, seat and floor mat" width="1200" height="750" fetchpriority="high"></div>
</div></header>
<section class="band" id="included"><div class="wrap twocol">
  <div class="prose">
    <span class="eyebrow">What's included</span>
    <h2>${SEMI['price']} interior detail</h2>
    <p>You live in your truck, so we clean it like a home. We come to your yard, home or a spot where we're allowed to work, with our own water and power.</p>
    <ul class="mlist">{inc}</ul>
    <p class="feeline">Very heavy jobs (lots of trash, mold or spills) may cost more. Text us photos and we'll confirm your price before we start.</p>
    <p>Running more than one truck? Ask about <a href="/fleet-detailing/">fleet pricing</a>.</p>
    <div class="ctas"><a class="btn pri book-link" href="#book">Book online now</a><a class="btn line" data-phone="sms" href="#">Text us photos</a></div>
    <p class="feeline">Booking online? Pick <b>Interior only</b>, then <b>Semi Truck Interior Detail</b>.</p>
  </div>
  <img src="/img/work/semi-peterbilt-1200.webp" srcset="/img/work/semi-peterbilt-700.webp 700w, /img/work/semi-peterbilt-1200.webp 1200w" sizes="(max-width:800px) 100vw, 50vw" alt="A white Peterbilt semi truck at a truck yard, ready for a Glossline interior detail" loading="lazy" width="1200" height="900">
</div></section>
"""
    out += review_cards() + why() + steps() + quote() + faq(SEMI_FAQ)
    out += book(f"Book your ${SEMI['price']} semi truck interior online in about a minute. Pick Interior only, then Semi Truck Interior Detail.") + foot()
    return out


GIFT_AMOUNTS = [50, 100, 150, 250]
GIFT_FAQ = [
    ("How do gift cards work?", "Pick an amount and a card design, then choose to send it to yourself or straight to the person you're gifting. It's delivered by email with a code they use when paying for their detail."),
    ("What can the gift card be used for?", "Any Glossline service: the Essential, Deluxe and Supreme Details, Interior Only, Wash & Wax, add-ons, ceramic coating, the maintenance membership and the Hand Wash Membership."),
    ("Can I choose my own amount?", "Yes. Pick one of the set amounts or choose Custom and enter any amount."),
    ("How fast is it delivered?", "Right after checkout, by email. Great for last-minute gifts."),
    ("Which amount covers a full detail?", "The Essential Detail starts at $250 and the Deluxe Detail at $300 for a small car. A $250 card covers an Essential Detail on most cars, and smaller cards go toward any service."),
]


def gift_page():
    path = "/gift-cards/"
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Gift cards", "item": SITE + path}]}
    cards = "".join(f'<a class="gcard" href="{GIFT_URL}" target="_blank" rel="noopener"><span class="gc-brand">GLOSSLINE</span><b>${a}</b><span class="gc-go">Buy &rarr;</span></a>' for a in GIFT_AMOUNTS)
    cards += f'<a class="gcard gc-custom" href="{GIFT_URL}" target="_blank" rel="noopener"><span class="gc-brand">GLOSSLINE</span><b>Any amount</b><span class="gc-go">Choose custom &rarr;</span></a>'
    out = head("Car Detailing Gift Cards | Glossline Mobile Detailing Houston",
               "Give the gift of a clean car. Glossline eGift cards for mobile detailing in Houston, Tomball, Spring and Cypress. $50, $100, $150, $250 or any amount, delivered by email.",
               path, [crumbs, faq_ld(GIFT_FAQ)])
    out += f"""<header class="shero" id="top"><div class="wrap">
  <div class="sh-l"><div class="crumbs"><a href="/">Home</a> / Gift cards</div>
    <h1><span class="h1k">Gift cards</span>Give the gift of a clean car.</h1>
    <p class="sh-sub">A Glossline detail at their driveway. Sent by email in minutes, good for any service.</p>
    <div class="ctas"><a class="btn pri gift-link" href="{GIFT_URL}" target="_blank" rel="noopener">Buy a gift card</a><a class="btn line" href="#amounts">See amounts</a></div>
    <p class="grate"><span class="rstars">{STAR*5}</span><b>5.0</b> from 700+ Google reviews</p>
  </div>
  <div class="sh-r"><div class="gcard gc-hero"><span class="gc-brand">GLOSSLINE</span><small>MOBILE DETAILING</small><b>Gift Card</b><span class="gc-go">Good for any detail</span></div></div>
</div></header>
<section class="band" id="amounts"><div class="wrap">
  <div class="head"><span class="eyebrow">Pick an amount</span><h2>Gift cards from $50</h2><p class="lede">Tap an amount to buy. You'll pick a card design and who it goes to at checkout.</p></div>
  <div class="gcards">{cards}</div>
  <p class="feeline" style="text-align:center;margin-top:18px">A $250 card covers an Essential Detail on most cars. See <a href="/#packages">all prices</a>.</p>
</div></section>
<section class="band paper" id="how"><div class="wrap">
  <div class="head"><span class="eyebrow">How it works</span><h2>Easy to give, easy to use</h2></div>
  <ol class="gsteps"><li><b>Pick an amount and design</b><span>Birthday, holiday, thank you and more.</span></li><li><b>Send it by email</b><span>To yourself or straight to them, with a message.</span></li><li><b>They book a detail</b><span>We come to their home or office, and the card pays for it.</span></li></ol>
  <div class="ctas" style="justify-content:center;margin-top:26px"><a class="btn pri gift-link" href="{GIFT_URL}" target="_blank" rel="noopener">Buy a gift card</a></div>
</div></section>
"""
    out += review_cards() + faq(GIFT_FAQ) + foot()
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
         f"- Shop address: {SHOP_LINE} (detailing is done at the customer's location)",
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
    L += ["", "## Service pages"] + [f"- {v['name']}: {SITE}/{v['slug']}/ ({v['prices']})" for v in SERVICES]
    L += ["", "## Add-ons"] + [f"- {a['name']}: ${a['price']}. {a['what']}" for a in ADDONS]
    L += ["", "## Maintenance membership",
          "- 2 details a month (every 2 weeks): " + " / ".join(f"${w}/month ({v})" for v, w, f in PLANS),
          "- $99 one-time sign-up fee, priority scheduling, 15% off add-ons, 3-month minimum",
          "- Free 5-year ceramic coating with the every-2-weeks plan on a 12-month commitment (sign-up fee waived)",
          "", "## Hand Wash Membership (exterior only)",
          "- 2 exterior hand washes a month (every 2 weeks): " + " / ".join(f"${w}/month ({v})" for v, w, f in WASH_PLANS),
          "- Each wash: " + ", ".join(WASH_ITEMS) + ". No interior work. No sign-up fee, 3-month minimum, then month to month. Whole service area. No ceramic coating offer.",
          "", "## Pages", f"- Home: {SITE}/"] + [f"- Mobile car detailing in {c['name']}, TX: {SITE}/{c['slug']}/" for c in CITIES] + [f"- Mobile detailing and membership in {h.get('title', h['name'])}, {h['city']}: {SITE}/{h['slug']}/" for h in HOODS]
    L += ["", "## Guides"] + [f"- {x['title'].split(' | ')[0]}: {SITE}/{x['slug']}/" for x in ARTICLES]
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
    ("Same-day detailing", ["Same-day detailing depends on availability."]),
    ("Maintenance membership", ["Membership plans are billed monthly and renew automatically until cancelled. Plans include a one-time $99 sign-up fee and a 3-month minimum, after which the plan is month to month. Members receive priority scheduling and 15% off add-ons. Plan prices depend on vehicle size."]),
    ("Hand Wash Membership", ["The Hand Wash Membership is exterior only: 2 hand washes a month, billed monthly and renewing automatically until cancelled. There is no sign-up fee and a 3-month minimum, after which the plan is month to month. Prices depend on vehicle size. It does not include the free ceramic coating offer. Travel fees apply per visit in travel-fee areas."]),
    ("Free 5-year ceramic coating offer", ["The free 5-year ceramic coating is available with the every-2-weeks membership plan on a 12-month commitment, billed monthly; the sign-up fee is waived. The coating includes a hand wash, wheels cleaned, clay bar treatment, 5-year ceramic coating and tire shine. Coating value: $999 small car, $1,149 mid-size SUV, $1,299 truck, $1,500 3rd-row SUV, $1,349 minivan. If the membership is cancelled before the 12 months are complete, you agree to pay the unused part of the coating value, prorated by month (for example, $83.25 for each month left for a small car). One vehicle per plan. The coating has no cash value."]),
    ("10% off email offer", ["The 10% off code is for a customer's first detail, one use per customer, and cannot be combined with other offers or applied to memberships unless we say otherwise. We may change or end the offer at any time."]),
    ("Photos", ["We may take before and after photos of the vehicle to document our work. We may use photos of the vehicle (not of you, your home address or license plate) in our marketing. If you'd prefer we don't, tell us before the service."]),
    ("Changes to these terms", ["We may update these terms from time to time. The version on this page at the time of your booking applies."]),
    ("Contact", ['Questions about these terms? Email <a href="mailto:info@glosslinetx.com">info@glosslinetx.com</a> or call (713) 302-5350.']),
]

PRIVACY = [
    ("Overview", ["This policy explains what information Glossline Mobile Detailing collects through glosslinetx.com and when you book with us, and how we use it."]),
    ("Information we collect", ['<ul><li>Booking details you give us, such as your name, phone, email, service address, vehicle and appointment notes.</li><li>Quote requests, including the photos and details you send.</li><li>Your email address if you sign up for our email list.</li><li>Basic information about how you found our site (for example, the social app or search engine that sent you).</li><li>Information your browser stores on your device to remember things like your vehicle size and whether you closed our pop-up.</li></ul>']),
    ("How we use it", ["We use your information to schedule and provide your detail, send quotes, contact you about your appointment, process payments, send offers if you joined our email list, and understand which of our marketing works. We do not sell your personal information."]),
    ("Services we use", ["Bookings and payments are handled by our booking and payment providers (Urable). Quote requests and email signups are delivered to us through FormSubmit. Our website is hosted on GitHub Pages and uses Google Fonts. We use the Meta Pixel to measure visits and booking clicks from our Facebook and Instagram ads and to show our ads to people likely to be interested; Meta may use cookies for this. We also use Google Analytics and Google Ads measurement, which may use cookies, to see how people use the site and which ads lead to visits and bookings. These providers process information on our behalf under their own privacy policies."]),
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
    for h in HOODS:
        d = ROOT / h["slug"]; d.mkdir(exist_ok=True)
        (d / "index.html").write_text(city_page(h) if h["slug"] in LOCAL else hood_page(h))
    for v in SERVICES:
        (ROOT / v["slug"]).mkdir(exist_ok=True); (ROOT / v["slug"] / "index.html").write_text(service_page(v))
    for slug, city_slug in RETIRED_HOODS:  # retired neighborhood pages forward to their city page
        (ROOT / slug).mkdir(exist_ok=True)
        (ROOT / slug / "index.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved</title>
<link rel="canonical" href="{SITE}/{city_slug}/"><meta http-equiv="refresh" content="0; url=/{city_slug}/">
<script>location.replace("/{city_slug}/");</script></head><body><a href="/{city_slug}/">Mobile detailing in {city_slug.replace("-", " ").title()}</a></body></html>
""")
    (ROOT / "exterior-wash").mkdir(exist_ok=True); (ROOT / "exterior-wash" / "index.html").write_text('<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="' + SITE + '/#wash-membership"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=/#wash-membership"><a href="/#wash-membership">See our hand wash options</a>')
    (ROOT / "car-detailing-cost-houston").mkdir(exist_ok=True); (ROOT / "car-detailing-cost-houston" / "index.html").write_text(price_page())
    (ROOT / OFTEN_PATH.strip("/")).mkdir(exist_ok=True); (ROOT / OFTEN_PATH.strip("/") / "index.html").write_text(often_page())
    (ROOT / COATVWAX_PATH.strip("/")).mkdir(exist_ok=True); (ROOT / COATVWAX_PATH.strip("/") / "index.html").write_text(coatvwax_page())
    for x in ARTICLES:
        (ROOT / x["slug"]).mkdir(exist_ok=True); (ROOT / x["slug"] / "index.html").write_text(article_page(x))
    (ROOT / "semi-truck-interior").mkdir(exist_ok=True); (ROOT / "semi-truck-interior" / "index.html").write_text(semi_page())
    (ROOT / "gift-cards").mkdir(exist_ok=True); (ROOT / "gift-cards" / "index.html").write_text(gift_page())
    # Short link for yard signs / QR codes: /book/ forwards to the Urable booking page.
    BOOK_URL = "https://app.urable.com/virtual-shop/HjsLaeZbSEwOreS89EKc"
    (ROOT / "book").mkdir(exist_ok=True)
    (ROOT / "book" / "index.html").write_text(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Book your Glossline detail</title><meta http-equiv="refresh" content="0; url={BOOK_URL}">
<link rel="canonical" href="{SITE}/"><script>location.replace("{BOOK_URL}");</script></head>
<body style="font-family:system-ui,sans-serif;padding:40px;text-align:center">Opening booking&hellip; <a href="{BOOK_URL}">Tap here if it doesn't open</a>.</body></html>
""")
    for slug, t, d, secs in (("terms", "Terms of Service", "Terms of service for Glossline Mobile Detailing: booking, pricing, payment, travel fee, cancellations, membership and ceramic coating offer.", TERMS),
                             ("privacy", "Privacy Policy", "How Glossline Mobile Detailing collects, uses and protects your information.", PRIVACY)):
        (ROOT / slug).mkdir(exist_ok=True); (ROOT / slug / "index.html").write_text(legal_page(slug, t, d, secs))
    urls = ["/"] + [f"/{c['slug']}/" for c in CITIES] + [f"/{h['slug']}/" for h in HOODS] + [f"/{v['slug']}/" for v in SERVICES] + ["/car-detailing-cost-houston/", OFTEN_PATH, COATVWAX_PATH] + [f"/{x['slug']}/" for x in ARTICLES] + ["/semi-truck-interior/", "/gift-cards/", "/terms/", "/privacy/"]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    bots = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
            "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended", "DuckAssistBot", "Meta-ExternalAgent"]
    (ROOT / "robots.txt").write_text("".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    (ROOT / "llms.txt").write_text(llms_txt())
    home = (ROOT / "index.html").read_text()
    for f in [ROOT / "index.html"] + sorted(ROOT.glob("*/index.html")):
        t = fill_phone(f.read_text())
        # Links to a section this page doesn't have go to that section on the home page instead of doing nothing.
        t = re.sub(r'href="#([\w-]+)"', lambda m: m[0] if f'id="{m[1]}"' in t or f'id="{m[1]}"' not in home else f'href="/#{m[1]}"', t)
        f.write_text(t)
    print("built", len(urls), "pages")


if __name__ == "__main__":
    main()
