import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Arm = "raw" | "standardized";
interface Bench extends StudyData {
  datasets: string[];
  pairs: string[];
  seeds: number[];
  target_pair: string;
  paper_closest_pair: string;
  arms: Record<Arm, Record<string, { values: Record<string, number>; ranks: Record<string, number> }>>;
  sources: Record<Arm, string>;
}

const PREF_KEY = "study-129-bench";
const NAMES: Record<string, string> = { MNIST: "MNIST", EMNIST: "EMNIST", FashionMNIST: "Fashion-MNIST", KMNIST: "KMNIST", USPS: "USPS" };
const ARMS: Arm[] = ["raw", "standardized"];
const ARM_LABEL: Record<Arm, string> = { raw: "raw pixels", standardized: "standardized" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const pairName = (p: string) => p.split("-").map((d) => NAMES[d] ?? d).join(" and ");
const pairKey = (a: string, b: string, pairs: string[]) => (pairs.includes(`${a}-${b}`) ? `${a}-${b}` : `${b}-${a}`);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

function triangle(d: Bench, arm: Arm, seed: number, chosen: string, compare?: string): HTMLTableElement {
  const t = el("table", { class: "triangle" });
  t.append(el("caption", { class: "visually-hidden" }, `Rank of each pair, ${ARM_LABEL[arm]}, seed ${seed}`));
  const head = el("tr");
  head.append(el("td", { class: "corner" }));
  d.datasets.slice(0, -1).forEach((c) => head.append(el("th", { scope: "col" }, NAMES[c])));
  t.appendChild(el("thead")).append(head);
  const body = t.appendChild(el("tbody"));
  d.datasets.slice(1).forEach((r, ri) => {
    const tr = body.appendChild(el("tr"));
    tr.append(el("th", { scope: "row" }, NAMES[r]));
    d.datasets.slice(0, -1).forEach((c, ci) => {
      if (ci > ri) { tr.append(el("td", { class: "blank" })); return; }
      const key = pairKey(c, r, d.pairs);
      const cls = key === chosen ? "cell on" : key === compare ? "cell cmp" : "cell";
      tr.append(el("td", { class: cls }, String(d.arms[arm][String(seed)].ranks[key])));
    });
  });
  return t;
}

function slopeChart(d: Bench, seed: number, chosen: string, compare: string): SVGSVGElement {
  const ns = "http://www.w3.org/2000/svg";
  const W = 600, H = 420, top = 28, rowH = 36, xl = 230, xr = 450;
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("role", "img");
  const r = d.arms.raw[String(seed)].ranks, s = d.arms.standardized[String(seed)].ranks;
  svg.setAttribute("aria-label", `Seed ${seed}: ${pairName(chosen)} rank ${r[chosen]} on raw pixels and ${s[chosen]} standardized; ${pairName(compare)} rank ${r[compare]} and ${s[compare]}.`);
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const n = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    if (text) n.textContent = text;
    svg.append(n);
    return n;
  };
  const y = (rank: number) => top + 16 + (rank - 1) * rowH;
  add("text", { x: xl, y: 14, class: "axis-title", "text-anchor": "middle" }, "raw pixels");
  add("text", { x: xr, y: 14, class: "axis-title", "text-anchor": "middle" }, "standardized");
  for (let k = 1; k <= 10; k++) add("line", { x1: xl, x2: xr, y1: y(k), y2: y(k), class: "grid" });
  const order = [...d.pairs].sort((a, b) => (a === chosen ? 1 : a === compare ? 0.5 : 0) - (b === chosen ? 1 : b === compare ? 0.5 : 0));
  for (const p of order) {
    const cls = p === chosen ? "route on" : p === compare ? "route cmp" : "route";
    add("line", { x1: xl, y1: y(r[p]), x2: xr, y2: y(s[p]), class: cls });
    add("circle", { cx: xl, cy: y(r[p]), r: 4, class: cls });
    add("circle", { cx: xr, cy: y(s[p]), r: 4, class: cls });
    const lab = p === chosen || p === compare ? "label strong" : "label";
    add("text", { x: xl - 10, y: y(r[p]) + 4, "text-anchor": "end", class: lab }, `${r[p]}  ${pairName(p).replace(" and ", "/")}`);
    add("text", { x: xr + 10, y: y(s[p]) + 4, class: lab }, `${s[p]}`);
  }
  return svg;
}

