import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Claim { id: string; text: string; label: string; display_values: string[]; evidence: string[]; evidence_view: string[] }
interface Case { id: string; cohort: string; coding: string; comparison: string; value: string; claim: string; at: string; ci?: string[] }
interface Relation { pair: [string, string]; claims: string[] }
interface Leg { name: string; value: string; ci: string[]; claim: string }
interface Site extends StudyData {
  run: string;
  claims: Claim[];
  cases: Case[];
  relations: Relation[];
  descent: { from: string; to: string; legs: Leg[]; total: Leg };
  references: { name: string; value: string; claim: string; factor: number }[];
  fig21: { claim: string; rows: { name: string; caught: string; not_caught: string }[] };
}

const PREFS_KEY = "study007-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const num = (s: string) => Number(s.replace(/,/g, ""));
const lower = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);
// Claim sentences use plain names for the two ratios; code identifiers get monospace.
const prose = (s: string) => esc(s).replace(/\bR_(total|coding|strat)\b/g, "<code>R_$1</code>");

// Log rule from 0.25 to 200 in a 640-unit-wide view box.
const LO = Math.log10(0.25), HI = Math.log10(200), W = 640, PAD = 24;
const x = (v: number) => PAD + ((Math.log10(v) - LO) / (HI - LO)) * (W - 2 * PAD);
const pct = (v: number) => (x(v) / W) * 100;

function grid(y1: number, y2: number): string {
  const lines = [0.5, 1, 2, 5, 10, 20, 50, 100, 200].filter((v) => v !== 1)
    .map((v) => `<line class="r-grid" x1="${x(v)}" x2="${x(v)}" y1="${y1}" y2="${y2}"/>`).join("");
  return `${lines}<line class="r-one" x1="${x(1)}" x2="${x(1)}" y1="${y1 - 8}" y2="${y2 + 8}"/>`;
}

function axisRow(): string {
  return `<div class="axis-row" aria-hidden="true"><span style="left:${pct(1)}%">1</span><span style="left:${pct(100)}%">100</span></div>`;
}

function glyph(kind: "square" | "ring" | "ref" | "leg" | "total" | "tick"): string {
  const shapes = {
    square: `<rect class="r-pooled" x="3" y="3" width="10" height="10"/>`,
    ring: `<circle class="r-within" cx="8" cy="8" r="5"/>`,
    ref: `<line class="r-ref" x1="8" x2="8" y1="1" y2="15"/>`,
    leg: `<path class="r-leg" d="M2 4 V10 H14 V4"/>`,
    total: `<path class="r-total" d="M2 4 V10 H14 V4"/>`,
    tick: `<line class="r-other" x1="8" x2="8" y1="2" y2="14"/>`,
  };
  return `<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false">${shapes[kind]}</svg>`;
}

