(function () {
  "use strict";

  var toggle = document.getElementById("nav-toggle");
  var menu = document.getElementById("nav-menu");
  if (toggle && menu) {
    toggle.addEventListener("click", function () {
      var open = menu.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var reveal = document.querySelectorAll(".reveal");
  if (reduced || !("IntersectionObserver" in window)) {
    return;
  }

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });

  var vh = window.innerHeight || document.documentElement.clientHeight;
  reveal.forEach(function (el) {
    if (el.getBoundingClientRect().top > vh * 0.95) {
      el.classList.add("reveal--pending");
      io.observe(el);
    }
  });
})();