function render(data: StudyData): void {
  const d = data as Bench;
  const prefs = readPrefs(PREF_KEY, { pair: d.target_pair, compare: d.paper_closest_pair, seed: d.seeds[0] });
  const state = {
    pair: d.pairs.includes(prefs.pair) ? prefs.pair : d.target_pair,
    compare: d.pairs.includes(prefs.compare) ? prefs.compare : d.paper_closest_pair,
    seed: d.seeds.includes(Number(prefs.seed)) ? Number(prefs.seed) : d.seeds[0],
  };
  if (state.compare === state.pair) state.compare = d.pairs.find((p) => p !== state.pair)!;

  $("#hero-seed").textContent = String(d.seeds[0]);
  $("#hero-triangle").replaceChildren(triangle(d, "standardized", d.seeds[0], d.target_pair, d.paper_closest_pair));

  const list = $("#pair-list");
  const buttons = d.pairs.map((p) => {
    const b = el("button", { type: "button", "data-pair": p, "aria-pressed": "false" }, pairName(p));
    b.addEventListener("click", () => { state.pair = p; if (state.compare === p) state.compare = d.pairs.find((q) => q !== p)!; update(); });
    list.appendChild(el("li")).append(b);
    return b;
  });
  const radios = $("#seed-radios");
  d.seeds.forEach((s) => {
    const id = `seed-${s}`;
    const input = el("input", { type: "radio", name: "seed", id, value: String(s) });
    input.addEventListener("change", () => { state.seed = s; update(); });
    const wrap = el("div", { class: "seed" });
    wrap.append(input, el("label", { for: id }, String(s)));
    radios.append(wrap);
  });
  const compare = $<HTMLSelectElement>("#compare");
  compare.addEventListener("change", () => { state.compare = compare.value; update(); });

  const playState = $("#playstate");
  const playback = new Playback(d.seeds.length, 1200, (i) => { state.seed = d.seeds[i]; update(); }, (s) => { playState.textContent = s; });
  $("#play").addEventListener("click", () => playback.play());
  $("#pause").addEventListener("click", () => playback.pause());
  const applyMotion = () => {
    $("#play").hidden = reducedMotion.matches;
    $("#pause").hidden = reducedMotion.matches;
    $("#motion-note").hidden = !reducedMotion.matches;
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();

  $("#export").addEventListener("click", () => {
    const side = (p: string) => ({
      name: p,
      ...Object.fromEntries(ARMS.map((a) => [a, Object.fromEntries(d.seeds.map((s) => [String(s), { rank: d.arms[a][String(s)].ranks[p], otdd: d.arms[a][String(s)].values[p] }]))])),
    });
    downloadJson(`pair-record-${state.pair}-vs-${state.compare}.json`, { seed: state.seed, pair: side(state.pair), compare: side(state.compare), sources: d.sources, setting: "test splits, 1000 images per dataset, entreg 0.1, lambda_y 1" }, d, ["C1", "C3", "C5", "C9"]);
  });

  function update(): void {
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.pair === state.pair)));
    (document.getElementById(`seed-${state.seed}`) as HTMLInputElement).checked = true;
    compare.replaceChildren(...d.pairs.filter((p) => p !== state.pair).map((p) => el("option", { value: p }, pairName(p))));
    compare.value = state.compare;
    $("#chart-cap").textContent = `Rank of every pair on seed ${state.seed}, raw pixels (left) against standardized (right). Green: ${pairName(state.pair)}. Dark: ${pairName(state.compare)}.`;
    $("#chart").replaceChildren(slopeChart(d, state.seed, state.pair, state.compare));

    const r = (a: Arm, p: string, s = state.seed) => d.arms[a][String(s)].ranks[p];
    const shift = r("standardized", state.pair) - r("raw", state.pair);
    $("#result").textContent = `${pairName(state.pair)}, seed ${state.seed}: rank ${r("raw", state.pair)} on raw pixels, rank ${r("standardized", state.pair)} standardized (shift ${shift > 0 ? "+" : ""}${shift}).`;

    const table = el("table", { class: "evidence-rows" });
    table.append(el("caption", { class: "visually-hidden" }, "Ranks of the chosen and compared pair on every seed"));
    const head = el("tr");
    ["Pair", "Setting", ...d.seeds.map((s) => `Seed ${s}`)].forEach((h) => head.append(el("th", { scope: "col" }, h)));
    table.appendChild(el("thead")).append(head);
    const body = table.appendChild(el("tbody"));
    for (const p of [state.pair, state.compare]) {
      for (const a of ARMS) {
        const tr = body.appendChild(el("tr", { class: p === state.pair ? "row-on" : "" }));
        tr.append(el("th", { scope: "row" }, pairName(p)), el("td", {}, ARM_LABEL[a]));
        d.seeds.forEach((s) => tr.append(el("td", { class: s === state.seed ? "cur" : "" }, String(r(a, p, s)))));
      }
    }
    $("#evidence-table").replaceChildren(table);
    const ids = state.pair === d.target_pair ? "C1, C3 and C7" : state.pair === d.paper_closest_pair ? "C3 and C5" : "C4";
    $("#evidence-claims").textContent = `Source rows: ${d.sources.raw} and ${d.sources.standardized} (lambda_y 1). Claims that cover this pair: ${ids}.`;
    writePrefs(PREF_KEY, state);
  }
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch (err) {
    console.warn("saved results not shown:", err);
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
