(function () {
  var GA_ID = "G-M0887ND9Y7";
  var CF_BEACON_TOKEN = "e0cf4575e48d4e3cbcd5c49ff82c1003";
  var CONSENT_KEY = "vr-consent";
  var LEGACY_KEY = "vr-cookie";

  var toggle = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  function readConsent() {
    try {
      return localStorage.getItem(CONSENT_KEY);
    } catch (e) {
      return null;
    }
  }

  function writeConsent(value) {
    try {
      localStorage.setItem(CONSENT_KEY, value);
      localStorage.removeItem(LEGACY_KEY);
    } catch (e) {}
  }

  function clearConsent() {
    try {
      localStorage.removeItem(CONSENT_KEY);
      localStorage.removeItem(LEGACY_KEY);
    } catch (e) {}
  }

  function hasGpc() {
    try {
      return navigator.globalPrivacyControl === true;
    } catch (e) {
      return false;
    }
  }

  function cleanPageLocation() {
    try {
      return location.origin + location.pathname;
    } catch (e) {
      return undefined;
    }
  }

  function ensureGtagStub() {
    window.dataLayer = window.dataLayer || [];
    if (typeof window.gtag !== "function") {
      window.gtag = function () {
        window.dataLayer.push(arguments);
      };
    }
  }

  function stripLocationForAnalytics() {
    // GA4 reads window.location for dl unless the address bar itself is clean.
    // Replace the visible URL with origin+path only before loading gtag; keep hash anchors.
    try {
      var clean = cleanPageLocation();
      var hash = location.hash && location.hash.indexOf("?") === -1 ? location.hash : "";
      if (location.href !== clean + hash) {
        history.replaceState(history.state, document.title, clean + hash);
      }
      return clean;
    } catch (e) {
      return cleanPageLocation();
    }
  }

  function loadGa() {
    if (window.__vrGaLoaded) return;
    window.__vrGaLoaded = true;
    ensureGtagStub();
    var pageLocation = stripLocationForAnalytics();
    var pagePath = location.pathname || "/";
    var pageReferrer = document.referrer ? document.referrer.split("?")[0].split("#")[0] : "";
    window.gtag("consent", "update", {
      ad_storage: "denied",
      analytics_storage: "granted",
      ad_user_data: "denied",
      ad_personalization: "denied"
    });
    window.gtag("js", new Date());
    window.gtag("config", GA_ID, {
      anonymize_ip: true,
      page_location: pageLocation,
      page_path: pagePath,
      page_referrer: pageReferrer || undefined
    });
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(s);
  }

  function loadCloudflareBeacon() {
    if (window.__vrCfLoaded) return;
    window.__vrCfLoaded = true;
    var s = document.createElement("script");
    s.type = "module";
    s.src = "https://static.cloudflareinsights.com/beacon.min.js";
    s.setAttribute("data-cf-beacon", JSON.stringify({ token: CF_BEACON_TOKEN }));
    document.body.appendChild(s);
  }

  function enableAnalytics() {
    loadGa();
    loadCloudflareBeacon();
  }

  function disableAnalytics() {
    // Scripts are never loaded until Accept. Withdrawal does not unload already-fetched
    // scripts in this session; a full reload after Reject keeps them unloaded.
    window.__vrGaLoaded = false;
    window.__vrCfLoaded = false;
  }

  var banner = document.getElementById("cookie-banner");
  var acceptBtn = document.getElementById("cookie-accept");
  var rejectBtn = document.getElementById("cookie-reject");

  function showBanner() {
    if (!banner) return;
    banner.hidden = false;
  }

  function hideBanner() {
    if (!banner) return;
    banner.hidden = true;
  }

  function applyConsent(value, opts) {
    opts = opts || {};
    if (value === "accepted") {
      writeConsent("accepted");
      enableAnalytics();
      hideBanner();
      return;
    }
    if (value === "rejected") {
      writeConsent("rejected");
      disableAnalytics();
      hideBanner();
      if (opts.reloadIfLoaded && (document.querySelector('script[src*="googletagmanager.com/gtag/js"]') || document.querySelector('script[src*="cloudflareinsights.com/beacon"]'))) {
        location.reload();
      }
      return;
    }
    disableAnalytics();
    showBanner();
  }

  // Fresh visitors and anyone with the legacy "necessary" flag must choose again.
  try {
    if (localStorage.getItem(LEGACY_KEY) && !localStorage.getItem(CONSENT_KEY)) {
      localStorage.removeItem(LEGACY_KEY);
    }
  } catch (e) {}

  // Consent Mode defaults stay denied until Accept; gtag.js is not fetched before Accept.
  ensureGtagStub();
  window.gtag("consent", "default", {
    ad_storage: "denied",
    analytics_storage: "denied",
    ad_user_data: "denied",
    ad_personalization: "denied",
    wait_for_update: 500
  });

  var initial = readConsent();
  if (hasGpc()) {
    applyConsent("rejected");
  } else if (initial === "accepted" || initial === "rejected") {
    applyConsent(initial);
  } else {
    applyConsent(null);
  }

  if (acceptBtn) {
    acceptBtn.addEventListener("click", function () {
      applyConsent("accepted");
    });
  }
  if (rejectBtn) {
    rejectBtn.addEventListener("click", function () {
      applyConsent("rejected", { reloadIfLoaded: true });
    });
  }

  document.querySelectorAll("[data-cookie-settings]").forEach(function (el) {
    el.addEventListener("click", function (ev) {
      ev.preventDefault();
      clearConsent();
      disableAnalytics();
      showBanner();
      if (banner && typeof banner.focus === "function") {
        try {
          banner.setAttribute("tabindex", "-1");
          banner.focus();
        } catch (e) {}
      }
    });
  });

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
      try {
        sent.scrollIntoView({ block: "center" });
      } catch (e) {}
    }
  }
})();
