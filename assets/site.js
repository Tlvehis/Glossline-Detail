/* ===== Edit these three lines ===== */
const BOOK_URL = "https://app.urable.com/virtual-shop/HjsLaeZbSEwOreS89EKc"; // Glossline booking page on Urable
const PHONE = "7133025350"; // digits only
const INSTAGRAM = "glosslinetx"; // handle without the @
/* ================================== */

/* Meta Pixel events (base code + PageView are in each page's <head>) */
function gcontact() { try { if (window.gtag) window.gtag("event", "conversion", { send_to: "AW-17873053982/UfN3CLWkx-4bEJ7SxMpC", transport_type: "beacon" }); } catch (e) {} }
function gconv() { try { if (window.gtag) window.gtag("event", "conversion", { send_to: "AW-17873053982/w9jrCNjpvsQdEJ7SxMpC" }); } catch (e) {} }
// Google Analytics: the same clicks, under plain names.
function gaEvent(ev, p) {
  const n = { Call: "call_click", Text: "text_click", "Gift card": "gift_card_click", Booking: "book_click",
              Membership: "membership_click", "Custom quote": "quote_request", "10% email offer": "email_signup" }[p.content_name];
  if (n && window.gtag) window.gtag("event", n, { send_to: "G-PGJYMJBP3D", click_area: p.content_category || "", transport_type: "beacon" });
}
function track(ev, params) { try { gaEvent(ev, params || {}); } catch (e) {} try { if (window.fbq) window.fbq("track", ev, params || {}); } catch (e) {} }