function studyFigure(d: Site, byId: Map<string, Case>): string {
  const from = byId.get(d.descent.from)!, to = byId.get(d.descent.to)!;
  const hi = num(from.value), lo = num(to.value), mid = hi / num(d.descent.legs[0].value);
  const [ciLo, ciHi] = to.ci!.map(num);
  const ref = d.references;
  const yAxis = 150;
  const svg = `<svg class="rule-svg" viewBox="0 0 ${W} 190" role="img" aria-labelledby="study-alt">
    <title id="study-alt">Log rule: the pooled odds ratio ${from.value} for the 32 held-out projects falls to ${to.value} within mutations, interval ${to.ci![0]} to ${to.ci![1]}, through two factors, ${d.descent.legs[0].value} and ${d.descent.legs[1].value}, whose product is ${d.descent.total.value}.</title>
    ${grid(20, 176)}
    <line class="r-axis" x1="${PAD}" x2="${W - PAD}" y1="${yAxis}" y2="${yAxis}"/>
    ${ref.map((r) => `<line class="r-ref" x1="${x(num(r.value))}" x2="${x(num(r.value))}" y1="${yAxis - 26}" y2="${yAxis + 26}"/>`).join("")}
    <g class="r-step" data-step="3"><path class="r-total" d="M${x(lo)} 46 V34 H${x(hi)} V46"/></g>
    <g class="r-step" data-step="1"><path class="r-leg" d="M${x(mid)} 96 V84 H${x(hi)} V96"/></g>
    <g class="r-step" data-step="2"><path class="r-leg" d="M${x(lo)} 96 V84 H${x(mid)} V96"/></g>
    <g class="r-step" data-step="0"><rect class="r-pooled" x="${x(hi) - 8}" y="${yAxis - 8}" width="16" height="16"/></g>
    <g class="r-step" data-step="3"><line class="r-ci" x1="${x(ciLo)}" x2="${x(ciHi)}" y1="${yAxis}" y2="${yAxis}"/></g>
    <g class="r-step" data-step="2"><circle class="r-within" cx="${x(lo)}" cy="${yAxis}" r="9"/></g>
  </svg>`;
  const legs = d.descent.legs;
  return `<figure class="rule-card" aria-labelledby="study-cap">
    ${svg}${axisRow()}
    <ul class="rule-legend">
      <li>${glyph("square")}<span>Paper-style pooled odds ratio, empty rows dropped: <strong class="figure">${from.value}</strong></span></li>
      <li>${glyph("leg")}<span>Right leg: ${esc(lower(legs[0].name))}, factor <span class="figure">${legs[0].value}</span> (${legs[0].ci[0]} to ${legs[0].ci[1]})</span></li>
      <li>${glyph("leg")}<span>Left leg: ${esc(lower(legs[1].name))}, factor <span class="figure">${legs[1].value}</span> (${legs[1].ci[0]} to ${legs[1].ci[1]})</span></li>
      <li>${glyph("ring")}<span>Within each mutation, all PBT rows kept: <strong class="figure">${to.value}</strong>, 95% project-cluster interval ${to.ci![0]} to ${to.ci![1]}</span></li>
      <li>${glyph("total")}<span>Upper bracket, both legs together: <code>R_total</code> <span class="figure">${d.descent.total.value}</span> (${d.descent.total.ci[0]} to ${d.descent.total.ci[1]})</span></li>
      <li>${glyph("ref")}<span>Dashed marks: the paper's ${ref[0].value} on all 40 projects and half of it, ${ref[1].value}. The heavy line is 1, no difference.</span></li>
    </ul>
    <div class="play-row">
      <button id="play" type="button">Play the descent</button>
      <button id="pause" type="button" disabled>Pause</button>
      <button id="reset" type="button">Reset</button>
      <span id="playstate" class="state" aria-live="polite">Showing the whole descent</span>
    </div>
    <figcaption id="study-cap">The 32 held-out projects on a log scale: the pooled odds ratio under the paper's setup, the within-mutation odds ratio under ours, and the two setup changes between them. The paper's value on all 40 projects is a reference.</figcaption>
  </figure>`;
}

function fig21Card(d: Site, figures: string): string {
  return `<figure class="rule-card fig21-card" aria-labelledby="fig21-cap">
    ${figures}
    <p id="fig21-title" class="table-title">Fig. 21 counts recomputed from the released data, all 40 projects, the paper's coding</p>
    <div class="scroll-region" role="region" aria-labelledby="fig21-title" tabindex="0">
      <table id="fig21" class="fig21" aria-labelledby="fig21-title">
        <thead><tr><th scope="col">Test kind</th><th scope="col">Caught</th><th scope="col">Not caught</th></tr></thead>
        <tbody>${d.fig21.rows.map((r) => `<tr><th scope="row">${esc(r.name)}</th><td>${r.caught}</td><td>${r.not_caught}</td></tr>`).join("")}</tbody>
      </table>
    </div>
    <figcaption id="fig21-cap">Saved example: the paper's two-by-two table, recounted from the released CSV. Each cell equals the printed one.</figcaption>
  </figure>`;
}

function claimP(c: Claim): string {
  return `<p class="claim">${prose(c.text)} <span class="cid">${c.id}, ${esc(c.label)}</span></p>`;
}

