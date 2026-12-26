/* Page exercises for sessions 2 to 6. Each LAB has groups of buttons and a pure run(choice), so node can test it. All of it is constructed. */
(function (root) {
  var good = function (tag, text) { return ["good", tag, text]; }, part = function (tag, text) { return ["part", tag, text]; }, bad = function (tag, text) { return ["bad", tag, text]; };
  var pct = function (x) { return x > 0 && x < 0.005 ? "under 1%" : Math.round(x * 100) + "%"; };
  var cash = function (x) { return x < 0.01 ? "under $0.01" : x < 100 ? "$" + x.toFixed(2) : "$" + Math.round(x).toLocaleString("en-US"); };

  // How often does a check stop a version? n differences, each one is lost with chance p.
  function stopped(n, p, rule) {
    var term = [], sum = 0, k, prob = 0, tail;
    for (k = 0; k <= n; k++) term[k] = Math.exp(logC(n, k) + k * Math.log(p) + (n - k) * Math.log(1 - p));
    var coin = []; for (k = 0; k <= n; k++) coin[k] = Math.exp(logC(n, k) - n * Math.log(2));
    for (k = n; k >= 0; k--) { sum += coin[k]; tail = sum; if (k > n - k && (rule === 1 || tail < rule)) prob += term[k]; }
    return prob;
  }
  function logC(n, k) { var s = 0; for (var i = 1; i <= k; i++) s += Math.log(n - k + i) - Math.log(i); return s; }

  // Session 5: nine kinds of patients, [share of all visits, stays away without a call, from March on]. The numbers are expected values.
  var KINDS = [[.168, .04, .06], [.213, .07, .07], [.179, .12, .08], [.066, .13, .46], [.084, .24, .24], [.070, .36, .20], [.066, .27, .64], [.084, .44, .36], [.070, .58, .30]];
  function months(left, again, rows) {
    var think = KINDS.map(function (k) { return k[1]; }), saved = 0, lost = 0, seen = [], hit = 0, last = 0;
    for (var m = 1; m <= 6; m++) {
      var order = KINDS.map(function (k, i) { return i; }).sort(function (a, b) { return think[b] - think[a] || a - b; }), room = .15, month = [];
      hit = 0;
      order.forEach(function (i) {
        var k = KINDS[i], on = Math.min(room, k[0]), rate = m >= 3 ? k[2] : k[1], called = on * (1 - left), alone = on * left; room -= on;
        saved += called * rate * .6 * 2100; lost += alone * rate * .6 * 2100; hit += on * rate / .15;
        // what the next training can see: [rows, stayed away]
        month[i] = rows === "all" ? [k[0], (k[0] - called) * rate + called * rate * .4] : [k[0] - called, (k[0] - called) * rate];
      });
      seen.push(month); last = hit;
      if (again && m % again === 0) {
        var use = seen.slice(-again), n = 0, a = 0;
        use.forEach(function (x) { x.forEach(function (y) { n += y[0]; a += y[1]; }); });
        think = KINDS.map(function (k, i) { var x = 0, y = 0; use.forEach(function (u) { x += u[i][0]; y += u[i][1]; }); return (y * 2100 + 10 * a / n) / (x * 2100 + 10); });
      }
    }
    return { saved: saved, lost: lost, last: last };
  }

  var LABS = {
    "spare-lab": {
      groups: [["t", "AWS takes it back", [[0, "Never"], [1, "Once"], [3, "Three times"]]], ["s", "Save", [[0, "Never"], [30, "Every 30 min"], [5, "Every 5 min"]]], ["w", "Save what", [["model", "Only the model"], ["all", "Model, minute, luck"]]], ["l", "Time limit", [[180, "3 hours"], [360, "6 hours"]]]],
      start: { t: 1, s: 0, w: "model", l: 180 },
      run: function (c) { // the training needs 100 minutes. A machine lives 43 minutes if it is taken back, and a new one comes after 10 minutes
        var need = 100, have = 0, clock = 0, worked = 0, taken = 0, same = true, resumed = false;
        while (true) {
          var todo = need - have;
          if (taken < c.t && todo > 43) {
            taken++; clock += 53; worked += 43;
            var kept = c.s ? Math.floor((have + 43) / c.s) * c.s : 0;
            if (c.w === "all") have = kept; else { if (kept) { same = false; resumed = true; } have = 0; }
          } else { clock += todo; worked += todo; break; }
        }
        var late = clock > c.l, twice = worked - need, h = Math.floor(clock / 60) + " h " + String(clock % 60).padStart(2, "0"), ok = !late && same && twice <= 15;
        var say = late ? "AWS stops the job at the limit, and there is no model. The limit counts the waiting too, so give it room."
          : !same ? "The new machine finds a half-trained model, but it does not know the minute. So it trains 100 minutes more, and you get another model than planned."
            : c.t === 0 ? "Nobody took the machine, so you cannot see if your saving works. Try it with one interruption before you trust it."
              : twice === 0 ? "" : twice <= 15 ? "Little work is lost, and the model is the same as without an interruption. This is what your drill builds."
                : c.s && c.w === "all" ? "The model is right, but up to 30 minutes are lost each time. Saving a small model takes a second, so save more often."
                  : c.w === "model" && c.s ? "" : "Every interruption sends you back to the first minute.";
        return { ok: ok && c.t > 0, stats: [[late ? "stopped" : h, late ? "no model" : "until the model is ready"], [twice, "minutes done twice"], [late ? "-" : same ? "yes" : "no", "the model you planned"]], say: say };
      }
    },
    "gate-lab": {
      groups: [["d", "Compare on", [[20, "20 mornings"], [60, "60 mornings"], [120, "120 mornings"]]], ["g", "Look at", [["all", "All patients together"], ["each", "Each clinic too"]]], ["r", "Stop it if", [[1, "it lost more than it won"], [0.05, "luck is under 5%"], [0.01, "luck is under 1%"]]]],
      start: { d: 20, g: "all", r: 0.05 },
      run: function (c) { // differences in a morning: Harbour Street 0.6, Mill Lane 0.7, Station View 0.55, Orchard Road 0.08. The bad version loses 72% of them at Harbour Street and wins elsewhere
        var n = function (x) { return Math.round(x * c.d); }, all = n(1.93), each = [n(.6), n(.7), n(.55), n(.08)];
        var miss = 1 - stopped(all, .45, c.r), wrong = 1 - stopped(all, .5, c.r);
        if (c.g === "each") { miss *= 1 - stopped(each[0], .72, c.r); [1, 2, 3].forEach(function (i) { miss *= 1 - stopped(each[i], .33, c.r); }); each.forEach(function (x) { wrong *= 1 - stopped(x, .5, c.r); }); }
        wrong = 1 - wrong;
        var ok = miss <= .15 && wrong <= .25;
        var say = ok ? "You catch it nearly always. Sometimes you stop a version that was just as good. Then a person looks at it, and little is lost."
          : c.g === "all" ? "All together, the bad version looks fine. The other clinics win what Harbour Street loses."
            : c.r === 1 ? "A rule without luck stops nearly everything. After a month, nobody listens to it any more."
              : c.d === 20 ? "Harbour Street has only " + each[0] + " differences in 20 mornings. The check would like to help, but it cannot know."
                : c.r === .01 ? "A stricter rule needs more mornings. Which mistake is worse for you: stopping a good version, or releasing a bad one?" : "Better. But the bad version still gets through too often. More mornings would help.";
        return { ok: ok, stats: [[pct(miss), "of the time, the bad version gets through"], [pct(wrong), "of the time, a version that is just as good is stopped"], [each[0], "differences at Harbour Street"]], say: say };
      }
    },
    "where-lab": {
      groups: [["q", "Questions a day", [[200, "200"], [50000, "50,000"], [5000000, "5 million"]]], ["w", "The answer may take", [[3600, "An hour"], [10, "10 seconds"], [0.5, "Half a second"]]], ["p", "Quiet times", [["yes", "Yes, often"], ["no", "Never"]]], ["a", "One answer needs", [[0.06, "0.06 s"], [2, "2 s"]]]],
      start: { q: 200, w: 10, p: "yes", a: 0.06 },
      run: function (c) { // the same prices and assumptions as the drill. Busy times have three times the average
        var month = 365 / 12, file = 240 + c.q * c.a / 2, slow = c.p === "yes" ? 8 : 0, need = Math.max(2, Math.ceil(c.q / 86400 * 3 * c.a / 3.6 / .7));
        var ways = [["Batch", file, file / 3600 * .115 * month], ["Serverless", c.a + slow, c.q * c.a * .00004 * month], ["Always on", c.a, need * 24 * .115 * month]];
        if (c.q * 3 / 86400 * c.a > 200) ways[1][1] = Infinity;
        var fits = ways.filter(function (x) { return x[1] <= c.w; }), least = Math.min.apply(null, fits.map(function (x) { return x[2]; })), pick = fits.filter(function (x) { return x[2] <= least + 1; })[0];
        var time = function (s) { return s === Infinity ? "" : s < 60 ? (Math.round(s * 10) / 10 || .1) + " s" : s < 7200 ? Math.round(s / 60) + " min" : Math.round(s / 3600) + " hours"; };
        var lines = ways.map(function (x, i) {
          var text = i === 0 ? "The whole file is ready after " + time(x[1]) + "." : i === 1 ? (x[1] === Infinity ? "More than 200 answers at the same time. That is AWS's limit for one endpoint." : "Usually " + time(c.a) + (slow ? ", but " + time(x[1]) + " after a quiet time." : ".")) : need + " machines, " + time(c.a) + " for each answer.";
          text += " " + cash(x[2]) + " a month."; return x === pick ? good(x[0], text) : x[1] <= c.w ? part(x[0], text + (i === 0 || x[2] > least + 1 ? "" : " A little more work to build.")) : bad(x[0], text + " Too slow.");
        });
        return { ok: !!pick, stats: [[pick ? pick[0] : "Nothing", pick ? "is the way to go" : "fits"], [pick ? cash(pick[2]) : "-", "a month"]], lines: lines, say: !pick ? "No way is fast enough. Use a smaller model or a faster machine, or calculate the answers before somebody asks." : "" };
      }
    },
    "loop-lab": {
      groups: [["left", "Leave alone", [[0, "Nobody"], [.1, "1 in 10"], [.2, "1 in 5"], [.5, "Half"]]], ["again", "Train again", [[0, "Never"], [3, "Every 3 months"], [1, "Every month"]]], ["rows", "Learn from", [["all", "All patients"], ["quiet", "Only patients without a call"]]]],
      start: { left: 0, again: 1, rows: "all" },
      run: function (c) {
        var x = months(c.left, c.again, c.rows), alone = Math.round(315 * c.left), about = alone ? Math.round(200 * Math.sqrt(.25 / alone)) : 0, ok = (c.left === .1 || c.left === .2) && c.again === 1 && c.rows === "quiet";
        var say = !c.again ? "The first model was good. In March, the clinics start a second text message, but only for visits booked long ahead. Now other patients forget their visits, and this model never hears about it."
          : c.left === 0 ? (c.rows === "all" ? "The model sees that called patients come, and stops picking them. Later it picks them again. " : "") + "Nobody waits without a call. But nobody shows you either if the list is still right, or if the calls help. This is how a fault stays hidden."
            : c.left === .5 ? "You know a lot now. But for half of the list, the call never came."
              : c.rows === "all" ? "You left patients alone, and then you did not use them. The called patients are still in the data, and they still look safe."
                : c.again === 3 ? "The right rows, but late. The change of March reaches the list in April, mixed with old months."
                  : "The model hears about the change in time, and " + alone + " patients a month show you if the list is right. " + (c.left === .1 ? "That is enough for a large fault, but not for a small one." : "This is a better check, and it costs twice as many visits.") + " Say the price out loud when you propose this.";
        return { ok: ok, stats: [[Math.round(x.saved), "visits saved in six months"], [Math.round(x.lost), "visits missed because nobody called"], [Math.round(x.last * 100) + " of 100", "on the list in June would stay away"], [alone ? "within " + about : "no check", alone ? "points: how well you can check the list each month" : "possible, because all were called"]], say: say };
      }
    },
    "which-lab": {
      groups: [["q", "Messages a day", [[300, "300"], [30000, "30,000"], [3000000, "3 million"]]], ["n", "Sorted examples", [[0, "None"], [400, "400"], [10000, "10,000"]]], ["c", "The groups change", [["no", "Rarely"], ["yes", "Every month"]]]],
      start: { q: 300, n: 400, c: "no" },
      run: function (c) { // Nova Micro: $0.035 and $0.14 for a million tokens in and out. Tuning $1 for a million tokens, storage $1.95 a month. Small model: serverless with 1 GB, 0.01 s (assumption)
        var month = 365 / 12 * c.q, ask = month * (330 * .035 + 4 * .14) / 1e6, tune = month * (90 * .035 + 4 * .14) / 1e6 + 1.95, once = c.n * 94 * 3 / 1e6, small = month * .01 * .00002;
        var big = ask > 100, pick = c.n === 0 || !big ? "ask" : c.n >= 10000 ? (c.c === "yes" && ask < 2000 ? "tune" : "small") : "tune", again = c.c === "yes" ? " Each new group means new examples and a new training." : "";
        var lines = [
          [pick === "ask" ? "good" : "part", "Ask it", "Write an instruction with the five groups. " + cash(ask) + " a month." + (c.c === "yes" ? " For a new group, you change one line." : "")],
          [c.n === 0 ? "bad" : pick === "tune" ? "good" : "part", "Tune it", c.n === 0 ? "There is nothing to learn from yet." : "A shorter instruction. Training: " + cash(once) + ". Then " + cash(tune) + " a month, with storage." + again],
          [c.n === 0 ? "bad" : pick === "small" ? "good" : "part", "Train it", c.n === 0 ? "There is nothing to learn from yet." : cash(small) + " a month to run." + (c.n === 400 ? " With 400 examples, it will meet many sentences that it does not know." : "") + again]];
        return { ok: true, stats: [[{ ask: "Ask it", tune: "Tune it", small: "Train a small one" }[pick], "try this first"], [cash({ ask: ask, tune: tune, small: small }[pick]), "a month"]], lines: lines,
          say: c.n === 0 ? "Sort 100 messages by hand first. Without them, you cannot prove that any of the three works." : !big ? "The price does not decide here. Take what is ready this week, and measure it." : "Now the price matters. But only change if your test shows that the cheaper way is good enough." };
      }
    }
  };
  if (typeof module !== "undefined") module.exports = LABS;
  if (typeof document === "undefined") return;
  Object.keys(LABS).forEach(function (id) {
    var box = document.getElementById(id), lab = LABS[id];
    if (!box) return;
    var c = Object.assign({}, lab.start);
    box.innerHTML = lab.groups.map(function (g, i) {
      return '<div class="lp-row" role="group" aria-label="' + g[1] + '"><b class="lp-name">' + g[1] + "</b>" + g[2].map(function (o, k) { return '<button type="button" class="lp-btn" data-g="' + i + '" data-v="' + k + '">' + o[1] + "</button>"; }).join("") + "</div>";
    }).join("") + '<div class="lp-stats"></div><div class="lab-lines" aria-live="polite"></div><p class="lp-say" aria-live="polite"></p>';
    function draw() {
      var o = lab.run(c);
      box.querySelectorAll("[data-g]").forEach(function (b) { var g = lab.groups[b.getAttribute("data-g")], on = c[g[0]] === g[2][b.getAttribute("data-v")][0]; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
      box.querySelector(".lp-stats").innerHTML = o.stats.map(function (s) { return '<div class="lp-stat"><b>' + s[0] + "</b><span>" + s[1] + "</span></div>"; }).join("");
      box.querySelector(".lab-lines").innerHTML = (o.lines || []).map(function (l) { return '<div class="lab-line ' + l[0] + '"><span class="lab-tag">' + l[1] + "</span><p>" + l[2] + "</p></div>"; }).join("");
      box.querySelector(".lp-say").textContent = o.say;
    }
    box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; var g = lab.groups[b.getAttribute("data-g")]; c[g[0]] = g[2][b.getAttribute("data-v")][0]; draw(); });
    draw();
  });
})(typeof window !== "undefined" ? window : globalThis);
