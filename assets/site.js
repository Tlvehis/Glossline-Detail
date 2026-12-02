/* ===== Edit these three lines ===== */
const BOOK_URL = "https://www.carplaydetail.com"; // swap for the Glossline / Urable booking link
const PHONE = "";        // e.g. "8325551234" (digits only). Call and Text buttons stay hidden until this is filled in.
const INSTAGRAM = "carplayhtx"; // handle without the @
/* ================================== */

(() => {
  for (const a of document.querySelectorAll(".book-link")) {
    a.href = BOOK_URL; a.target = "_blank"; a.rel = "noopener";
  }
  if (PHONE) {
    const pretty = PHONE.replace(/^(\d{3})(\d{3})(\d{4})$/, "($1) $2-$3");
    for (const el of document.querySelectorAll("[data-phone]")) {
      el.href = (el.dataset.phone === "sms" ? "sms:+1" : "tel:+1") + PHONE;
      const t = el.querySelector(".num"); if (t) t.textContent = pretty;
      el.classList.add("on");
    }
  }
  for (const a of document.querySelectorAll("[data-ig]")) {
    a.href = "https://www.instagram.com/" + INSTAGRAM + "/";
    a.textContent = "Instagram @" + INSTAGRAM;
  }
  const yr = document.getElementById("yr"); if (yr) yr.textContent = new Date().getFullYear();

  // vehicle size picker: swaps every price on the page
  const picker = document.querySelector(".sizes");
  if (picker) {
    const btns = [...picker.querySelectorAll("button")];
    const pick = i => {
      btns.forEach((b, j) => b.setAttribute("aria-pressed", String(i === j)));
      for (const p of document.querySelectorAll("[data-prices]")) {
        p.textContent = "$" + p.dataset.prices.split("|")[i];
      }
    };
    btns.forEach((b, i) => b.addEventListener("click", () => pick(i)));
  }

  // before / after sliders
  for (const f of document.querySelectorAll(".ba-frame")) {
    const r = f.querySelector("input");
    const set = () => f.style.setProperty("--p", r.value + "%");
    r.addEventListener("input", set); set();
  }
})();
