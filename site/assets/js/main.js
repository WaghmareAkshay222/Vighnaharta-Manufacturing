(function () {
  "use strict";

  // Sticky header shadow
  var header = document.querySelector(".site-header");
  function onScroll() { if (header) header.classList.toggle("is-scrolled", window.scrollY > 8); }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // Mobile nav
  var toggle = document.querySelector(".nav-toggle");
  var menu = document.getElementById("nav-menu");
  if (toggle && menu) {
    toggle.addEventListener("click", function () {
      var open = menu.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
      document.body.style.overflow = open ? "hidden" : "";
    });
    menu.addEventListener("click", function (e) {
      if (e.target.closest("a")) {
        menu.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
      }
    });
  }

  // Reveal on scroll
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-visible"); io.unobserve(en.target); }
      });
    }, { threshold: 0.12 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("is-visible"); });
  }

  // Pre-select product from ?product= on contact page
  var params = new URLSearchParams(window.location.search);
  var productSelect = document.getElementById("product");
  if (productSelect && params.get("product")) {
    Array.prototype.forEach.call(productSelect.options, function (o) {
      if (o.value === params.get("product")) o.selected = true;
    });
  }

  // Enquiry form validation + submission
  var form = document.getElementById("enquiry-form");
  if (!form) return;
  var status = document.getElementById("form-status");

  function validateField(field) {
    var input = field.querySelector("input, select, textarea");
    if (!input) return true;
    var ok = input.checkValidity();
    field.classList.toggle("has-error", !ok);
    input.setAttribute("aria-invalid", String(!ok));
    return ok;
  }

  form.querySelectorAll(".field").forEach(function (field) {
    var input = field.querySelector("input, select, textarea");
    if (input) input.addEventListener("blur", function () { validateField(field); });
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    status.className = "form-status";
    var allOk = true, firstBad = null;
    form.querySelectorAll(".field").forEach(function (field) {
      if (!validateField(field)) { allOk = false; if (!firstBad) firstBad = field.querySelector("input, select, textarea"); }
    });
    if (!allOk) { firstBad.focus(); return; }
    if (form.querySelector(".hp input").value) return; // spam honeypot

    var action = form.getAttribute("action");
    if (!action || action.indexOf("YOUR_FORM_ID") !== -1) {
      status.textContent = "The form is not connected yet. Please add your Formspree form ID in contact.html (see README).";
      status.className = "form-status err";
      return;
    }

    var btn = form.querySelector("button[type=submit]");
    btn.disabled = true; btn.textContent = "Sending…";
    fetch(action, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } })
      .then(function (r) {
        if (!r.ok) throw new Error();
        form.reset();
        status.textContent = "Thank you! Your enquiry has been received. Our team will get back to you shortly.";
        status.className = "form-status ok";
      })
      .catch(function () {
        status.textContent = "Sorry, something went wrong. Please try again or email us directly.";
        status.className = "form-status err";
      })
      .finally(function () { btn.disabled = false; btn.textContent = "Submit Enquiry"; });
  });
})();