function benchRule(d: Site, sel: Case, cmp: Case): string {
  const y = 50;
  const mark = (c: Case, role: "sel" | "cmp") => {
    const v = num(c.value);
    const ci = c.ci ? `<line class="r-ci" style="stroke:var(${role === "sel" ? "--accent" : "--ink"})" x1="${x(num(c.ci[0]))}" x2="${x(num(c.ci[1]))}" y1="${y}" y2="${y}"/>` : "";
    const shape = c.comparison === "within each mutation"
      ? `<circle class="r-${role}-ring" cx="${x(v)}" cy="${y}" r="9"/>`
      : `<rect class="r-${role}" x="${x(v) - 8}" y="${y - 8}" width="16" height="16"/>`;
    return ci + shape;
  };
  const others = d.cases.filter((c) => c.id !== sel.id && c.id !== cmp.id)
    .map((c) => `<line class="r-other" x1="${x(num(c.value))}" x2="${x(num(c.value))}" y1="${y - 14}" y2="${y + 14}"/>`).join("");
  return `<svg class="rule-svg" viewBox="0 0 ${W} 100" role="img" aria-label="Log rule with the selected setting at ${sel.value} and the compared setting at ${cmp.value}">
    ${grid(14, 86)}<line class="r-axis" x1="${PAD}" x2="${W - PAD}" y1="${y}" y2="${y}"/>${others}${mark(cmp, "cmp")}${mark(sel, "sel")}</svg>${axisRow()}`;
}

function caseName(c: Case): string {
  return `${c.cohort}, ${c.comparison}, ${c.coding}`;
}

