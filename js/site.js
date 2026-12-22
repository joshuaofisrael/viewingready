(function () {
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  var banner = document.getElementById("cookie-banner");
  if (banner) {
    try {
      if (localStorage.getItem("vr-cookie") === "necessary") {
        banner.hidden = true;
      }
    } catch (e) {}
    var ok = document.getElementById("cookie-ok");
    if (ok) {
      ok.addEventListener("click", function () {
        try {
          localStorage.setItem("vr-cookie", "necessary");
        } catch (e) {}
        banner.hidden = true;
      });
    }
  }

  document.querySelectorAll("form[data-disabled-launch]").forEach(function (form) {
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var note = form.querySelector(".form-disabled");
      if (note) note.classList.add("show");
    });
  });

  if (/[?&]sent=1(?:&|$)/.test(location.search)) {
    var sent = document.getElementById("contact-sent");
    if (sent) {
      sent.hidden = false;
      try { sent.scrollIntoView({ block: "center" }); } catch (e) {}
    }
  }
})();
