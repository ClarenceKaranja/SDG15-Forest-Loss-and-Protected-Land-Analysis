/* SDG 15 dashboard. Every figure shown comes from data.js, which src/build.py writes. */
(function () {
  "use strict";
  const { el, svg, lineChart, scatter, bars, choices, countryList, dates } = window.SDGKit;
  const D = window.SDG_DATA, H = D.head;
  const $ = (id) => document.getElementById(id);
  const km = (v) => `${Math.round(v).toLocaleString("en-GB")} km²`;
  const signed = (v) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)}%`;
  const last = (s) => s[s.length - 1];
  const place = (id) => D.countries[id] || D.regions[id];

  $("finding").replaceChildren(el("b", {}, `Uganda has lost ${H.uganda_lost}% of its forest since 1990`),
    `, while Kenya recovered from a sharp drop and had ${H.kenya_change}% more in ${H.last} than in 1990.`);

  /* Guess first: 100 squares of forest */
  (function () {
    const root = svg("svg", { viewBox: "0 0 400 100", "aria-hidden": "true" }), cells = [];
    for (let i = 0; i < 100; i++) {
      const c = svg("rect", { x: 1.5 + (i % 20) * 20, y: 1.5 + Math.floor(i / 20) * 20, width: 17, height: 17, rx: 4 });
      cells.push(c); root.append(c);
    }
    $("plot").append(root);
    const slider = $("guess"), truth = 100 - H.uganda_lost;
    const paint = (n, cls) => cells.forEach((c, i) => c.setAttribute("class", i < n ? cls : ""));
    const reset = () => { $("guess-out").textContent = `${slider.value} of 100`; paint(+slider.value, "on"); $("answer").textContent = ""; };
    slider.addEventListener("input", reset);
    $("check").addEventListener("click", () => {
      paint(truth, "truth");
      $("answer").replaceChildren(Math.abs(slider.value - truth) <= 3 ? "Very close. " : `You said ${slider.value}. `,
        el("b", {}, `About ${truth} of every 100 remain.`), ` Forest fell from ${km(H.uganda_first)} to ${km(H.uganda_last)}.`);
    });
    reset();
  })();

  /* Two places side by side */
  const names = Object.fromEntries(Object.entries(D.regions).map(([k, r]) => [k, r.name]));
  const first = $("first"), second = $("second");
  for (const select of [first, second]) {
    const group = el("optgroup", { label: "World and regions" });
    for (const [id, r] of Object.entries(D.regions)) group.append(el("option", { value: id }, r.name));
    select.append(group);
    countryList(select, D.countries, names, (id, c) => c.s.area && c.s.area[0][1] > 0);
  }
  let lines;
  function compare() {
    const ids = first.value === second.value ? [first.value] : [first.value, second.value];
    const rows = ids.map((id) => ({ name: place(id).name, s: place(id).s.area }));
    const from = Math.max(...rows.map((r) => r.s[0][0])), to = Math.max(...rows.map((r) => last(r.s)[0]));
    const at = (s, year) => s.find((p) => p[0] === year)[1];
    const series = rows.map((r, i) => ({ name: r.name, colour: i ? "var(--c2)" : "var(--c1)",
      values: r.s.filter((p) => p[0] >= from).map((p) => [p[0], (100 * p[1]) / at(r.s, from)]) }));
    $("says").replaceChildren(...rows.map((r) => {
      const a = at(r.s, from), b = last(r.s);
      return el("span", {}, el("b", {}, r.name), `: ${km(a)} in ${from}, ${km(b[1])} in ${b[0]} (${signed(100 * (b[1] / a - 1))}).`);
    }));
    const view = { series, from, to, height: 320, format: (v) => v.toFixed(1), target: [100, `${from} = 100`],
      max: Math.max(110, ...series.flatMap((s) => s.values.map((p) => p[1]))),
      label: `Forest area compared with ${from}, which counts as 100: ${rows.map((r) => r.name).join(" and ")}.` };
    if (lines) lines.update(view); else lines = lineChart($("lines"), view);
  }
  first.value = "KEN"; second.value = "UGA";
  first.addEventListener("change", () => { compare(); plot.update({ chosen: first.value, empty: "This place is not on this chart." }); });
  second.addEventListener("change", compare);
  compare();

  /* Who lost and gained most */
  (function () {
    let since = "1990", by = "km2";
    function draw() {
      const k = by === "km2" ? 1 : 2;
      const rows = Object.entries(D.changes[since]).filter(([, c]) => c[2] !== null && (by === "km2" || c[0] >= D.smallest))
        .map(([id, c]) => ({ id, name: D.countries[id].name, value: c[k], text: by === "km2" ? km(Math.abs(c[1])) : `${Math.abs(c[2]).toFixed(1)}%` }));
      const top = (sign, colour) => rows.filter((r) => r.value * sign > 0).sort((a, b) => sign * (b.value - a.value)).slice(0, 8)
        .map((r) => ({ name: r.name, strong: r.id === "KEN" || r.id === "UGA", values: [{ value: Math.abs(r.value), text: r.text, colour }] }));
      const lost = top(-1, "var(--c4)"), won = top(1, "var(--c3)");
      const max = Math.max(...[...lost, ...won].map((r) => r.values[0].value));
      bars($("lost"), { rows: lost, max }); bars($("gained"), { rows: won, max });
      $("rank-note").textContent = by === "km2" ? "Large countries dominate this view. Switch to “Share of forest” to compare countries of different sizes."
        : `Only countries that started with at least ${km(D.smallest)} of forest are ranked here.`;
    }
    $("rank-tools").append(
      choices("Since", "since", [["1990", "1990"], ["2015", "2015"]], since, (v) => { since = v; draw(); }),
      choices("Measure", "by", [["km2", "Area"], ["percent", "Share of forest"]], by, (v) => { by = v; draw(); }));
    draw();
  })();

  /* Does protection go with less loss? */
  const points = Object.entries(D.protection).map(([id, [then, now, change]]) => ({ id, name: D.countries[id].name, x: then, y: change, now, colour: change < 0 ? "var(--c4)" : "var(--c3)" }));
  const plot = scatter($("scatter"), {
    points, chosen: "KEN", height: 420, x: [0, 60], y: [-30, 30], xTicks: [0, 15, 30, 45, 60], yTicks: [-30, -15, 0, 15, 30],
    xTick: (t) => `${t}%`, yTick: (t) => `${t > 0 ? "+" : t < 0 ? "−" : ""}${Math.abs(t)}%`, xName: `Land protected in ${H.recent}`, line: [[0, 0], [60, 0]],
    key: [["Gained or held forest", "var(--c3)"], ["Lost forest", "var(--c4)"]],
    describe: (p) => `${p.x.toFixed(1)}% of land protected in ${H.recent} (${p.now.toFixed(1)}% in ${H.last}); forest changed by ${signed(p.y)} since ${H.recent}.`,
    columns: [["Country", (p) => p.name], [`Protected ${H.recent}`, (p) => `${p.x.toFixed(1)}%`], [`Protected ${H.last}`, (p) => `${p.now.toFixed(1)}%`], ["Forest change", (p) => signed(p.y)]],
    label: `Scatter chart of ${points.length} countries: land protected in ${H.recent} against forest change since. There is no visible pattern.`,
    onPick: (id) => { plot.update({ chosen: id }); first.value = id; compare(); },
  });
  $("link").textContent = `Across ${H.compared} countries the two are unrelated (rank correlation ${H.link.toFixed(2).replace("-", "−")}, where 0 means no link). Of the ${H.wide} countries that had protected at least 30% of their land by ${H.recent}, ${H.wide_lost} still lost forest. This does not mean protection fails: these are national totals, so they cannot show what happened inside the protected areas.`;
  $("dates").textContent = dates(D.sources);
})();