function render(d: Site): void {
  const claims = new Map(d.claims.map((c) => [c.id, c]));
  const C = (id: string) => claimP(claims.get(id)!);
  const byId = new Map(d.cases.map((c) => [c.id, c]));
  const t = (id: string) => prose(claims.get(id)!.text);

  const groups = ["All 40 projects", "32 held-out projects"].map((cohort) => {
    const items = d.cases.filter((c) => c.cohort === cohort).map((c) => `<li><label for="case-${c.id}">
      <input type="radio" name="case" id="case-${c.id}" value="${c.id}">
      <span class="case-name">${esc(c.comparison)}<small>${esc(c.coding)}</small></span>
      <span class="case-value">${c.value}</span></label></li>`).join("");
    return `<div class="case-group" role="group" aria-labelledby="g-${cohort.split(" ")[0]}"><h3 id="g-${cohort.split(" ")[0]}">${cohort}</h3><ul class="case-list">${items}</ul></div>`;
  }).join("");

  app.innerHTML = `
  <div class="wrap">
    <header class="hero">
      <h1>How often does a property-based test catch a mutation, compared with a unit test?</h1>
      <div>
        <p class="lede">Ravi and Coblenz asked how good property-based tests are at finding bugs. They ran mutation testing on the test suites of Python projects that use Hypothesis and counted how often a property-based test (PBT) and a unit test catch a mutation. We started from their released data and first asked whether they give back the numbers the paper prints.</p>
        <h2 class="setting-label">Reproduction, all 40 projects with the paper's coding</h2>
        <p>${t("C1")}</p>
        <p class="control">Control: the unit tests, counted in the same table. ${t("C2")}</p>
        <div class="hero-actions"><a class="button primary" href="#bench">Compare settings</a></div>
      </div>
      ${fig21Card(d, `<div class="finding" aria-hidden="true">
          <div><span class="figure">${byId.get("all40-paper-coverage")!.value}</span><span class="what">coverage-adjusted PBT odds ratio, as printed</span></div>
          <div><span class="figure">${claims.get("C1")!.display_values.find((v) => v.includes(","))}</span><span class="what">test-by-mutation pairs, as in Fig. 21</span></div>
        </div>`)}
    </header>

    <section class="statements" aria-label="What this study did">
      <div class="stack-grid">
        <div><h2>Replicated, Table 2 counts on the 32 held-out projects</h2><p>${t("C15")}</p></div>
        <div><h2>Extended and measured, 32 held-out projects</h2><p>We changed two parts of the paper's setup on projects held out before any of their outcomes was counted: the PBT rows with an empty <code>unit</code> value stay in, and each PBT is compared only with the unit tests that ran against the same mutation. The next section gives the result beside the paper's setup.</p></div>
        <div><h2>What the application does</h2><p>The setting bench lists each odds ratio from the sealed run that a claim reports. Pick one, inspect its claim and the evidence behind it, set a second one beside it on the same rule, and export the pair with its provenance. A checker in this package accepts the export only if every value matches the claims and the results files.</p></div>
      </div>
    </section>

    <section id="study" class="study" aria-labelledby="study-h">
      <h2 id="study-h">Our study: the same data under a different setup</h2>
      <p class="study-intro">The paper's comparison pools the test-by-mutation rows into one table, and the coding that reproduces its Fig. 21 leaves out the PBT rows whose <code>unit</code> value is empty. Our setup keeps those rows and compares within each mutation. The two numbers below answer different questions. The pooled one asks how often each kind of test catches a mutation across the whole study; the within-mutation one asks whether a PBT beats a unit test on the same mutation. The paper's printed numbers still reproduce with its own setup.</p>
      <div class="study-grid">
        <div>
          <h3 class="setting-label">32 held-out projects: the paper's setup and ours</h3>
          <div class="finding" aria-hidden="true">
            <div><span class="figure">${byId.get(d.descent.from)!.value}</span><span class="what">pooled, the paper's setup</span></div>
            <div><span class="figure within">${byId.get(d.descent.to)!.value}</span><span class="what">within each mutation, all PBT rows kept</span></div>
          </div>
          <p>${t("C4")}</p>
          <p>${t("C5")}</p>
          <p>${t("C6")}</p>
          <p>${t("C8")}</p>
        </div>
        ${studyFigure(d, byId)}
      </div>
    </section>

    <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
      <h2 id="bench-h">Setting bench</h2>
      <p class="bench-intro">Each row is one way of counting the same released data: which projects, what happens to the PBT rows with an empty <code>unit</code> value, and whether tests are pooled over all mutations or compared within each mutation.</p>
      <div class="bench-grid">
        <fieldset><legend>Choose a setting</legend>${groups}</fieldset>
        <div>
          <div class="panel" aria-live="polite">
            <h3 id="sel-heading"></h3>
            <p id="sel-value" class="value sel"></p>
            <div id="sel-rule"></div>
            <p id="sel-claim"></p>
            <dl class="facts pair-list">
              <dt>Label</dt><dd id="sel-label"></dd>
              <dt>Evidence</dt><dd><ul id="sel-evidence" class="evidence"></ul></dd>
            </dl>
          </div>
          <div class="panel">
            <div class="compare-row">
              <label for="compare">Compare with</label>
              <select id="compare">${d.cases.map((c) => `<option value="${c.id}">${esc(caseName(c))}: ${c.value}</option>`).join("")}</select>
            </div>
            <h3 id="cmp-heading"></h3>
            <p id="cmp-claim"></p>
            <div id="relation" class="relation" aria-live="polite"></div>
            <div class="export-row">
              <button id="export" type="button" class="primary">Export comparison</button>
              <p id="export-note" class="note" aria-live="polite">Downloads a JSON record with the package version, the data hash and the claim ids.</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="disclosures" aria-labelledby="more-h">
      <h2 id="more-h">The paper, our reproduction and our extension</h2>
      <details id="d-paper"><summary>The paper: what it set out to do</summary><div class="disc-body">
        <h3>The study and its data, 40 Python projects</h3>
        <p>Ravi and Coblenz asked how good property-based tests are at finding bugs. They classified the property-based tests in a corpus of Python programs that use Hypothesis, then ran mutation testing on the test suites of a subset of projects: each mutation is a small change to the code under test, and a test catches it if the test fails on the changed code.</p>
        ${C("C20")}
        <p>Their headline comparison counts, over every test and mutation, how often PBTs and unit tests catch a mutation, and fits a logistic model that adjusts for each project's coverage. Fig. 21 of the paper gives the counts as a two-by-two table.</p>
      </div></details>
      <details id="d-repro"><summary>Reproduction: how close we came</summary><div class="disc-body">
        <h3>All 40 projects, the paper's coding</h3>
        ${C("C1")}${C("C2")}
        <p>The table of these counts is the saved example at the top of the page.</p>
        ${C("C3")}${C("C11")}
        <h3>All 40 projects, empty rows kept: the Table 4 categories</h3>
        ${C("C12")}
        <h3>Table 2 counts, 32 held-out projects</h3>
        ${C("C15")}
        <h3>Table 2 counts, 8-project development slice</h3>
        ${C("C16")}
      </div></details>
      <details id="d-ext"><summary>Extension: what we measured</summary><div class="disc-body">
        <h3>32 held-out projects</h3>
        ${C("C4")}${C("C5")}${C("C6")}${C("C7")}${C("C8")}${C("C10")}${C("C13")}${C("C14")}
        <h3>All 40 projects, both codings</h3>
        ${C("C9")}
      </div></details>
      <details id="d-methods"><summary>Methods in plain terms</summary><div class="disc-body">
        <h3>Pooled against within-mutation counting</h3>
        <p>A pooled odds ratio puts every test-by-mutation row into one two-by-two table. Projects and mutations differ a great deal in how many unit tests run against them and how easy each mutation is to catch, so a pooled table mixes those differences into the PBT comparison. The within-mutation odds ratio (Mantel-Haenszel, stratified by mutation) only compares a PBT with the unit tests that ran against the same mutation, so a mutation adds information only if both kinds of test ran against it and at least one test caught it and one did not.</p>
        <h3>The empty <code>unit</code> rows</h3>
        <p>In the released CSV the <code>unit</code> field marks unit tests. Some PBT rows have no value in it. The coding that reproduces the paper's Fig. 21 leaves them out, and we call it the paper's coding; the full coding keeps them as PBT rows. None of them is a kill, so keeping them lowers the pooled PBT kill rate.</p>
        <h3>Held-out cohort, sealed protocol and intervals</h3>
        <p>Eight projects, chosen by a hash rule, were used to build the analysis. The other projects were held out before any of their outcomes was counted, and the primary result comes from them only. Intervals come from a bootstrap that resamples whole projects, so a project with many rows does not count as many independent observations.</p>
      </div></details>
      <details id="d-limits"><summary>Limits</summary><div class="disc-body">
        <h3>What the released data cannot settle</h3>
        ${C("C19")}${C("C21")}
        <p>The within-mutation estimate and the paper's corpus-wide average answer different questions. The first asks whether a PBT beats a unit test on the same mutation; the second asks how often each kind of test catches a mutation across the whole study. Neither result says the paper's arithmetic is wrong: its printed numbers reproduce with its own setup.</p>
      </div></details>
      <details id="d-evidence"><summary>Evidence and checks</summary><div class="disc-body">
        <h3>Independent checks of the sealed run</h3>
        ${C("C17")}${C("C18")}
        <h3>Every claim on this page</h3>
        <div class="scroll-region" role="region" aria-label="All claims with labels and evidence" tabindex="0">
          <table class="claims-table"><caption>Claims from <code>claims.json</code>, with their evidence label and the files behind them</caption>
            <thead><tr><th scope="col">Claim</th><th scope="col">Label</th><th scope="col">Evidence</th></tr></thead>
            <tbody>${d.claims.map((c) => `<tr><td>${c.id}</td><td>${esc(c.label)}</td><td>${c.evidence_view.map((e) => `<code>${esc(e)}</code>`).join("<br>")}</td></tr>`).join("")}</tbody>
          </table>
        </div>
      </div></details>
      <details id="d-sources"><summary>Sources and licenses</summary><div class="disc-body">
        <h3>Paper, data and fonts</h3>
        <ul>
          <li>Savitha Ravi and Michael Coblenz, "An Empirical Evaluation of Property-Based Testing in Python", OOPSLA, <a href="https://doi.org/10.1145/3764068">publisher's DOI page</a>. Licensed CC BY 4.0, as stated in the paper.</li>
          <li>Reproduction package with the released <code>results_w_cov_test.csv</code>: <a href="https://doi.org/10.5281/zenodo.16921991">Zenodo record</a>, CC BY 4.0. This site shows counts and odds ratios computed from it, not the file itself.</li>
          <li>Fonts: Zilla Slab (The Mozilla Foundation) and Karla (The Karla Project Authors), both under the SIL Open Font License, served from this site.</li>
          <li>Design review checklist: Unslop by Damir Sokolovsky, CC BY 4.0.</li>
        </ul>
      </div></details>
    </section>
  </div>`;

  wireHero(d);
  wireBench(d, byId, claims);
}