(() => {
  for (const a of document.querySelectorAll(".book-link")) {
    a.href = BOOK_URL; a.target = "_blank"; a.rel = "noopener";
    a.addEventListener("click", () => {
      const sec = a.closest("section,header,nav,.mbar");
      const where = sec && sec.id === "membership" ? "Membership" : (sec && sec.id) || "Book button";
      gconv(); track("Lead", { content_name: where === "Membership" ? "Membership" : "Booking", content_category: where });
    });
  }
  if (PHONE) {
    const pretty = PHONE.replace(/^(\d{3})(\d{3})(\d{4})$/, "($1) $2-$3");
    for (const el of document.querySelectorAll("[data-phone]")) {
      el.href = (el.dataset.phone === "sms" ? "sms:+1" : "tel:+1") + PHONE;
      const t = el.querySelector(".num"); if (t) t.textContent = pretty;
      el.classList.add("on");
      el.addEventListener("click", () => { gcontact(); track("Contact", { content_name: el.dataset.phone === "sms" ? "Text" : "Call" }); });
    }
  }
  for (const a of document.querySelectorAll("[data-ig]")) {
    a.href = "https://www.instagram.com/" + INSTAGRAM + "/";
    a.textContent = "Instagram @" + INSTAGRAM;
  }
  const yr = document.getElementById("yr"); if (yr) yr.textContent = new Date().getFullYear();

  // ---- vehicle size: lookup + manual picker, swaps every price on the page ----
  const SIZE_NAMES = ["Small car", "Mid-size SUV", "3rd-row SUV / truck", "Minivan"];
  const PLAN_FOR_SIZE = [0, 0, 1, 2]; // membership: cars & small SUVs / Tahoes & trucks / minivans
  const picker = document.querySelector(".sizes:not(.freq)");
  const btns = picker ? [...picker.querySelectorAll("button")] : [];
  const result = document.getElementById("vresult");
  const store = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (_) {} };
  const recall = k => { try { return localStorage.getItem(k); } catch (_) { return null; } };

  const esc = t => String(t).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  let curSize = 0, curLabel = null;
  const applySize = (i, label) => {
    curSize = i; curLabel = label ?? null;
    btns.forEach((b, j) => b.setAttribute("aria-pressed", String(i === j)));
    for (const p of document.querySelectorAll("[data-prices]")) p.textContent = "$" + p.dataset.prices.split("|")[i];
    document.querySelectorAll(".plan").forEach((pl, j) => pl.classList.toggle("yours", label != null && PLAN_FOR_SIZE[i] === j));
    if (result) {
      result.hidden = false;
      result.innerHTML = label
        ? `<b>${esc(label)}</b> is priced as a <b>${SIZE_NAMES[i]}</b>. Prices below are updated for it.`
        : `Showing prices for a <b>${SIZE_NAMES[i]}</b>.`;
    }
    store("gl-size", i); store("gl-vehicle", label ?? null);
    updateSum();
  };
  btns.forEach((b, i) => b.addEventListener("click", () => applySize(i, null)));

  // build the searchable list
  const norm = s => s.toLowerCase().replace(/[\s.\-&']+/g, "");
  const VEH = [];
  if (typeof VEHICLE_GROUPS !== "undefined") {
    for (const [size, block] of Object.entries(VEHICLE_GROUPS)) {
      for (const line of block.split("\n")) {
        const [make, model, extra = ""] = line.split("|");
        if (!model) continue;
        const label = make === model ? make : `${make} ${model}`;
        const words = [make, model, MAKE_ALIASES[make] || "", ...extra.split(",")].join(" ");
        VEH.push({ label, size: +size, model: norm(model), flat: norm(words), hay: " " + words.toLowerCase().replace(/[.\-&']+/g, "") + " " + norm(words) });
      }
    }
  }
  const input = document.getElementById("vsearch");
  const list = document.getElementById("vlist");
  if (input && list && VEH.length) {
    let hits = [], active = -1;
    const search = q => {
      const toks = q.toLowerCase().replace(/\b(19|20)\d\d\b/g, " ").replace(/[.\-&']+/g, "").split(/[\s,]+/).filter(Boolean);
      if (!toks.length) return [];
      const scored = [];
      for (const v of VEH) {
        if (!toks.every(t => v.hay.includes(t))) continue;
        let s = 0;
        if (toks.length > 1 && v.flat.includes(toks.join(""))) s += 8;
        for (const t of toks) { if (v.model === t) s += 6; else if (v.model.startsWith(t)) s += 3; if (v.hay.includes(" " + t)) s += 1; }
        scored.push([s - v.label.length / 100, v]);
      }
      return scored.sort((a, b) => b[0] - a[0]).slice(0, 7).map(x => x[1]);
    };
    const close = () => { list.hidden = true; input.setAttribute("aria-expanded", "false"); input.removeAttribute("aria-activedescendant"); active = -1; };
    const render = () => {
      if (!input.value.trim()) { close(); return; }
      hits = search(input.value);
      list.innerHTML = hits.length
        ? hits.map((v, i) => `<li role="option" id="vopt${i}" aria-selected="${i === active}">${v.label}<span>${v.size === 9 ? "Quote" : SIZE_NAMES[v.size]}</span></li>`).join("")
        : `<li class="none">Not on our list yet. Pick the closest size below, or text us for a quote.</li>`;
      list.hidden = false; input.setAttribute("aria-expanded", "true");
      if (active >= 0) input.setAttribute("aria-activedescendant", "vopt" + active); else input.removeAttribute("aria-activedescendant");
    };
    const choose = v => {
      input.value = v.label; close();
      if (v.size === 9) {
        result.hidden = false;
        result.innerHTML = `<b>${v.label}</b>: large vans are quoted individually. Text us a few photos and we'll send you a price.`;
        document.querySelectorAll(".plan").forEach(pl => pl.classList.remove("yours"));
        return;
      }
      applySize(v.size, v.label);
    };
    input.addEventListener("input", () => { active = -1; render(); });
    input.addEventListener("keydown", ev => {
      if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
        if (list.hidden) render();
        if (!hits.length) return;
        ev.preventDefault();
        active = (active + (ev.key === "ArrowDown" ? 1 : -1) + hits.length) % hits.length;
        render();
      } else if (ev.key === "Enter") {
        if (!list.hidden && hits.length) { ev.preventDefault(); choose(hits[Math.max(active, 0)]); }
      } else if (ev.key === "Escape") close();
    });
    list.addEventListener("mousedown", ev => {
      const li = ev.target.closest("li[role=option]"); if (!li) return;
      ev.preventDefault(); choose(hits[+li.id.slice(4)]);
    });
    input.addEventListener("blur", () => setTimeout(close, 120));
    for (const a of document.querySelectorAll('a[href$="#packages"]:not(.nofocus)')) {
      a.addEventListener("click", () => setTimeout(() => input.focus({ preventScroll: true }), 450));
    }
  }

  // ---- membership frequency switch ----
  const freq = document.querySelector(".freq");
  if (freq) {
    const fb = [...freq.querySelectorAll("button")];
    fb.forEach((b, i) => b.addEventListener("click", () => {
      fb.forEach((x, j) => x.setAttribute("aria-pressed", String(i === j)));
      for (const [sel, attr] of [[".pn", "plan"], [".visits", "visits"], [".per", "per"]])
        for (const el of document.querySelectorAll(sel)) el.textContent = el.dataset[attr].split("|")[i];
    }));
  }

  // ---- package + add-on builder ----
  const cards = [...document.querySelectorAll(".pkg")];
  const adds = [...document.querySelectorAll(".add")];
  let curPkg = null;
  const money = n => "$" + n.toFixed(2).replace(/\.00$/, "");
  function updateSum() {
    const sumPkg = document.getElementById("sumPkg");
    if (!sumPkg) return;
    let total = 0; const lines = [];
    if (curPkg) {
      const card = cards.find(c => c.querySelector(".pick").dataset.pkg === curPkg);
      const base = parseFloat(card.querySelector("[data-prices]").dataset.prices.split("|")[curSize]);
      total += base; sumPkg.textContent = curPkg;
      lines.push([curPkg, base]);
    } else sumPkg.textContent = "No package chosen yet";
    for (const a of adds) {
      const no = a.dataset.no.split("|"), inc = a.dataset.inc.split("|");
      const box = a.querySelector("input"), state = a.querySelector(".astate");
      const blocked = curPkg && no.includes(curPkg), included = curPkg && inc.includes(curPkg);
      box.disabled = !curPkg || blocked || included;
      if (box.disabled) box.checked = false;
      a.classList.toggle("off", box.disabled);
      state.textContent = !curPkg ? "" : included ? "Already included in " + curPkg : blocked ? "Not available with " + curPkg : "";
      if (box.checked) { const pr = +a.dataset.price; total += pr; lines.push([a.querySelector("b").textContent, pr]); }
    }
    document.getElementById("sumVeh").textContent = (curLabel ? curLabel + " · " : "") + SIZE_NAMES[curSize] + " pricing";
    document.getElementById("sumLines").innerHTML = lines.slice(1).map(([n, pr]) => `<li><span>+ ${esc(n)}</span><span>${money(pr)}</span></li>`).join("");
    document.getElementById("sumTot").textContent = money(total);
    const book = document.getElementById("sumBook");
    book.classList.toggle("dim", !curPkg);
    const mb = document.querySelector(".mbar .book-link");
    if (mb) mb.textContent = curPkg ? `Book online · ${money(total)}` : "Book online now";
    const txt = document.getElementById("sumText");
    if (PHONE && txt) {
      const body = curPkg ? `Hi Glossline! I'd like a quote: ${lines.map(l => l[0]).join(" + ")} for my ${curLabel || SIZE_NAMES[curSize]}. Starting total ${money(total)}.` : "Hi Glossline! I'd like a quote.";
      txt.href = "sms:+1" + PHONE + "?&body=" + encodeURIComponent(body);
    }
  }
  for (const c of cards) {
    const b = c.querySelector(".pick");
    b.addEventListener("click", () => {
      curPkg = b.dataset.pkg;
      cards.forEach(x => { const on = x === c; x.classList.toggle("chosen", on); x.querySelector(".pick").setAttribute("aria-pressed", String(on));
        x.querySelector(".pick").textContent = on ? "✓ Chosen" : "Choose " + x.querySelector(".pick").dataset.pkg.replace(" Detail", ""); });
      updateSum();
      document.getElementById("addons").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    });
  }
  adds.forEach(a => a.querySelector("input").addEventListener("change", ev => {
    const g = a.dataset.group;
    if (g && ev.target.checked) adds.forEach(o => { if (o !== a && o.dataset.group === g) o.querySelector("input").checked = false; });
    updateSum();
  }));
  updateSum();

  // remember the customer's vehicle across pages
  const savedSize = recall("gl-size"), savedVeh = recall("gl-vehicle");
  if (btns.length && savedSize !== null && +savedSize >= 0 && +savedSize < 4) {
    applySize(+savedSize, savedVeh || null);
    if (savedVeh && input) input.value = savedVeh;
  }

  // before / after sliders
  for (const f of document.querySelectorAll(".ba-frame")) {
    const r = f.querySelector("input");
    const set = () => f.style.setProperty("--p", r.value + "%");
    r.addEventListener("input", set); set();
  }
})();

/* ---------- custom quote form + instant estimate ---------- */
(function () {
  const f = document.getElementById("qform");
  if (!f) return;
  const note = f.querySelector(".qnote");
  f.addEventListener("submit", () => { gcontact(); track("Lead", { content_name: "Custom quote" }); });
  if (/[?&]quote=sent/.test(location.search)) {
    note.textContent = "Thanks! Your quote request was sent. We'll get back to you shortly.";
    note.classList.add("ok");
  }
  const file = f.querySelector('input[type=file]');
  if (file) file.addEventListener("change", () => {
    if (file.files.length > 5) { note.textContent = "Please choose up to 5 photos."; file.value = ""; }
    else if ([...file.files].some(x => x.size > 8 * 1024 * 1024)) { note.textContent = "Each photo must be under 8 MB."; file.value = ""; }
    else note.textContent = "";
  });

  // ---- instant estimate ----
  let D; try { D = JSON.parse(f.dataset.est || ""); } catch (_) { return; }
  const box = f.querySelector("[data-qest]"), out = f.querySelector("[data-qestv]");
  const sizeSel = f.querySelector("[data-qsize]"), hint = f.querySelector("[data-qhint]");
  const veh = f.elements.vehicle, cnt = f.elements.vehicles, svc = f.elements.service, loc = f.elements.location;
  const chips = [...f.querySelectorAll(".qchip input")];
  const esc = t => String(t).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const money = n => "$" + (Math.round(n * 100) / 100).toLocaleString("en-US", { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 });
  const norm = t => " " + String(t).toLowerCase().replace(/[^a-z0-9]+/g, " ").trim() + " ";
  const HEAVY = ["stained", "hl-stains", "miracle", "vomit", "bedbugs", "sand", "pet-heavy"];

  // vehicle text -> size, using the same list as the price lookup
  const VL = [];
  if (typeof VEHICLE_GROUPS !== "undefined") {
    for (const [size, block] of Object.entries(VEHICLE_GROUPS)) for (const line of block.trim().split("\n")) {
      const [make, model, extra] = line.split("|");
      const keys = [model, ...(extra ? extra.split(",") : [])].map(k => norm(k)).filter(k => k.trim().length > 1);
      VL.push({ label: make + " " + model, size: +size, keys, make: norm(make) });
    }
  }
  function detect(text) {
    const t = norm(text);
    if (/ (semi|freightliner|peterbilt|kenworth|cascadia|volvo vnl|vnl|mack anthem|international lt|lonestar|w900|t680|579|389) /.test(t)) return { label: "Semi truck", size: 8 }; let best = null, bl = 0;
    for (const v of VL) for (const k of v.keys) {
      if (t.includes(k)) { const l = k.length + (t.includes(v.make) ? 50 : 0); if (l > bl) { bl = l; best = v; } }
    }
    return best;
  }
  let autoSize = true;
  sizeSel.addEventListener("change", () => { autoSize = false; hint.textContent = "Size picked by you."; calc(); });
  try { const s0 = localStorage.getItem("gl-size"); if (s0 != null && sizeSel.querySelector(`option[value="${s0}"]`)) sizeSel.value = s0; } catch (_) {}
  veh.addEventListener("input", () => {
    const m = detect(veh.value);
    if (m && autoSize) { sizeSel.value = String(m.size); hint.innerHTML = m.size === 8 ? `Priced as a <b>Semi truck</b> interior.` : `<b>${esc(m.label)}</b> is priced as a <b>${esc(sizeSel.selectedOptions[0].text)}</b>.`; }
    else if (!m && autoSize && veh.value.trim().length > 3) hint.textContent = "Not sure of the size? Pick the closest one.";
    calc();
  });

  function travel() {
    const t = norm(loc.value);
    for (const [town, zips] of Object.entries(D.towns)) {
      if (t.includes(norm(town)) || zips.some(z => t.includes(" " + z + " "))) return town;
    }
    return null;
  }
  // pet hair: only one of light/heavy
  chips.forEach(c => c.addEventListener("change", () => {
    const a = D.adds.find(x => x.id === c.dataset.id);
    if (c.checked && a && a.group) chips.forEach(o => { if (o !== c && D.adds.find(x => x.id === o.dataset.id)?.group === a.group) o.checked = false; });
    calc();
  }));
  [cnt, svc].forEach(el => el.addEventListener("change", calc));
  box.addEventListener("click", ev => { if (ev.target.closest("[data-qbook]")) { gconv(); track("Lead", { content_name: "Booking", content_category: "Instant quote" }); } });
  loc.addEventListener("input", calc);

  function calc() {
    const size = +sizeSel.value, n = cnt.value.startsWith("4") ? 4 : +cnt.value || 1, fleet = cnt.value.startsWith("4");
    const picked = chips.filter(c => c.checked).map(c => D.adds.find(a => a.id === c.dataset.id)).filter(Boolean);
    let service = svc.value, rec = false;
    if (/^Not sure/.test(service)) { rec = true; service = picked.some(a => HEAVY.includes(a.id)) ? "Supreme Detail" : "Deluxe Detail"; }
    const town = travel(), fee = town && n < 2 ? D.fee : 0;
    let html = "", summary = "";
    const foot = `<div class="qest-cta"><a class="btn ink" data-qbook href="${BOOK_URL}" target="_blank" rel="noopener">Book online now</a><span>or send it below with photos and we'll confirm.</span></div>`;

    if (size === 8) {
      html = `<p class="qest-k">Instant estimate</p><p class="qest-t">${money(D.semi * n)}</p>
        <p class="qest-s">Semi truck interior detail${n > 1 ? " for " + n + " trucks" : ""}: cab and sleeper, fridge and microwave inside and out, bunk, cabinets, floors and windows.</p>
        <p class="qest-alt"><a href="/semi-truck-interior/">See everything included &rarr;</a></p>`;
      summary = `Semi truck interior x${n} = ${money(D.semi * n)}`;
      box.innerHTML = html + `<p class="qest-n">Very heavy jobs may cost more. Send photos below and we'll confirm before we start.</p>`;
      out.value = summary; return;
    }
    if (size === 9) {
      html = `<p class="qest-k">Instant estimate</p><p class="qest-t qest-sm">Custom price</p><p class="qest-s">Large vans are priced one by one. Send the form with a few photos and we'll reply with an exact price, usually same day.</p>`;
      summary = "Large van: custom price";
    } else if (service === "Maintenance membership") {
      const m = D.plans[size];
      html = `<p class="qest-k">Instant estimate</p><p class="qest-t">${money(m * n)}<small>/month</small></p>
        <p class="qest-s">Membership for ${n > 1 ? n + " vehicles" : "a " + esc(D.sizes[size])}: 2 details a month, every 2 weeks.</p>
        <ul class="qest-l"><li><span>${money(m)}/month per vehicle</span><span></span></li><li><span>One-time sign-up fee</span><span>${money(D.signup)}</span></li>
        <li><span>Free 5-year ceramic coating + no sign-up fee</span><span>with 12 months</span></li><li><span>Add-ons</span><span>15% off</span></li></ul>`;
      summary = `Membership ${money(m * n)}/month (${n} x ${D.sizes[size]}), $${D.signup} sign-up unless 12-month`;
    } else if (service === "5-year ceramic coating") {
      html = `<p class="qest-k">Instant estimate</p><p class="qest-t qest-sm">Free with membership</p>
        <p class="qest-s">The 5-year ceramic coating is free when you join the every-2-weeks membership for 12 months. On its own, we price it after seeing photos of the paint.</p>
        <p class="qest-alt"><a href="#membership">See membership prices &rarr;</a></p>`;
      summary = "Ceramic coating: price after photos (free with 12-month membership)";
    } else {
      const base = D.pkgs[service][size];
      const blocked = picked.filter(a => a.no.includes(service)), ok = picked.filter(a => !a.no.includes(service));
      const per = base + ok.reduce((t, a) => t + a.price, 0);
      const total = per * n + fee;
      const lines = [[service + (rec ? " (our pick)" : ""), base], ...ok.map(a => ["+ " + a.name, a.price])];
      let li = lines.map(([t, v]) => `<li><span>${esc(t)}</span><span>${money(v)}</span></li>`).join("");
      if (n > 1) li += `<li><span>&times; ${n} vehicles${fleet ? " (4+)" : ""}</span><span>${money(per * n)}</span></li>`;
      if (town) li += `<li><span>Travel fee, ${esc(town)}</span><span>${fee ? money(fee) : "Waived (2+ cars)"}</span></li>`;
      if (blocked.length) li += `<li class="qest-x"><span>${esc(blocked.map(a => a.name).join(", "))}: not part of ${esc(service)}</span><span></span></li>`;
      const why = rec ? (service === "Supreme Detail" ? "Based on the extras you picked, the Supreme Detail (seat shampoo, clay bar, hand wax) is the right fit." : "Our most-booked detail, inside and out. Want it cheaper? The Essential Detail starts at " + money(D.pkgs["Essential Detail"][size]) + ".") : "";
      html = `<p class="qest-k">Instant estimate</p><p class="qest-t">${money(total)}</p>
        <p class="qest-s">${esc(service)} for ${n > 1 ? n + " vehicles" : "a " + esc(D.sizes[size])}${fleet ? ". Fleet discounts confirmed with your quote" : n > 1 ? ". Ask about our multi-car discount" : ""}.</p>
        ${why ? `<p class="qest-why">${esc(why)}</p>` : ""}<ul class="qest-l">${li}</ul>`;
      summary = `${service} x${n} (${D.sizes[size]})${ok.length ? " + " + ok.map(a => a.name).join(", ") : ""}${fee ? " + travel fee" : ""} = ${money(total)}${rec ? " [recommended]" : ""}`;
    }
    box.innerHTML = html + `<p class="qest-n">Final price confirmed on site before we start. Photos help us lock it in.</p>` + foot;
    out.value = summary;
  }
  calc();
})();

/* ---------- 10% off email signup ---------- */
(function () {
  const CODE = "GLOSS10";
  const EMAIL = "info@glosslinetx.com";
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };
  const showCode = (form) => {
    const msg = form.querySelector(".e10msg");
    form.querySelectorAll("input:not([type=hidden]),button").forEach(x => { if (!x.classList.contains("hp")) x.hidden = true; });
    msg.innerHTML = 'You’re in! Your code: <b class="e10code">' + CODE + '</b><span>Mention it when you book or add it to your booking notes for 10% off your first detail.</span>';
    msg.classList.add("ok");
  };
  document.querySelectorAll("form[data-e10]").forEach(form => {
    if (store.get("gl_e10") === "1") showCode(form);
    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const msg = form.querySelector(".e10msg");
      const btn = form.querySelector("button");
      btn.disabled = true; msg.textContent = "Sending…";
      try {
        const r = await fetch("https://formsubmit.co/ajax/" + EMAIL, { method: "POST", headers: { Accept: "application/json" }, body: new FormData(form) });
        if (!r.ok) throw new Error("bad");
        store.set("gl_e10", "1");
        track("CompleteRegistration", { content_name: "10% email offer" });
        document.querySelectorAll("form[data-e10]").forEach(showCode);
      } catch (e) {
        btn.disabled = false;
        msg.textContent = "Something went wrong. Please try again, or text us for your code.";
      }
    });
  });
  const pop = document.getElementById("e10pop");
  if (!pop || store.get("gl_e10") === "1" || store.get("gl_e10_closed")) return;
  const close = () => { pop.hidden = true; store.set("gl_e10_closed", "1"); };
  pop.querySelector(".e10x").addEventListener("click", close);
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !pop.hidden) close(); });
  let shown = false;
  const show = () => { if (shown) return; shown = true; pop.hidden = false; };
  setTimeout(show, 15000);
  window.addEventListener("scroll", () => {
    if (window.scrollY > document.body.scrollHeight * 0.35) show();
  }, { passive: true });
})();

