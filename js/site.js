(function () {
  "use strict";

  var CONSENT_KEY = "vr-analytics-consent";
  var GA_ID = "G-M0887ND9Y7";
  var CF_TOKEN = "e0cf4575e48d4e3cbcd5c49ff82c1003";

  function qs(sel, root) {
    return (root || document).querySelector(sel);
  }

  function qsa(sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  }

  /* Mobile nav */
  var toggle = qs(".nav-toggle");
  var nav = qs(".site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  /* Consent-gated analytics: nothing loads before Accept */
  var banner = qs("#consent-banner");
  var consent = null;
  try {
    consent = localStorage.getItem(CONSENT_KEY);
  } catch (e) {}

  function loadGA() {
    if (window.__vrGaLoaded) return;
    window.__vrGaLoaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {
      window.dataLayer.push(arguments);
    };
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    s.setAttribute("data-vr-analytics", "ga4");
    document.head.appendChild(s);
    window.gtag("js", new Date());
    window.gtag("config", GA_ID, { anonymize_ip: true });
  }

  function loadCFBeacon() {
    if (window.__vrCfLoaded) return;
    window.__vrCfLoaded = true;
    var s = document.createElement("script");
    s.type = "module";
    s.src = "https://static.cloudflareinsights.com/beacon.min.js";
    s.setAttribute("data-cf-beacon", JSON.stringify({ token: CF_TOKEN }));
    s.setAttribute("data-vr-analytics", "cf");
    document.body.appendChild(s);
  }

  function enableAnalytics() {
    loadGA();
    loadCFBeacon();
  }

  function hideBanner() {
    if (banner) banner.hidden = true;
  }

  if (consent === "accepted") {
    enableAnalytics();
    hideBanner();
  } else if (consent === "rejected") {
    hideBanner();
  } else if (banner) {
    banner.hidden = false;
  }

  var accept = qs("#consent-accept");
  var reject = qs("#consent-reject");
  if (accept) {
    accept.addEventListener("click", function () {
      try {
        localStorage.setItem(CONSENT_KEY, "accepted");
      } catch (e) {}
      enableAnalytics();
      hideBanner();
    });
  }
  if (reject) {
    reject.addEventListener("click", function () {
      try {
        localStorage.setItem(CONSENT_KEY, "rejected");
      } catch (e) {}
      hideBanner();
    });
  }

  /* Contact form sent notice */
  if (/[?&]sent=1(?:&|$)/.test(location.search)) {
    var sent = qs("#contact-sent");
    if (sent) {
      sent.hidden = false;
      try {
        sent.scrollIntoView({ block: "center" });
      } catch (e) {}
    }
  }

  /* Peak color estimator — transparent heuristic, typical estimate only */
  var peakForm = qs("#peak-estimator-form");
  if (peakForm) {
    var params = new URLSearchParams(location.search);
    var pre = params.get("state");
    var stateSelInit = qs("#peak-state");
    if (pre && stateSelInit) {
      stateSelInit.value = pre;
      var latInput = qs("#peak-latitude");
      var opt0 = stateSelInit.options[stateSelInit.selectedIndex];
      if (latInput && opt0) latInput.value = opt0.getAttribute("data-lat") || latInput.value;
    }
    if (stateSelInit) {
      stateSelInit.addEventListener("change", function () {
        var latInput = qs("#peak-latitude");
        var opt = stateSelInit.options[stateSelInit.selectedIndex];
        if (latInput && opt) latInput.value = opt.getAttribute("data-lat") || latInput.value;
      });
    }
    peakForm.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var stateSel = qs("#peak-state");
      var elev = parseFloat(qs("#peak-elevation").value);
      var lat = parseFloat(qs("#peak-latitude").value);
      var out = qs("#peak-result");
      if (!stateSel || !out || isNaN(elev) || isNaN(lat)) return;

      var opt = stateSel.options[stateSel.selectedIndex];
      var baseStart = parseInt(opt.getAttribute("data-base-start") || "270", 10); // day of year
      var baseEnd = parseInt(opt.getAttribute("data-base-end") || "290", 10);
      var stateLat = parseFloat(opt.getAttribute("data-lat") || "40");

      // Published heuristic (Viewing Ready v1):
      // - Higher latitude → earlier peak (~1.1 days per degree north of state center)
      // - Higher elevation → earlier peak (~1 day per 250 ft above 500 ft)
      // - Caps apply; result is a typical window, not a forecast.
      var latShift = (lat - stateLat) * 1.1;
      var elevShift = Math.max(0, elev - 500) / 250;
      var start = Math.round(baseStart - latShift - elevShift);
      var end = Math.round(baseEnd - latShift - elevShift * 0.9);
      if (end < start + 5) end = start + 5;

      function doyToLabel(doy) {
        var d = new Date(2024, 0);
        d.setDate(doy);
        return d.toLocaleDateString("en-US", { month: "long", day: "numeric" });
      }

      out.hidden = false;
      out.innerHTML =
        "<p><strong>Rough typical peak window:</strong> " +
        doyToLabel(start) +
        " – " +
        doyToLabel(end) +
        ".</p>" +
        "<p>This is a transparent heuristic based on state baseline timing, latitude, and elevation — not a live forecast. Conditions vary year to year; check official park or state updates before you travel.</p>" +
        "<p class=\"caption\">Method: start from a state baseline day-of-year window, shift earlier by ~1.1 days per degree north of the state center and ~1 day per 250 ft above 500 ft elevation.</p>";
    });
  }

  /* Bloom season finder */
  var bloomForm = qs("#bloom-finder-form");
  if (bloomForm) {
    bloomForm.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var month = qs("#bloom-month").value;
      var state = qs("#bloom-state").value;
      var out = qs("#bloom-result");
      var dataEl = qs("#bloom-data");
      if (!out || !dataEl) return;
      var data;
      try {
        data = JSON.parse(dataEl.textContent);
      } catch (e) {
        return;
      }
      var hits = (data || []).filter(function (row) {
        return row.state === state && row.months.indexOf(Number(month)) !== -1;
      });
      out.hidden = false;
      if (!hits.length) {
        out.innerHTML =
          "<p>No standout wildflower seasons are listed for that state and month in our typical calendar. Try an adjacent month, or browse the <a href=\"/wildflowers/\">wildflower guides</a>.</p>" +
          "<p>Typical ranges only — conditions vary year to year; check official park or state updates.</p>";
        return;
      }
      out.innerHTML =
        "<p><strong>Typically of interest:</strong></p><ul>" +
        hits
          .map(function (h) {
            return (
              "<li><a href=\"" +
              h.url +
              "\">" +
              h.title +
              "</a> — " +
              h.blurb +
              "</li>"
            );
          })
          .join("") +
        "</ul><p>Rough typical estimates, not forecasts. Conditions vary year to year; check official park or state updates.</p>";
    });
  }
})();
