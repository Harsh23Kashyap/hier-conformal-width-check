import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface MethodRow { coverage: number; width: number }
interface Draw { seed: number; intercept: number; slope: number; n_trials: number; methods: Record<string, MethodRow> }
interface Claim { id: string; text: string; label: string; evidence: string[]; display_values: string[] }
interface Site extends StudyData {
  claims: Claim[];
  methods: string[];
  draws: Draw[];
  references: Record<"table1" | "notebook" | "ours", Record<string, string>>;
  band: { low: string; high: string };
  draws_source: { path: string; sha256: string };
}

const PREFS_KEY = "study-017-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVGNS = "http://www.w3.org/2000/svg";

const el = <K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] => {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
};
const fmt = (x: number) => x.toFixed(4);

function claimBlock(data: Site, id: string): HTMLElement {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  const p = el("p", { class: "claim", "data-claim": id });
  p.append(el("span", { class: "claim-id" }, id), " ", c.text, " ", el("span", { class: "label" }, `(${c.label})`));
  return p;
}

function section(title: string, ...body: (Node | string)[]): HTMLElement {
  const s = el("section");
  s.append(el("h3", {}, title), ...body);
  return s;
}

function disclosure(title: string, ...sections: HTMLElement[]): HTMLElement {
  const d = el("details");
  d.append(el("summary", {}, title), ...sections);
  return d;
}

function para(text: string): HTMLElement { return el("p", {}, text); }