/* ---------- review slideshow ---------- */
(function () {
  const sec = document.getElementById("testimonials");
  if (!sec) return;
  const track = sec.querySelector(".ttrack");
  const slides = [...track.children];
  const dots = [...sec.querySelectorAll(".tdot")];
  const step = () => slides[1] ? slides[1].offsetLeft - slides[0].offsetLeft : track.clientWidth;
  const idx = () => Math.round(track.scrollLeft / step());
  const maxIdx = () => Math.max(0, Math.round((track.scrollWidth - track.clientWidth) / step()));
  const go = (i) => { const m = maxIdx(); if (i > m) i = 0; if (i < 0) i = m; track.scrollTo({ left: i * step() }); };
  const sync = () => { const i = idx(); dots.forEach((d, k) => d.setAttribute("aria-current", k === i ? "true" : "false")); };
  sec.querySelector(".tnext").addEventListener("click", () => go(idx() + 1));
  sec.querySelector(".tprev").addEventListener("click", () => go(idx() - 1));
  dots.forEach((d, k) => d.addEventListener("click", () => go(Math.min(k, maxIdx()))));
  track.addEventListener("scroll", () => requestAnimationFrame(sync), { passive: true });
  sync();
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  let paused = false;
  ["mouseenter", "focusin", "touchstart"].forEach(ev => sec.addEventListener(ev, () => paused = true, { passive: true }));
  ["mouseleave", "focusout"].forEach(ev => sec.addEventListener(ev, () => paused = false));
  setInterval(() => { if (!paused && !document.hidden) go(idx() + 1); }, 6000);
})();

