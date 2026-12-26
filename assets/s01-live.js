/* What did we know that morning? One patient from the drill (P-0239). run() is pure, so node can test it. */
(function (root) {
  var VISITS = [["V-1537", "2026-02-09", "2026-02-23", "23 February"], ["V-2117", "2026-02-26", "2026-03-12", "12 March"], ["V-2426", "2026-03-16", "2026-03-23", "23 March"], ["V-3573", "2026-04-29", "2026-04-30", "30 April"]];
  var EVENTS = [
    ["V-1537", "moved", "2026-02-17 14:01", "2026-02-17 14:01", "Moved the first visit"],
    ["V-1537", "missed", "2026-02-23 16:30", "2026-03-02 10:54", "Did not come, 23 Feb"],
    ["V-1537", "letter", "2026-03-05 10:54", "2026-03-05 10:54", "Letter about 23 Feb"],
    ["V-2117", "missed", "2026-03-12 16:00", "2026-04-01 10:36", "Did not come, 12 Mar"],
    ["V-2117", "letter", "2026-04-02 10:36", "2026-04-02 10:36", "Letter about 12 Mar"]
  ];
  var RULES = [["export", "It is in the export"], ["happened", "It had happened"], ["recorded", "It was typed in"]];
  function run(c) {
    var v = VISITS[+c.visit], when = v[2] + " 07:00";
    var facts = EVENTS.map(function (e) {
      var used = c.rule === "export" || (c.rule === "happened" ? e[2] : e[3]) < when;
      return { name: e[4], what: e[1], visit: e[0], happened: e[2], typed: e[3], used: used, future: used && e[3] >= when };
    });
    var on = facts.filter(function (f) { return f.used; }), about = function (w) { return on.some(function (f) { return f.what === w && f.visit === v[0]; }) ? 1 : 0; };
    return { when: when, day: v[3], facts: facts, future: on.filter(function (f) { return f.future; }).length,
      row: { missed: Math.min(2, on.filter(function (f) { return f.what === "missed"; }).length), moved: about("moved"), letter: about("letter") } };
  }
  function say(c, o) {
    var clean = run({ visit: c.visit, rule: "recorded" }), same = JSON.stringify(clean.row) === JSON.stringify(o.row);
    if (c.rule === "recorded") return "This is the row that reception really had at 07:00 on " + o.day + ". Learn from rows like this one.";
    if (!o.future) {
      return JSON.stringify(run({ visit: c.visit, rule: "export" }).row) === JSON.stringify(o.row)
        ? "By " + o.day + ", everything was typed in, so all three rules give the same row. That is why this mistake is hard to see."
        : "By " + o.day + ", everything that had happened was also typed in. So here this rule gives the honest row. Try 23 March.";
    }
    if (o.row.letter) return "The row says that there was a letter about this visit. But the visit has not started yet. The model does not have to learn anything: it reads the answer.";
    return "Reception did not know " + (o.future === 1 ? "one of these facts" : o.future + " of these facts") + " at 07:00 on " + o.day + ". " + (same ? "This time the row is the same. Next time it may not be." : "The model learns from a row that no morning list can have.");
  }
  if (typeof module !== "undefined") module.exports = { run: run, say: say, VISITS: VISITS, EVENTS: EVENTS, RULES: RULES };
  if (typeof document === "undefined") return;
  var box = document.getElementById("knew-lab");
  if (!box) return;
  var c = { visit: "2", rule: "export" }, A = Date.parse("2026-02-10T00:00Z"), Z = Date.parse("2026-05-05T00:00Z");
  var at = function (t) { return (100 * (Date.parse(t.replace(" ", "T") + "Z") - A) / (Z - A)).toFixed(1) + "%"; };
  var group = function (key, name, options) { return '<div class="lp-row" role="group" aria-label="' + name + '"><b class="lp-name">' + name + "</b>" + options.map(function (o) { return '<button type="button" class="lp-btn" data-g="' + key + '" data-v="' + o[0] + '">' + o[1] + "</button>"; }).join("") + "</div>"; };
  box.innerHTML = group("visit", "The morning of", VISITS.map(function (v, i) { return [i, v[3]]; })) + group("rule", "Use a fact if", RULES) + '<div class="tl"></div><div class="tl-key"><span>It happened</span><span class="typed">Somebody typed it in</span><span class="line">07:00 on the morning you chose</span></div><div class="lp-stats"></div><p class="lp-say" aria-live="polite"></p>';
  function draw() {
    var o = run(c);
    box.querySelectorAll("[data-g]").forEach(function (b) { var on = c[b.getAttribute("data-g")] === b.getAttribute("data-v"); b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
    box.querySelector(".tl").innerHTML = o.facts.map(function (f) {
      var a = at(f.happened), z = at(f.typed), tag = f.future ? ["future", "Not known yet"] : f.used ? ["used", "In the row"] : ["", "Left out"];
      return '<div class="tl-row"><b>' + f.name + '</b><div class="tl-bar"><i style="left:' + at(o.when) + '"></i><u style="left:' + a + ";width:" + (parseFloat(z) - parseFloat(a)).toFixed(1) + '%"></u><span style="left:' + a + '"></span><span class="typed" style="left:' + z + '"></span></div><em class="tl-tag ' + tag[0] + '" style="font-style:normal">' + tag[1] + "</em></div>";
    }).join("");
    box.querySelector(".lp-stats").innerHTML = [[o.row.missed, "missed"], [o.row.moved, "moved"], [o.row.letter, "letter"], [o.future, "facts not known yet"]].map(function (s) { return '<div class="lp-stat"><b>' + s[0] + "</b><span>" + s[1] + "</span></div>"; }).join("");
    box.querySelector(".lp-say").textContent = say(c, o);
  }
  box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; c[b.getAttribute("data-g")] = b.getAttribute("data-v"); draw(); });
  draw();
})(typeof window !== "undefined" ? window : globalThis);