function ruler(data: Site, selected: number): SVGSVGElement {
  const widths = data.draws.map((d) => d.methods.HCP.width);
  const refs = [Number(data.references.table1.HCP), Number(data.references.notebook.HCP)];
  const lo = Math.min(...widths, ...refs) - 0.1;
  const hi = Math.max(...widths, ...refs) + 0.1;
  const W = 640, H = 120, pad = 16;
  const x = (v: number) => pad + ((v - lo) / (hi - lo)) * (W - 2 * pad);
  const svg = document.createElementNS(SVGNS, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-labelledby", "ruler-title");
  const title = document.createElementNS(SVGNS, "title");
  title.id = "ruler-title";
  title.textContent = `Mean HCP interval width for each of ${data.draws.length} training draws, with the Table 1 and released notebook values as posts`;
  svg.append(title);
  const add = (tag: string, attrs: Record<string, string | number>) => {
    const n = document.createElementNS(SVGNS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    svg.append(n);
    return n;
  };
  add("rect", { x: x(Number(data.band.low)), y: 28, width: x(Number(data.band.high)) - x(Number(data.band.low)), height: 64, class: "band" });
  add("line", { x1: pad, x2: W - pad, y1: 92, y2: 92, class: "axis" });
  add("line", { x1: x(refs[0]), x2: x(refs[0]), y1: 8, y2: 112, class: "post" });
  add("line", { x1: x(refs[1]), x2: x(refs[1]), y1: 8, y2: 112, class: "post dashed" });
  data.draws.forEach((d, i) => {
    const sel = i === selected;
    add("line", { x1: x(d.methods.HCP.width), x2: x(d.methods.HCP.width), y1: sel ? 20 : 60, y2: 92, class: sel ? "tick selected" : "tick" });
  });
  return svg;
}

function render(data: Site): void {
  const prefs = readPrefs(PREFS_KEY, { seed: data.draws[0].seed });
  let index = Math.max(0, data.draws.findIndex((d) => d.seed === prefs.seed));
  app.replaceChildren();

  const lead = el("div", { class: "lead" });
  lead.append(
    el("p", { class: "question" }, "Table 1 of the paper reports an HCP interval width of 4.5582 for K=20 groups of N=2 points at alpha 0.2; the authors' released notebook prints 5.4151 for the same setting. We refit the regression on 42 fresh training draws and averaged, to see which value an average lands near."),
    el("h2", {}, "Our 42 training draws, K=20, N=2"),
    claimBlock(data, "C1"),
    claimBlock(data, "C2"),
    el("h2", {}, "Control: the released notebook at seed 1234"),
    claimBlock(data, "C3"),
  );

  const bench = el("section", { class: "bench", "aria-labelledby": "bench-title" });
  bench.append(el("h2", { id: "bench-title" }, "Inspect one training draw"));
  const controls = el("div", { class: "controls" });
  const label = el("label", { for: "seed" }, "Training draw (seed)");
  const select = el("select", { id: "seed" });
  data.draws.forEach((d, i) => select.append(el("option", { value: String(i) }, String(d.seed))));
  const prev = el("button", { type: "button", id: "prev" }, "Previous");
  const next = el("button", { type: "button", id: "next" }, "Next");
  const play = el("button", { type: "button", id: "play", "aria-pressed": "false" }, "Play");
  const reset = el("button", { type: "button", id: "reset" }, "Reset");
  const playstate = el("span", { id: "playstate", class: "muted", "aria-live": "polite" }, "paused");
  const field = el("div", { class: "field" });
  field.append(label, select);
  const buttons = el("div", { class: "buttons" });
  buttons.append(prev, next, play, reset, playstate);
  if (reducedMotion.matches) play.hidden = true;
  controls.append(field, buttons);

  const chart = el("figure", { class: "chart" });
  const chartHost = el("div", { class: "chart-host" });
  const legend = el("ul", { class: "legend" });
  const cap = el("figcaption", {}, `Each tick is one of the ${data.draws.length} training draws at K=20, N=2: mean HCP width over its ${data.draws[0].n_trials} calibration trials. The taller tick is the selected draw.`);
  chart.append(chartHost, legend, cap);

  const summary = el("p", { id: "result", class: "result", "aria-live": "polite" });
  const tableWrap = el("div", { class: "scroll-region", role: "region", "aria-label": "Four methods for the selected draw", tabindex: "0" });
  const table = el("table");
  const exportBtn = el("button", { type: "button", id: "export", class: "primary" }, "Export this draw as JSON");
  const exportNote = el("p", { class: "muted" }, "The file carries the package version, the data sha256 and the claim ids; website/tools/check_export.py checks it against the shipped data and the raw draws.");
  tableWrap.append(table);
  bench.append(controls, chart, summary, tableWrap, exportBtn, exportNote);

  const top = el("div", { class: "first" });
  top.append(lead, bench);

  const draw = () => {
    const d = data.draws[index];
    select.value = String(index);
    chartHost.replaceChildren(ruler(data, index));
    legend.replaceChildren(
      el("li", { class: "k-post" }, `Solid post: Table 1, ${data.references.table1.HCP}`),
      el("li", { class: "k-dash" }, `Dashed post: released notebook, ${data.references.notebook.HCP}`),
      el("li", { class: "k-band" }, `Band: 95% interval of our mean, ${data.band.low} to ${data.band.high}`),
      el("li", { class: "k-tick" }, `Taller tick: seed ${d.seed}, ${fmt(d.methods.HCP.width)}`),
    );
    const w = d.methods.HCP.width;
    const t1 = Number(data.references.table1.HCP), nb = Number(data.references.notebook.HCP);
    const nearer = Math.abs(w - t1) <= Math.abs(w - nb) ? "Table 1" : "the released notebook";
    summary.textContent = `Seed ${d.seed}: HCP width ${fmt(w)} over ${d.n_trials} calibration trials, nearer ${nearer}. Fitted line: intercept ${fmt(d.intercept)}, slope ${fmt(d.slope)}.`;
    const head = el("thead");
    const hr = el("tr");
    ["Method", "Coverage, this draw", "Width, this draw", "Width, our mean of 42", "Width, Table 1", "Width, notebook"].forEach((h) => hr.append(el("th", { scope: "col" }, h)));
    head.append(hr);
    const body = el("tbody");
    for (const m of data.methods) {
      const r = el("tr");
      r.append(el("th", { scope: "row" }, m), el("td", {}, fmt(d.methods[m].coverage)), el("td", {}, fmt(d.methods[m].width)),
        el("td", {}, data.references.ours[m]), el("td", {}, data.references.table1[m]), el("td", {}, data.references.notebook[m]));
      body.append(r);
    }
    tableWrap.setAttribute("aria-label", `Four methods for seed ${d.seed}, means over ${d.n_trials} calibration trials`);
    table.replaceChildren(head, body);
    prev.disabled = index === 0;
    next.disabled = index === data.draws.length - 1;
    writePrefs(PREFS_KEY, { seed: d.seed });
  };

  const playback = new Playback(data.draws.length, 600, (i) => { index = i; draw(); }, (s) => {
    playstate.textContent = s;
    play.textContent = s === "playing" ? "Pause" : "Play";
    play.setAttribute("aria-pressed", String(s === "playing"));
  });
  playback.jump(index);
  select.addEventListener("change", () => playback.jump(Number(select.value)));
  prev.addEventListener("click", () => playback.jump(index - 1));
  next.addEventListener("click", () => playback.jump(index + 1));
  reset.addEventListener("click", () => playback.reset());
  play.addEventListener("click", () => {
    if (play.getAttribute("aria-pressed") === "true") { playback.pause(); return; }
    if (index >= data.draws.length - 1) playback.jump(0);
    playback.play();
  });
  exportBtn.addEventListener("click", () => {
    const d = data.draws[index];
    const methods: Record<string, object> = {};
    for (const m of data.methods) methods[m] = { ...d.methods[m], ours: data.references.ours[m], table1: data.references.table1[m], notebook: data.references.notebook[m] };
    downloadJson(`study-017-draw-${d.seed}.json`, { seed: d.seed, intercept: d.intercept, slope: d.slope, n_trials: d.n_trials, setting: "K=20, N=2, alpha=0.2", methods, draws_source: data.draws_source }, data, ["C1", "C5", "C6"]);
  });

  const statements = el("div", { class: "statements stack-grid" });
  statements.append(
    section("What we replicated", para("The authors' released notebook for the K=20, N=2 simulation, run again from the same seed with a port of its four interval functions. It is checked against the notebook's saved output and against Table 1.")),
    section("What we extended and measured", para("The notebook fits the regression once. We refit it on 42 independent training draws, ran 50 calibration trials on each, and measured the mean interval width of each method against both published values.")),
    section("What the application does", para("It lets you pick any of the 42 training draws, read its four-method coverage and width beside Table 1, the notebook and our mean, and export that row with provenance for the bundled checker.")),
  );

  const paper = disclosure("The paper: inference for a new group of hierarchical data",
    section("What it set out to do", para("Lee, Barber and Willett ask how to build a prediction interval for a new observation from a new group when the data come in groups: points inside a group are related, and the groups are exchangeable. Standard split conformal prediction assumes every point is exchangeable, which grouped data break.")),
    section("The method in plain terms", para("Hierarchical conformal prediction (HCP) splits the groups, fits a regression on one half, and scores the residuals of the other half. Each calibration group gets equal total weight, so a group with more points does not count more, and the interval is a weighted quantile of those scores. Theorem 1 gives coverage at least 1 minus alpha in finite samples. The paper compares HCP with three baselines: Pooling CDFs (averaging within-group distribution functions, which under-covers when there are few groups), Double Conformal (two nested quantiles, valid but conservative) and Subsampling Once (one random point per group, valid but variable).")),
    section("The setting we checked", para("Section 2.4 of the paper, the K=20, N=2 simulation at alpha 0.2: 20 groups of 2 points, half used to fit and half to calibrate.")),
  );

  const repro = disclosure("Reproduction: the released notebook at seed 1234",
    claimBlock(data, "C3"), claimBlock(data, "C4"),
    para("Table 1 widths were not reproduced by the replay. The notebook fits the regression once, outside its trial loop, and that single fit is the suspected source of the gap. The extension below tests this."),
  );

  const ext = disclosure("Extension: 42 independent training draws, K=20, N=2",
    section("HCP width over the 42 draws", claimBlock(data, "C1"), claimBlock(data, "C2"), claimBlock(data, "C9")),
    section("The three baselines over the same 42 draws", claimBlock(data, "C5"), claimBlock(data, "C6")),
    section("Mechanism and ordering over the same 42 draws", claimBlock(data, "C7"), claimBlock(data, "C8"),
      para("The protocol did not fix two definitions. The corrected between-draw sd uses divisor n for the within-draw variance; with n minus 1 the threshold still holds. The ordering count includes the Pooling CDFs coverage clause from BASELINE_FIDELITY.md.")),
  );

  const checks = disclosure("Checks on the extension", claimBlock(data, "C10"));

  const limits = disclosure("Methods and limits",
    para(`Each training draw refits the regression on fresh training groups, then runs ${data.draws[0].n_trials} calibration trials on one fixed set of test points, scoring coverage analytically as the notebook does. The ${data.draws.length} seeds, ${data.draws[0].seed} to ${data.draws[data.draws.length - 1].seed}, were fixed in a sealed protocol before the run.`),
    para("The 0.25 equivalence margin was our choice. Because the 95% interval of our mean excludes the Table 1 value, the margin is what makes the verdict supported. The remaining gap could come from a different refit scheme, test set or seed policy in the authors' unreleased Table 1 run; this study cannot tell those apart."),
    section("Not run: the K=100, N=5 row of Table 1", claimBlock(data, "C11")),
  );

  const evidence = disclosure("Evidence behind each claim");
  const list = el("ul", { class: "evidence" });
  for (const c of data.claims) {
    const li = el("li");
    li.append(el("span", { class: "claim-id" }, c.id), ` ${c.label}: `, el("code", {}, c.evidence.join(", ")));
    list.append(li);
  }
  evidence.append(list, para(`Shipped data sha256: ${data.data_sha256}. Package version ${data.package_version}.`));

  const sources = disclosure("Sources and licenses");
  const sl = el("ul");
  const paperLink = el("a", { href: "https://arxiv.org/abs/2306.06342" }, "arXiv 2306.06342v4");
  const codeLink = el("a", { href: "https://github.com/rebeccawillett/Distribution-free-inference-with-hierarchical-data" }, "rebeccawillett/Distribution-free-inference-with-hierarchical-data");
  const li1 = el("li"); li1.append("Paper: Lee, Barber and Willett, \"Distribution-free inference with hierarchical data\", ", paperLink, ".");
  const li2 = el("li"); li2.append("Code: ", codeLink, " at commit 8ac427c, MIT License. Our port in src/hcp.py keeps that notice.");
  sl.append(li1, li2, el("li", {}, "Fonts are the reader's system fonts; no font files are shipped."));
  sources.append(sl);

  app.append(top, statements, paper, repro, ext, checks, limits, evidence, sources);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = (await loadData()) as Site;
    if (!Array.isArray(data.draws) || data.draws.length === 0) throw new Error("no draws");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