function wireHero(d: Site): void {
  const steps = [...app.querySelectorAll<SVGGElement>(".r-step")];
  const play = app.querySelector<HTMLButtonElement>("#play")!;
  const pause = app.querySelector<HTMLButtonElement>("#pause")!;
  const reset = app.querySelector<HTMLButtonElement>("#reset")!;
  const state = app.querySelector<HTMLElement>("#playstate")!;
  const names = ["the pooled value", `right leg, factor ${d.descent.legs[0].value}`, `left leg, factor ${d.descent.legs[1].value}`, "the interval and the whole bracket"];
  const show = (i: number) => steps.forEach((g) => g.classList.toggle("off", Number(g.dataset.step) > i));
  const pb = new Playback(names.length, 900, (i) => { show(i); state.textContent = `Showing ${names[i]}`; }, (s) => {
    pause.disabled = s !== "playing";
    play.disabled = s === "playing";
    if (s === "paused") state.textContent = "Paused";
    if (s === "done") state.textContent = "Done: the whole descent is shown";
  });
  const syncMotion = () => {
    const hide = reducedMotion.matches;
    play.hidden = hide; pause.hidden = hide; reset.hidden = hide;
    if (hide) { show(names.length - 1); state.textContent = "Showing the whole descent"; }
  };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => { pb.jump(0); state.textContent = "Playing"; pb.play(); });
  pause.addEventListener("click", () => pb.pause());
  reset.addEventListener("click", () => { pb.reset(); show(names.length - 1); state.textContent = "Showing the whole descent"; });
}

