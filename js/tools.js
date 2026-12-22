(function () {
  function gbp(n) {
    return "£" + Math.round(n).toLocaleString("en-GB");
  }

  var calc = document.getElementById("furnish-calc");
  if (calc) {
    var packs = {
      studio: {
        budget: { beds: 420, living: 380, dining: 140, storage: 180, textiles: 220, kitchen: 160, lighting: 90, delivery: 180 },
        mid: { beds: 780, living: 720, dining: 260, storage: 320, textiles: 380, kitchen: 280, lighting: 160, delivery: 260 },
        higher: { beds: 1400, living: 1450, dining: 520, storage: 620, textiles: 720, kitchen: 480, lighting: 280, delivery: 380 }
      },
      "1bed": {
        budget: { beds: 520, living: 520, dining: 220, storage: 260, textiles: 280, kitchen: 220, lighting: 120, delivery: 220 },
        mid: { beds: 980, living: 980, dining: 420, storage: 480, textiles: 520, kitchen: 380, lighting: 220, delivery: 320 },
        higher: { beds: 1800, living: 1900, dining: 780, storage: 900, textiles: 980, kitchen: 680, lighting: 380, delivery: 460 }
      },
      "2bed": {
        budget: { beds: 980, living: 620, dining: 280, storage: 420, textiles: 380, kitchen: 280, lighting: 160, delivery: 280 },
        mid: { beds: 1780, living: 1180, dining: 520, storage: 780, textiles: 680, kitchen: 480, lighting: 280, delivery: 400 },
        higher: { beds: 3200, living: 2300, dining: 980, storage: 1450, textiles: 1280, kitchen: 860, lighting: 480, delivery: 560 }
      },
      "3bed": {
        budget: { beds: 1420, living: 780, dining: 380, storage: 620, textiles: 480, kitchen: 340, lighting: 200, delivery: 340 },
        mid: { beds: 2580, living: 1480, dining: 720, storage: 1120, textiles: 860, kitchen: 580, lighting: 340, delivery: 480 },
        higher: { beds: 4600, living: 2800, dining: 1280, storage: 1980, textiles: 1580, kitchen: 980, lighting: 560, delivery: 680 }
      },
      hmo4: {
        budget: { beds: 1680, living: 420, dining: 180, storage: 720, textiles: 420, kitchen: 520, lighting: 220, delivery: 360 },
        mid: { beds: 2920, living: 780, dining: 320, storage: 1180, textiles: 720, kitchen: 860, lighting: 360, delivery: 500 },
        higher: { beds: 4800, living: 1400, dining: 560, storage: 1880, textiles: 1180, kitchen: 1280, lighting: 520, delivery: 680 }
      },
      hmo6: {
        budget: { beds: 2480, living: 520, dining: 220, storage: 1040, textiles: 560, kitchen: 680, lighting: 280, delivery: 440 },
        mid: { beds: 4280, living: 920, dining: 380, storage: 1680, textiles: 920, kitchen: 1080, lighting: 440, delivery: 620 },
        higher: { beds: 6900, living: 1680, dining: 680, storage: 2620, textiles: 1480, kitchen: 1580, lighting: 640, delivery: 820 }
      }
    };
    var regionFactor = { north: 0.94, midlands: 1, southeast: 1.08, london: 1.18 };
    var labels = {
      beds: "Beds, mattresses and bedroom furniture",
      living: "Living-room seating and tables",
      dining: "Dining table and chairs",
      storage: "Wardrobes, chests and desks",
      textiles: "Curtains, bedding, rugs and lamps",
      kitchen: "Kitchen and household starter kit",
      lighting: "Extra lighting for darker rooms",
      delivery: "Delivery, assembly and packaging removal"
    };

    function renderCalc() {
      var size = calc.querySelector("[name=size]").value;
      var tier = calc.querySelector("[name=tier]").value;
      var region = calc.querySelector("[name=region]").value;
      var whiteGoods = calc.querySelector("[name=whitegoods]").checked;
      var pack = packs[size][tier];
      var factor = regionFactor[region];
      var rows = [];
      var total = 0;
      Object.keys(labels).forEach(function (key) {
        var value = pack[key] * factor;
        total += value;
        rows.push("<tr><th>" + labels[key] + "</th><td class=\"num\">" + gbp(value) + "</td></tr>");
      });
      if (whiteGoods) {
        var wg = (size === "hmo6" ? 1680 : size === "hmo4" ? 1420 : size === "3bed" ? 1280 : size === "2bed" ? 1120 : 980) * factor;
        total += wg;
        rows.push("<tr><th>White goods if the property has none</th><td class=\"num\">" + gbp(wg) + "</td></tr>");
      }
      var contingency = total * 0.08;
      total += contingency;
      rows.push("<tr><th>Contingency (8%)</th><td class=\"num\">" + gbp(contingency) + "</td></tr>");
      var monthlyReplace = total * 0.1 / 12;
      document.getElementById("calc-output").innerHTML =
        "<h3>Planning total: " + gbp(total) + "</h3>" +
        "<p>This is a budgeting range for a UK let, not a quote. London and the South East usually cost more to deliver and assemble. HMOs need a lockable bedroom set for each occupier, plus shared kitchen kit that can survive heavy use.</p>" +
        "<div class=\"table-wrap\"><table><thead><tr><th>Item group</th><th>Estimate</th></tr></thead><tbody>" +
        rows.join("") +
        "</tbody></table></div>" +
        "<p>A simple replacement allowance is about 10% of the furniture spend each year, or roughly " + gbp(monthlyReplace) + " a month. Use the <a href=\"/guides/furnished-vs-unfurnished-yield\">furnished versus unfurnished yield guide</a> before you assume a rent premium will repay this spend.</p>";
    }

    calc.addEventListener("input", renderCalc);
    calc.addEventListener("change", renderCalc);
    renderCalc();
  }

  var checklist = document.getElementById("viewing-checklist");
  if (checklist) {
    var storageKey = "vr-viewing-checklist";
    var boxes = Array.prototype.slice.call(checklist.querySelectorAll("input[type=checkbox]"));
    var saved = {};
    try { saved = JSON.parse(localStorage.getItem(storageKey) || "{}"); } catch (e) { saved = {}; }

    function updateProgress() {
      var done = boxes.filter(function (box) { return box.checked; }).length;
      var pct = boxes.length ? Math.round((done / boxes.length) * 100) : 0;
      var label = document.getElementById("checklist-progress-label");
      var bar = document.getElementById("checklist-progress-bar");
      if (label) label.textContent = done + " of " + boxes.length + " checks done (" + pct + "%). Saved on this device only.";
      if (bar) bar.style.width = pct + "%";
      var state = {};
      boxes.forEach(function (box) { state[box.id] = box.checked; });
      try { localStorage.setItem(storageKey, JSON.stringify(state)); } catch (e) {}
    }

    boxes.forEach(function (box) {
      if (saved[box.id]) box.checked = true;
      box.addEventListener("change", updateProgress);
    });
    var reset = document.getElementById("checklist-reset");
    if (reset) {
      reset.addEventListener("click", function () {
        boxes.forEach(function (box) { box.checked = false; });
        updateProgress();
      });
    }
    updateProgress();
  }
})();
