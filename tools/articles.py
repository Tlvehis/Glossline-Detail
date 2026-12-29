"""Guide articles that share one layout. Add a new dict here and run python3 tools/build.py: the page, sitemap, footer link and llms.txt entry are all made for you.
{ww} {int} {ess} {dlx} {sup} fill in the current small-car starting prices."""

ARTICLES = [
dict(slug="mobile-detailing-vs-car-wash", crumb="Mobile detailing vs. car wash", foot="Detailing vs. car wash", date="2026-12-29",
    title="Mobile Detailing vs. Car Wash: Which Do You Need? | Glossline",
    desc="A car wash cleans the outside in minutes. A mobile detail cleans the whole car by hand at your home. What each one does, what it costs and when to pick it.",
    kicker="Mobile detailing vs. car wash", h1="Which one do you need?",
    sub="A wash is quick and keeps dirt off. A detail is slower and gets the whole car clean. Most cars need both.",
    sections=[
      ("The short answer", "What's the difference?", """<p>A <b>car wash</b> cleans the outside. It takes minutes and costs the least. A <b>detail</b> cleans the inside and outside by hand, including the places a wash never touches: seats, vents, cupholders, door jambs and wheel wells.</p>
<p>If the car is only dusty, get a wash. If it smells, has stains, or you've stopped wanting to give people a ride, you need a detail.</p>"""),
      ("Side by side", "How they compare", dict(caption="Car wash and mobile detail compared", head=["", "Automatic car wash", "Mobile detail"], rows=[
          ("Where", "You drive there and wait", "We come to your home or office"),
          ("Time", "Minutes", "Usually 2 to 3 hours, and you don't have to be there"),
          ("Outside", "Machine brushes or spray", "Hand wash, wheels, bugs and door jambs"),
          ("Inside", "Vacuum, often do-it-yourself", "Vacuum, panels, vents, mats and glass"),
          ("Stains and pet hair", "Not covered", "Seat shampoo and pet hair removal available"),
          ("Best for", "Regular upkeep", "A real reset")])),
      ("Your paint", "Are automatic car washes bad for paint?", """<p>Brush washes can be. The brushes touch hundreds of cars a day, and grit caught in them can leave fine swirl marks. You'll notice them most on black and dark blue paint in direct sun.</p>
<p>Touchless washes skip the brushes and rely on stronger soap. They're gentler on paint but often leave a film of dirt behind. A careful hand wash is the safest option for paint you care about, and it's what we'd use on any car with a <a href="/ceramic-coating/">ceramic coating</a>.</p>"""),
      ("What it costs", "What a detail costs", """<p>At Glossline, exterior-only Wash &amp; Wax starts at <b>${ww}</b>, Essential Detail at <b>${ess}</b> and Deluxe Detail at <b>${dlx}</b> for a small car. Bigger vehicles cost more. See the <a href="/car-detailing-cost-houston/">full Houston price guide</a>.</p>
<p>A detail costs a lot more than a wash because one of our technicians spends hours on a single car. If a quick exterior clean is all you need, a car wash is the better buy, and we'd rather tell you that.</p>"""),
      ("How to choose", "When to pick each one", """<ul class="mlist"><li><b>Pick a car wash</b> when the outside is dusty and the inside is fine.</li><li><b>Pick a detail</b> for stains, odors, pet hair, a long road trip, or before you sell the car.</li><li><b>Pick a <a href="/#membership">membership</a></b> if you want it to stay clean without thinking about it. Exterior-only hand washes start at $89 a month for 2 visits.</li></ul>""")],
    faq=[("Is a car detail the same as a car wash?", "No. A wash cleans the outside of the car. A detail cleans the inside and outside by hand, including seats, vents, mats, wheels and door jambs."),
         ("Is mobile detailing as good as going to a shop?", "For detailing, yes. We bring our own water, power and equipment. A few jobs, such as window tinting, are better done indoors, so we do those at our shop."),
         ("How often should I wash my car between details?", "About every 2 weeks in Houston. Wash off bird droppings, bugs and tree sap within a few days."),
         ("Will a detail remove swirl marks from a car wash?", "Not completely. Wax can hide light swirls for a while. Paint correction is what removes them.")]),
dict(slug="how-long-does-car-detailing-take", crumb="How long detailing takes", foot="How long it takes", date="2026-12-29",
    title="How Long Does Car Detailing Take? | Glossline Houston",
    desc="Most mobile details take 2 to 3 hours. A car in rough shape can take 4 to 5. What adds time, how to speed it up, and what to do while we work.",
    kicker="How long does car detailing take?", h1="Usually 2 to 3 hours.",
    sub="A car in rough shape can take 4 to 5. Here's what changes the time and how to plan around it.",
    sections=[
      ("The short answer", "How long will my car take?", """<p>Plan on <b>2 to 3 hours</b> for most details. If the car has heavy stains, thick pet hair or hasn't been cleaned in years, plan on <b>4 to 5 hours</b>.</p>
<p>Because we come to you, that isn't time in a waiting room. You can work, sleep or leave. We just need access to the car.</p>"""),
      ("What adds time", "Five things that make a detail take longer", """<ul class="mlist"><li><b>Size.</b> A 3rd-row SUV or minivan has more seats, more carpet and more paint. It can take an extra hour or more compared with a small car.</li><li><b>Pet hair.</b> Hair woven into carpet has to be worked out by hand.</li><li><b>Stains.</b> Seat shampoo uses hot water extraction, and old stains can need more than one pass.</li><li><b>Sand and mud.</b> Both pack down into seams and seat tracks.</li><li><b>Clay bar and hand wax.</b> These are done one panel at a time.</li></ul>"""),
      ("Other services", "How long other jobs take", dict(caption="Typical time by service", head=["Service", "Typical time"], rows=[
          ("Standard detail", "2 to 3 hours"), ("Detail on a car in rough shape", "4 to 5 hours"), ("Semi truck interior", "3 to 5 hours"),
          ("Headlight restoration", "About 1 hour"), ("Window tint removal (at our shop)", "1.5 to 2 hours")])),
      ("Before we arrive", "How to make it go faster", """<ul class="mlist"><li>Take out valuables, car seats and loose items.</li><li>Park where we can walk all the way around the car.</li><li>Put gate codes, garage levels and spot numbers in your booking.</li><li>Text us photos if the car is in rough shape, so we can set aside enough time.</li></ul>
<p>You don't need to put out a hose or an extension cord. We bring our own water and power.</p>"""),
      ("Afterward", "Can I drive it right away?", """<p>Yes, in most cases. If the seats or carpets were shampooed, they may still be damp. Crack the windows in a garage or run the A/C for a while to help them dry.</p>
<p>The easiest way to keep visits short is to not let the car get bad. See <a href="/how-often-to-detail-car-houston/">how often to detail your car</a>, or join the <a href="/#membership">every-2-weeks membership</a>.</p>""")],
    faq=[("How long does a full car detail take?", "Usually 2 to 3 hours. A car in rough shape can take 4 to 5."),
         ("Do I have to be home the whole time?", "No. Tell us how to reach the car when you book, and we'll let you know when it's done."),
         ("How long do seats take to dry after shampooing?", "It depends on the weather and how soaked the stains were. Plan on several hours. Open windows or running the A/C helps."),
         ("Can I get a detail the same day?", "Yes, when a spot is open. Text us and we'll fit you in if we can.")]),
]