function wireBench(d: Site, byId: Map<string, Case>, claims: Map<string, Claim>): void {
  const ids = new Set(d.cases.map((c) => c.id));
  const saved = readPrefs(PREFS_KEY, { selected: d.descent.to, compared: d.descent.from });
  let sel = ids.has(saved.selected) ? saved.selected : d.descent.to;
  let cmp = ids.has(saved.compared) ? saved.compared : d.descent.from;
  const select = app.querySelector<HTMLSelectElement>("#compare")!;
  const $ = (id: string) => app.querySelector<HTMLElement>(`#${id}`)!;

  const relationFor = (a: string, b: string) => d.relations.find((r) => (r.pair[0] === a && r.pair[1] === b) || (r.pair[0] === b && r.pair[1] === a));

  const update = () => {
    const s = byId.get(sel)!, c = byId.get(cmp)!;
    const sc = claims.get(s.claim)!, cc = claims.get(c.claim)!;
    $("sel-heading").textContent = `Selected: ${caseName(s)}`;
    $("sel-value").textContent = s.ci ? `${s.value} (${s.ci[0]} to ${s.ci[1]})` : s.value;
    $("sel-rule").innerHTML = benchRule(d, s, c);
    $("sel-claim").innerHTML = `${prose(sc.text)} <span class="cid">${sc.id}</span>`;
    $("sel-label").textContent = sc.label;
    $("sel-evidence").innerHTML = sc.evidence_view.map((e) => `<li><code>${esc(e)}</code></li>`).join("");
    $("cmp-heading").textContent = `Compared: ${caseName(c)}, ${c.value}`;
    $("cmp-claim").innerHTML = `${prose(cc.text)} <span class="cid">${cc.id}</span>`;
    const rel = relationFor(sel, cmp);
    $("relation").innerHTML = sel === cmp
      ? "<p>Both choices are the same setting. Pick a different one to compare.</p>"
      : rel
        ? `<h4>What the claims say about this pair</h4>${rel.claims.map((k) => `<p>${prose(claims.get(k)!.text)} <span class="cid">${k}</span></p>`).join("")}`
        : "<p>No claim relates these two settings directly. Both values come from the same sealed run and sit on the same rule; their ratio is not one of the claims, so it is not shown.</p>";
    const radio = app.querySelector<HTMLInputElement>(`#case-${sel}`);
    if (radio) radio.checked = true;
    select.value = cmp;
    writePrefs(PREFS_KEY, { selected: sel, compared: cmp });
  };

  app.querySelectorAll<HTMLInputElement>('input[name="case"]').forEach((r) => r.addEventListener("change", () => { sel = r.value; update(); }));
  select.addEventListener("change", () => { cmp = select.value; update(); });
  $("export").addEventListener("click", () => {
    const s = byId.get(sel)!, c = byId.get(cmp)!;
    const rel = sel === cmp ? undefined : relationFor(sel, cmp);
    const record = (x: Case) => ({ case: x.id, setting: caseName(x), value: x.value, ci: x.ci ?? null, claim: x.claim, evidence: `${d.run}#${x.at}` });
    const claimIds = [...new Set([s.claim, c.claim, ...(rel ? rel.claims : [])])].sort();
    downloadJson("pbt-setting-comparison.json", { kind: "setting comparison", selected: record(s), compared: record(c), relation_claims: rel ? rel.claims : [] }, d, claimIds);
    $("export-note").textContent = "Saved pbt-setting-comparison.json. Check it with website/tools/check_export.py.";
  });
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = (await loadData()) as Site;
    if (!Array.isArray(data.cases) || !data.descent || !data.fig21) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
