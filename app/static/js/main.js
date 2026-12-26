(function () {
  "use strict";

  var toggle = document.getElementById("nav-toggle");
  var drawer = document.getElementById("nav-drawer");
  var closeBtn = document.getElementById("nav-close");

  if (toggle && drawer) {
    var hasNativeModal = typeof drawer.showModal === "function";

    var openDrawer = function () {
      if (drawer.open) {
        return;
      }
      if (hasNativeModal) {
        drawer.showModal();
      } else {
        drawer.setAttribute("open", "");
      }
      toggle.setAttribute("aria-expanded", "true");
    };

    var closeDrawer = function () {
      if (!drawer.open && !drawer.hasAttribute("open")) {
        return;
      }
      if (hasNativeModal && drawer.open) {
        drawer.close();
      } else {
        drawer.removeAttribute("open");
        toggle.setAttribute("aria-expanded", "false");
      }
    };

    toggle.addEventListener("click", openDrawer);

    if (closeBtn) {
      closeBtn.addEventListener("click", closeDrawer);
    }

    drawer.addEventListener("close", function () {
      toggle.setAttribute("aria-expanded", "false");
    });

    drawer.addEventListener("click", function (event) {
      if (event.target && event.target.closest("a")) {
        closeDrawer();
      }
    });

    // Fallback light-dismiss for browsers without <dialog closedby="any">
    if (!("closedBy" in HTMLDialogElement.prototype)) {
      var pressedOutside = false;
      var isOutside = function (event) {
        var rect = drawer.getBoundingClientRect();
        return (
          event.clientX < rect.left ||
          event.clientX > rect.right ||
          event.clientY < rect.top ||
          event.clientY > rect.bottom
        );
      };

      drawer.addEventListener("pointerdown", function (event) {
        pressedOutside = isOutside(event);
      });

      drawer.addEventListener("pointerup", function (event) {
        if (pressedOutside && isOutside(event)) {
          closeDrawer();
        }
        pressedOutside = false;
      });
    }

    var desktopMq = window.matchMedia("(min-width: 821px)");
    var handleResize = function (event) {
      if (event.matches && drawer.open) {
        closeDrawer();
      }
    };
    if (desktopMq.addEventListener) {
      desktopMq.addEventListener("change", handleResize);
    } else if (desktopMq.addListener) {
      desktopMq.addListener(handleResize);
    }
  }

  var contactForm = document.querySelector(".contact-form");
  if (contactForm) {
    var firstInvalid = contactForm.querySelector('[aria-invalid="true"]');
    if (firstInvalid && typeof firstInvalid.focus === "function") {
      firstInvalid.focus();
    }

    var submitBtn = contactForm.querySelector('button[type="submit"], input[type="submit"]');
    contactForm.addEventListener("submit", function (event) {
      if (contactForm.dataset.submitting === "true") {
        event.preventDefault();
        return;
      }
      contactForm.dataset.submitting = "true";
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.setAttribute("aria-busy", "true");
      }
    });

    window.addEventListener("pageshow", function (event) {
      if (event.persisted) {
        delete contactForm.dataset.submitting;
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.removeAttribute("aria-busy");
        }
      }
    });
  }

  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var reveal = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
  if (reduced || !("IntersectionObserver" in window) || !reveal.length) {
    return;
  }

  var show = function (el) {
    el.classList.add("is-visible");
  };

  var io = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          show(entry.target);
          io.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.01, rootMargin: "0px 0px -16px 0px" }
  );

  var vh = window.innerHeight || document.documentElement.clientHeight;
  reveal.forEach(function (el) {
    if (el.getBoundingClientRect().top > vh * 0.98) {
      el.classList.add("reveal--pending");
      io.observe(el);
    }
  });

  // Safeguard: never leave tall/scrolled-past sections invisible on mobile viewports.
  var sweepVisible = function () {
    var curVh = window.innerHeight || document.documentElement.clientHeight;
    reveal.forEach(function (el) {
      if (el.classList.contains("reveal--pending") && !el.classList.contains("is-visible")) {
        var rect = el.getBoundingClientRect();
        if (rect.top < curVh * 1.05 || rect.bottom < 0) {
          show(el);
          io.unobserve(el);
        }
      }
    });
  };

  window.addEventListener("scroll", sweepVisible, { passive: true });
  window.addEventListener("resize", sweepVisible, { passive: true });
})();