/* ---------- where visitors came from (shown in quote + signup emails) ---------- */
(function () {
  let src = null;
  try {
    const q = new URLSearchParams(location.search);
    const u = q.get("utm_source");
    if (u) src = u + (q.get("utm_medium") ? " / " + q.get("utm_medium") : "") + (q.get("utm_campaign") ? " / " + q.get("utm_campaign") : "");
    else if (document.referrer && !document.referrer.includes(location.hostname)) {
      const h = new URL(document.referrer).hostname.replace(/^www\./, "");
      src = /instagram/.test(h) ? "instagram" : /tiktok/.test(h) ? "tiktok" : /facebook|fb\./.test(h) ? "facebook" : /google/.test(h) ? "google" : /bing/.test(h) ? "bing" : /chatgpt|openai/.test(h) ? "chatgpt" : /perplexity/.test(h) ? "perplexity" : h;
    }
    if (src) localStorage.setItem("gl_src", src); else src = localStorage.getItem("gl_src");
  } catch (e) {}
  document.querySelectorAll("input[data-src]").forEach(i => { i.value = src || "direct / unknown"; });
})();

/* ---------- nav menu: close on outside click, link click or Escape ---------- */
(function () {
  const m = document.querySelector("nav details.menu");
  if (!m) return;
  document.addEventListener("click", ev => { if (m.open && !m.contains(ev.target)) m.open = false; });
  m.addEventListener("click", ev => { if (ev.target.closest(".mpanel a")) m.open = false; });
  document.addEventListener("keydown", ev => { if (ev.key === "Escape" && m.open) { m.open = false; m.querySelector("summary").focus(); } });
})();
/* gift card purchase clicks */
for (const a of document.querySelectorAll('a[href*="T8lMlb1LsTJZRPt7BKAV"]')) a.addEventListener("click", () => track("InitiateCheckout", { content_name: "Gift card" }));

for (const a of document.querySelectorAll('a[href^="mailto:"]')) a.addEventListener("click", () => gcontact());
