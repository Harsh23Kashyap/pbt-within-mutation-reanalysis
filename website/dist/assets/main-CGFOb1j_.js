(function(){const a=document.createElement("link").relList;if(a&&a.supports&&a.supports("modulepreload"))return;for(const i of document.querySelectorAll('link[rel="modulepreload"]'))o(i);new MutationObserver(i=>{for(const n of i)if(n.type==="childList")for(const t of n.addedNodes)t.tagName==="LINK"&&t.rel==="modulepreload"&&o(t)}).observe(document,{childList:!0,subtree:!0});function s(i){const n={};return i.integrity&&(n.integrity=i.integrity),i.referrerPolicy&&(n.referrerPolicy=i.referrerPolicy),i.crossOrigin==="use-credentials"?n.credentials="include":i.crossOrigin==="anonymous"?n.credentials="omit":n.credentials="same-origin",n}function o(i){if(i.ep)return;i.ep=!0;const n=s(i);fetch(i.href,n)}})();async function O(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const a=await e.json();if(a.schema!==1||!Array.isArray(a.claims))throw new Error("unexpected data shape");return a}function _(e,a,s,o){const i={schema:1,package_version:s.package_version,data_sha256:s.data_sha256,claim_ids:o,exported_at:new Date().toISOString(),...a},n=new Blob([JSON.stringify(i,null,1)],{type:"application/json"}),t=document.createElement("a");t.href=URL.createObjectURL(n),t.download=e,t.click(),URL.revokeObjectURL(t.href)}const P=window.matchMedia("(prefers-reduced-motion: reduce)");class N{constructor(a,s,o,i){this.steps=a,this.intervalMs=s,this.onStep=o,this.onState=i,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(P.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(a){this.step=Math.max(0,Math.min(a,this.steps-1)),this.onStep(this.step)}stop(a){window.clearInterval(this.timer),this.timer=void 0,this.onState(a)}}function F(e,a){try{const s=localStorage.getItem(e);if(!s)return a;const o=JSON.parse(s);return typeof o=="object"&&o!==null?{...a,...o}:a}catch{return a}}function V(e,a){try{localStorage.setItem(e,JSON.stringify(a))}catch{}}const L="study007-bench",$=document.querySelector("#status"),E=document.querySelector("#error"),m=document.querySelector("#app"),y=e=>e.replace(/[&<>"]/g,a=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[a]),v=e=>Number(e.replace(/,/g,"")),M=e=>e.charAt(0).toLowerCase()+e.slice(1),j=e=>y(e).replace(/\bR_(total|coding|strat)\b/g,"<code>R_$1</code>"),B=Math.log10(.25),I=Math.log10(200),b=640,x=24,d=e=>x+(Math.log10(e)-B)/(I-B)*(b-2*x),A=e=>d(e)/b*100;function R(e,a){return`${[.5,1,2,5,10,20,50,100,200].filter(o=>o!==1).map(o=>`<line class="r-grid" x1="${d(o)}" x2="${d(o)}" y1="${e}" y2="${a}"/>`).join("")}<line class="r-one" x1="${d(1)}" x2="${d(1)}" y1="${e-8}" y2="${a+8}"/>`}function q(){return`<div class="axis-row" aria-hidden="true"><span style="left:${A(1)}%">1</span><span style="left:${A(100)}%">100</span></div>`}function w(e){return`<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false">${{square:'<rect class="r-pooled" x="3" y="3" width="10" height="10"/>',ring:'<circle class="r-within" cx="8" cy="8" r="5"/>',ref:'<line class="r-ref" x1="8" x2="8" y1="1" y2="15"/>',leg:'<path class="r-leg" d="M2 4 V10 H14 V4"/>',total:'<path class="r-total" d="M2 4 V10 H14 V4"/>',tick:'<line class="r-other" x1="8" x2="8" y1="2" y2="14"/>'}[e]}</svg>`}function D(e,a){const s=a.get(e.descent.from),o=a.get(e.descent.to),i=v(s.value),n=v(o.value),t=i/v(e.descent.legs[0].value),[p,r]=o.ci.map(v),g=e.references,l=150,c=`<svg class="rule-svg" viewBox="0 0 ${b} 190" role="img" aria-labelledby="study-alt">
    <title id="study-alt">Log rule: the pooled odds ratio ${s.value} for the 32 held-out projects falls to ${o.value} within mutations, interval ${o.ci[0]} to ${o.ci[1]}, through two factors, ${e.descent.legs[0].value} and ${e.descent.legs[1].value}, whose product is ${e.descent.total.value}.</title>
    ${R(20,176)}
    <line class="r-axis" x1="${x}" x2="${b-x}" y1="${l}" y2="${l}"/>
    ${g.map(u=>`<line class="r-ref" x1="${d(v(u.value))}" x2="${d(v(u.value))}" y1="${l-26}" y2="${l+26}"/>`).join("")}
    <g class="r-step" data-step="3"><path class="r-total" d="M${d(n)} 46 V34 H${d(i)} V46"/></g>
    <g class="r-step" data-step="1"><path class="r-leg" d="M${d(t)} 96 V84 H${d(i)} V96"/></g>
    <g class="r-step" data-step="2"><path class="r-leg" d="M${d(n)} 96 V84 H${d(t)} V96"/></g>
    <g class="r-step" data-step="0"><rect class="r-pooled" x="${d(i)-8}" y="${l-8}" width="16" height="16"/></g>
    <g class="r-step" data-step="3"><line class="r-ci" x1="${d(p)}" x2="${d(r)}" y1="${l}" y2="${l}"/></g>
    <g class="r-step" data-step="2"><circle class="r-within" cx="${d(n)}" cy="${l}" r="9"/></g>
  </svg>`,h=e.descent.legs;return`<figure class="rule-card" aria-labelledby="study-cap">
    ${c}${q()}
    <ul class="rule-legend">
      <li>${w("square")}<span>Paper-style pooled odds ratio, empty rows dropped: <strong class="figure">${s.value}</strong></span></li>
      <li>${w("leg")}<span>Right leg: ${y(M(h[0].name))}, factor <span class="figure">${h[0].value}</span> (${h[0].ci[0]} to ${h[0].ci[1]})</span></li>
      <li>${w("leg")}<span>Left leg: ${y(M(h[1].name))}, factor <span class="figure">${h[1].value}</span> (${h[1].ci[0]} to ${h[1].ci[1]})</span></li>
      <li>${w("ring")}<span>Within each mutation, all PBT rows kept: <strong class="figure">${o.value}</strong>, 95% project-cluster interval ${o.ci[0]} to ${o.ci[1]}</span></li>
      <li>${w("total")}<span>Upper bracket, both legs together: <code>R_total</code> <span class="figure">${e.descent.total.value}</span> (${e.descent.total.ci[0]} to ${e.descent.total.ci[1]})</span></li>
      <li>${w("ref")}<span>Dashed marks: the paper's ${g[0].value} on all 40 projects and half of it, ${g[1].value}. The heavy line is 1, no difference.</span></li>
    </ul>
    <div class="play-row">
      <button id="play" type="button">Play the descent</button>
      <button id="pause" type="button" disabled>Pause</button>
      <button id="reset" type="button">Reset</button>
      <span id="playstate" class="state" aria-live="polite">Showing the whole descent</span>
    </div>
    <figcaption id="study-cap">The 32 held-out projects on a log scale: the pooled odds ratio under the paper's setup, the within-mutation odds ratio under ours, and the two setup changes between them. The paper's value on all 40 projects is a reference.</figcaption>
  </figure>`}function U(e,a){return`<figure class="rule-card fig21-card" aria-labelledby="fig21-cap">
    ${a}
    <p id="fig21-title" class="table-title">Fig. 21 counts recomputed from the released data, all 40 projects, the paper's coding</p>
    <div class="scroll-region" role="region" aria-labelledby="fig21-title" tabindex="0">
      <table id="fig21" class="fig21" aria-labelledby="fig21-title">
        <thead><tr><th scope="col">Test kind</th><th scope="col">Caught</th><th scope="col">Not caught</th></tr></thead>
        <tbody>${e.fig21.rows.map(s=>`<tr><th scope="row">${y(s.name)}</th><td>${s.caught}</td><td>${s.not_caught}</td></tr>`).join("")}</tbody>
      </table>
    </div>
    <figcaption id="fig21-cap">Saved example: the paper's two-by-two table, recounted from the released CSV. Each cell equals the printed one.</figcaption>
  </figure>`}function W(e){return`<p class="claim">${j(e.text)} <span class="cid">${e.id}, ${y(e.label)}</span></p>`}function z(e,a,s){const i=(t,p)=>{const r=v(t.value),g=t.ci?`<line class="r-ci" style="stroke:var(${p==="sel"?"--accent":"--ink"})" x1="${d(v(t.ci[0]))}" x2="${d(v(t.ci[1]))}" y1="50" y2="50"/>`:"",l=t.comparison==="within each mutation"?`<circle class="r-${p}-ring" cx="${d(r)}" cy="50" r="9"/>`:`<rect class="r-${p}" x="${d(r)-8}" y="42" width="16" height="16"/>`;return g+l},n=e.cases.filter(t=>t.id!==a.id&&t.id!==s.id).map(t=>`<line class="r-other" x1="${d(v(t.value))}" x2="${d(v(t.value))}" y1="36" y2="64"/>`).join("");return`<svg class="rule-svg" viewBox="0 0 ${b} 100" role="img" aria-label="Log rule with the selected setting at ${a.value} and the compared setting at ${s.value}">
    ${R(14,86)}<line class="r-axis" x1="${x}" x2="${b-x}" y1="50" y2="50"/>${n}${i(s,"cmp")}${i(a,"sel")}</svg>${q()}`}function k(e){return`${e.cohort}, ${e.comparison}, ${e.coding}`}function J(e){const a=new Map(e.claims.map(t=>[t.id,t])),s=t=>W(a.get(t)),o=new Map(e.cases.map(t=>[t.id,t])),i=t=>j(a.get(t).text),n=["All 40 projects","32 held-out projects"].map(t=>{const p=e.cases.filter(r=>r.cohort===t).map(r=>`<li><label for="case-${r.id}">
      <input type="radio" name="case" id="case-${r.id}" value="${r.id}">
      <span class="case-name">${y(r.comparison)}<small>${y(r.coding)}</small></span>
      <span class="case-value">${r.value}</span></label></li>`).join("");return`<div class="case-group" role="group" aria-labelledby="g-${t.split(" ")[0]}"><h3 id="g-${t.split(" ")[0]}">${t}</h3><ul class="case-list">${p}</ul></div>`}).join("");m.innerHTML=`
  <div class="wrap">
    <header class="hero">
      <h1>How often does a property-based test catch a mutation, compared with a unit test?</h1>
      <div>
        <p class="lede">Ravi and Coblenz asked how good property-based tests are at finding bugs. They ran mutation testing on the test suites of Python projects that use Hypothesis and counted how often a property-based test (PBT) and a unit test catch a mutation. We started from their released data and first asked whether they give back the numbers the paper prints.</p>
        <h2 class="setting-label">Reproduction, all 40 projects with the paper's coding</h2>
        <p>${i("C1")}</p>
        <p class="control">Control: the unit tests, counted in the same table. ${i("C2")}</p>
        <div class="hero-actions"><a class="button primary" href="#bench">Compare settings</a></div>
      </div>
      ${U(e,`<div class="finding" aria-hidden="true">
          <div><span class="figure">${o.get("all40-paper-coverage").value}</span><span class="what">coverage-adjusted PBT odds ratio, as printed</span></div>
          <div><span class="figure">${a.get("C1").display_values.find(t=>t.includes(","))}</span><span class="what">test-by-mutation pairs, as in Fig. 21</span></div>
        </div>`)}
    </header>

    <section class="statements" aria-label="What this study did">
      <div class="stack-grid">
        <div><h2>Replicated, Table 2 counts on the 32 held-out projects</h2><p>${i("C15")}</p></div>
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
            <div><span class="figure">${o.get(e.descent.from).value}</span><span class="what">pooled, the paper's setup</span></div>
            <div><span class="figure within">${o.get(e.descent.to).value}</span><span class="what">within each mutation, all PBT rows kept</span></div>
          </div>
          <p>${i("C4")}</p>
          <p>${i("C5")}</p>
          <p>${i("C6")}</p>
          <p>${i("C8")}</p>
        </div>
        ${D(e,o)}
      </div>
    </section>

    <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
      <h2 id="bench-h">Setting bench</h2>
      <p class="bench-intro">Each row is one way of counting the same released data: which projects, what happens to the PBT rows with an empty <code>unit</code> value, and whether tests are pooled over all mutations or compared within each mutation.</p>
      <div class="bench-grid">
        <fieldset><legend>Choose a setting</legend>${n}</fieldset>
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
              <select id="compare">${e.cases.map(t=>`<option value="${t.id}">${y(k(t))}: ${t.value}</option>`).join("")}</select>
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
        ${s("C20")}
        <p>Their headline comparison counts, over every test and mutation, how often PBTs and unit tests catch a mutation, and fits a logistic model that adjusts for each project's coverage. Fig. 21 of the paper gives the counts as a two-by-two table.</p>
      </div></details>
      <details id="d-repro"><summary>Reproduction: how close we came</summary><div class="disc-body">
        <h3>All 40 projects, the paper's coding</h3>
        ${s("C1")}${s("C2")}
        <p>The table of these counts is the saved example at the top of the page.</p>
        ${s("C3")}${s("C11")}
        <h3>All 40 projects, empty rows kept: the Table 4 categories</h3>
        ${s("C12")}
        <h3>Table 2 counts, 32 held-out projects</h3>
        ${s("C15")}
        <h3>Table 2 counts, 8-project development slice</h3>
        ${s("C16")}
      </div></details>
      <details id="d-ext"><summary>Extension: what we measured</summary><div class="disc-body">
        <h3>32 held-out projects</h3>
        ${s("C4")}${s("C5")}${s("C6")}${s("C7")}${s("C8")}${s("C10")}${s("C13")}${s("C14")}
        <h3>All 40 projects, both codings</h3>
        ${s("C9")}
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
        ${s("C19")}${s("C21")}
        <p>The within-mutation estimate and the paper's corpus-wide average answer different questions. The first asks whether a PBT beats a unit test on the same mutation; the second asks how often each kind of test catches a mutation across the whole study. Neither result says the paper's arithmetic is wrong: its printed numbers reproduce with its own setup.</p>
      </div></details>
      <details id="d-evidence"><summary>Evidence and checks</summary><div class="disc-body">
        <h3>Independent checks of the sealed run</h3>
        ${s("C17")}${s("C18")}
        <h3>Every claim on this page</h3>
        <div class="scroll-region" role="region" aria-label="All claims with labels and evidence" tabindex="0">
          <table class="claims-table"><caption>Claims from <code>claims.json</code>, with their evidence label and the files behind them</caption>
            <thead><tr><th scope="col">Claim</th><th scope="col">Label</th><th scope="col">Evidence</th></tr></thead>
            <tbody>${e.claims.map(t=>`<tr><td>${t.id}</td><td>${y(t.label)}</td><td>${t.evidence_view.map(p=>`<code>${y(p)}</code>`).join("<br>")}</td></tr>`).join("")}</tbody>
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
  </div>`,K(e),Y(e,o,a)}function K(e){const a=[...m.querySelectorAll(".r-step")],s=m.querySelector("#play"),o=m.querySelector("#pause"),i=m.querySelector("#reset"),n=m.querySelector("#playstate"),t=["the pooled value",`right leg, factor ${e.descent.legs[0].value}`,`left leg, factor ${e.descent.legs[1].value}`,"the interval and the whole bracket"],p=l=>a.forEach(c=>c.classList.toggle("off",Number(c.dataset.step)>l)),r=new N(t.length,900,l=>{p(l),n.textContent=`Showing ${t[l]}`},l=>{o.disabled=l!=="playing",s.disabled=l==="playing",l==="paused"&&(n.textContent="Paused"),l==="done"&&(n.textContent="Done: the whole descent is shown")}),g=()=>{const l=P.matches;s.hidden=l,o.hidden=l,i.hidden=l,l&&(p(t.length-1),n.textContent="Showing the whole descent")};g(),P.addEventListener("change",g),s.addEventListener("click",()=>{r.jump(0),n.textContent="Playing",r.play()}),o.addEventListener("click",()=>r.pause()),i.addEventListener("click",()=>{r.reset(),p(t.length-1),n.textContent="Showing the whole descent"})}function Y(e,a,s){const o=new Set(e.cases.map(c=>c.id)),i=F(L,{selected:e.descent.to,compared:e.descent.from});let n=o.has(i.selected)?i.selected:e.descent.to,t=o.has(i.compared)?i.compared:e.descent.from;const p=m.querySelector("#compare"),r=c=>m.querySelector(`#${c}`),g=(c,h)=>e.relations.find(u=>u.pair[0]===c&&u.pair[1]===h||u.pair[0]===h&&u.pair[1]===c),l=()=>{const c=a.get(n),h=a.get(t),u=s.get(c.claim),C=s.get(h.claim);r("sel-heading").textContent=`Selected: ${k(c)}`,r("sel-value").textContent=c.ci?`${c.value} (${c.ci[0]} to ${c.ci[1]})`:c.value,r("sel-rule").innerHTML=z(e,c,h),r("sel-claim").innerHTML=`${j(u.text)} <span class="cid">${u.id}</span>`,r("sel-label").textContent=u.label,r("sel-evidence").innerHTML=u.evidence_view.map(S=>`<li><code>${y(S)}</code></li>`).join(""),r("cmp-heading").textContent=`Compared: ${k(h)}, ${h.value}`,r("cmp-claim").innerHTML=`${j(C.text)} <span class="cid">${C.id}</span>`;const T=g(n,t);r("relation").innerHTML=n===t?"<p>Both choices are the same setting. Pick a different one to compare.</p>":T?`<h4>What the claims say about this pair</h4>${T.claims.map(S=>`<p>${j(s.get(S).text)} <span class="cid">${S}</span></p>`).join("")}`:"<p>No claim relates these two settings directly. Both values come from the same sealed run and sit on the same rule; their ratio is not one of the claims, so it is not shown.</p>";const f=m.querySelector(`#case-${n}`);f&&(f.checked=!0),p.value=t,V(L,{selected:n,compared:t})};m.querySelectorAll('input[name="case"]').forEach(c=>c.addEventListener("change",()=>{n=c.value,l()})),p.addEventListener("change",()=>{t=p.value,l()}),r("export").addEventListener("click",()=>{const c=a.get(n),h=a.get(t),u=n===t?void 0:g(n,t),C=f=>({case:f.id,setting:k(f),value:f.value,ci:f.ci??null,claim:f.claim,evidence:`${e.run}#${f.at}`}),T=[...new Set([c.claim,h.claim,...u?u.claims:[]])].sort();_("pbt-setting-comparison.json",{kind:"setting comparison",selected:C(c),compared:C(h),relation_claims:u?u.claims:[]},e,T),r("export-note").textContent="Saved pbt-setting-comparison.json. Check it with website/tools/check_export.py."}),l()}async function H(){$.setAttribute("aria-busy","true"),$.textContent="Loading saved results",E.hidden=!0,m.hidden=!0;try{const e=await O();if(!Array.isArray(e.cases)||!e.descent||!e.fig21)throw new Error("unexpected data shape");J(e),m.hidden=!1,m.setAttribute("data-ready",""),$.setAttribute("aria-busy","false"),$.textContent=""}catch{$.setAttribute("aria-busy","false"),$.textContent="",E.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{H()});H();
