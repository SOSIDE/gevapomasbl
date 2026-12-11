// GEVAPOM ASBL — interactions du site (menu mobile, apparitions, compteurs, formulaire de contact).
(function () {
  "use strict";

  // Menu mobile
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) { nav.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); }
    });
  }

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Compteurs des chiffres cles
  function count(el) {
    var target = parseFloat(el.getAttribute("data-count"));
    var sep = function (n) { return Math.round(n).toLocaleString("fr-FR"); };
    if (reduce) { el.textContent = sep(target); return; }
    var start = null, dur = 1400;
    function step(t) {
      if (!start) start = t;
      var p = Math.min((t - start) / dur, 1);
      el.textContent = sep(target * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  // Apparition progressive au defilement
  var items = document.querySelectorAll(".reveal, [data-count]");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        if (en.target.hasAttribute("data-count")) count(en.target);
        else en.target.classList.add("in");
        io.unobserve(en.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.12 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) {
      if (el.hasAttribute("data-count")) count(el); else el.classList.add("in");
    });
  }

  // Formulaire de contact : ouvre la messagerie de l'internaute avec le message pre-rempli
  var form = document.querySelector("form.contact");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var d = new FormData(form);
      var subject = "[Site web] " + d.get("objet") + " — " + d.get("nom");
      var body = d.get("message") + "\n\n" + d.get("nom") + "\n" + d.get("email") + (d.get("organisation") ? "\n" + d.get("organisation") : "");
      window.location.href = "mailto:gevapomeasbl@gmail.com?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    });
  }

  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();
