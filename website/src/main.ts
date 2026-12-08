import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Method = "cascade" | "oneshot" | "unique" | "frozen";
interface Pick { seed: number; cf: number; speedup: number }
interface Case {
  id: string; device: string; kernel: string; oracle_cf: number;
  ladder: Record<string, number>;
  geomean: Record<Method, number>;
  picks: Record<Method, Pick[]>;
}
interface Data extends StudyData { cases: Case[]; case_claim_ids: string[] }

const PREFS_KEY = "coarsening-cascade-prefs";
const SAVED_CASE = "Cypress/mriQ";
const CFS = [1, 2, 4, 8, 16, 32];
const NAMES: Record<Method, string> = { cascade: "Cascade", oneshot: "One-shot classifier", unique: "Unique Model", frozen: "Frozen cascade" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const f3 = (x: number) => x.toFixed(3);
const svgNs = "http://www.w3.org/2000/svg";
let playback: Playback | undefined;

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, text?: string): SVGElementTagNameMap[K] {
  const node = document.createElementNS(svgNs, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function geomean(xs: number[]): number {
  return Math.exp(xs.reduce((s, x) => s + Math.log(x), 0) / xs.length);
}

function drawLadder(c: Case, other: Method, lit: number): void {
  const svg = document.querySelector<SVGSVGElement>("#ladder")!;
  [...svg.querySelectorAll(":scope > :not(title):not(desc)")].forEach((n) => n.remove());
  const W = 640, left = 56, right = 24, top = 16, plotH = 200;
  const rungs = CFS.filter((cf) => String(cf) in c.ladder);
  const ys = rungs.map((cf) => c.ladder[String(cf)]);
  const yMax = Math.max(1.2, ...ys) * 1.08;
  const x = (cf: number) => left + (Math.log2(cf) / 5) * (W - left - right);
  const y = (v: number) => top + plotH - (v / yMax) * plotH;
  const step = yMax > 2.4 ? 1 : 0.5;
  for (let v = 0; v <= yMax; v += step) {
    svg.append(el("line", { class: "grid", x1: left, x2: W - right, y1: y(v), y2: y(v) }));
    svg.append(el("text", { x: left - 8, y: y(v) + 4, "text-anchor": "end" }, v.toFixed(1)));
  }
  svg.append(el("line", { class: "base", x1: left, x2: W - right, y1: y(1), y2: y(1) }));
  svg.append(el("line", { class: "axis", x1: left, x2: W - right, y1: top + plotH, y2: top + plotH }));
  for (const cf of CFS) svg.append(el("text", { x: x(cf), y: top + plotH + 18, "text-anchor": "middle" }, `x${cf}`));
  svg.append(el("path", { class: "curve", d: rungs.map((cf, i) => `${i ? "L" : "M"}${x(cf)},${y(c.ladder[String(cf)])}`).join(" ") }));
  rungs.forEach((cf) => svg.append(el("circle", { class: cf <= lit ? "rung lit" : "rung", cx: x(cf), cy: y(c.ladder[String(cf)]), r: 4 })));
  if (String(c.oracle_cf) in c.ladder) svg.append(el("circle", { class: "oracle", cx: x(c.oracle_cf), cy: y(c.ladder[String(c.oracle_cf)]), r: 9 }));
  const rows: [Method, string, number][] = [["cascade", "cascade", 262], [other, "other", 300]];
  for (const [m, cls, ry] of rows) {
    svg.append(el("text", { class: `lab-${cls}`, x: 4, y: ry + 4 }, m === "cascade" ? "cascade" : m === "oneshot" ? "one-shot" : m));
    c.picks[m].forEach((p, i) => {
      const dx = (i - 2) * 4;
      svg.append(el("line", { class: `t-${cls}`, x1: x(p.cf) + dx, x2: x(p.cf) + dx, y1: ry - 10, y2: ry + 10 }));
    });
  }
  const desc = svg.querySelector("desc")!;
  desc.textContent = `${c.kernel} on ${c.device}. Measured speedup per factor: ${rungs.map((cf) => `x${cf} ${f3(c.ladder[String(cf)])}`).join(", ")}. Oracle factor x${c.oracle_cf}. Cascade chose ${c.picks.cascade.map((p) => "x" + p.cf).join(", ")}; ${NAMES[other]} chose ${c.picks[other].map((p) => "x" + p.cf).join(", ")}.`;
}

function renderCase(data: Data, c: Case, other: Method): void {
  playback?.reset();
  drawLadder(c, other, 0);
  const table = document.querySelector<HTMLTableElement>("#evidence-table")!;
  const head = `<caption class="muted">${c.kernel} on ${c.device}; oracle factor x${c.oracle_cf}</caption><thead><tr><th scope="col">Seed</th><th scope="col">${NAMES.cascade}</th><th scope="col">${NAMES[other]}</th></tr></thead>`;
  const rows = c.picks.cascade.map((p, i) => `<tr><th scope="row">${p.seed}</th><td class="num">x${p.cf}, ${f3(p.speedup)}</td><td class="num">x${c.picks[other][i].cf}, ${f3(c.picks[other][i].speedup)}</td></tr>`).join("");
  const foot = `<tr><th scope="row">Geomean</th><td class="num">${f3(c.geomean.cascade)}</td><td class="num">${f3(c.geomean[other])}</td></tr>`;
  table.innerHTML = `${head}<tbody>${rows}${foot}</tbody>`;
  const ratio = c.geomean.cascade / c.geomean[other];
  const verdict = Math.abs(Math.log(ratio)) < 1e-9 ? "the same speedup" : ratio > 1 ? "a faster kernel" : "a slower kernel";
  document.querySelector("#compare")!.textContent = `Cascade over ${NAMES[other].toLowerCase().replace("unique model", "Unique Model")} on this case: ratio ${f3(ratio)}, so the cascade gave ${verdict}. One case out of 51; the pooled ratio and its interval are in the extension section.`;
  document.querySelector("#playstate")!.textContent = "ready";
  void data;
}

function render(data: Data): void {
  const prefs = readPrefs(PREFS_KEY, { caseId: SAVED_CASE, other: "oneshot" as Method });
  const caseSel = document.querySelector<HTMLSelectElement>("#case-select")!;
  const otherSel = document.querySelector<HTMLSelectElement>("#compare-select")!;
  caseSel.innerHTML = "";
  for (const device of ["Kepler", "Cypress", "Tahiti"]) {
    const group = document.createElement("optgroup");
    group.label = device;
    data.cases.filter((c) => c.device === device).forEach((c) => group.append(new Option(`${c.kernel} on ${c.device}`, c.id)));
    caseSel.append(group);
  }
  const byId = new Map(data.cases.map((c) => [c.id, c]));
  caseSel.value = byId.has(prefs.caseId) ? prefs.caseId : SAVED_CASE;
  otherSel.value = ["oneshot", "unique", "frozen"].includes(prefs.other) ? prefs.other : "oneshot";

  const saved = byId.get(SAVED_CASE)!;
  document.querySelector("#saved-example")!.textContent = `Saved case: ${saved.kernel} on ${saved.device}. The cascade climbed to x${saved.picks.cascade[0].cf} on seed 0 and averaged ${f3(saved.geomean.cascade)} across 5 seeds; the one-shot classifier jumped to x${saved.picks.oneshot[0].cf} and averaged ${f3(saved.geomean.oneshot)}. The oracle factor is x${saved.oracle_cf}.`;

  const current = () => ({ c: byId.get(caseSel.value)!, other: otherSel.value as Method });
  const update = () => {
    const { c, other } = current();
    writePrefs(PREFS_KEY, { caseId: c.id, other });
    renderCase(data, c, other);
  };
  caseSel.onchange = update;
  otherSel.onchange = update;

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  playBtn.hidden = reducedMotion.matches;
  playback = new Playback(6, 700, (i) => {
    const { c, other } = current();
    const stop = c.picks.cascade[0].cf;
    const cf = Math.min(2 ** i, stop);
    drawLadder(c, other, cf);
    playState.textContent = cf >= stop ? `seed 0 stopped at x${stop}` : `seed 0 at x${cf}, climbing`;
  }, (s) => {
    playBtn.textContent = s === "playing" ? "Pause" : s === "done" ? "Replay" : "Step through the cascade";
    if (s !== "playing") playState.textContent = s === "done" ? playState.textContent : "paused";
  });
  playBtn.onclick = () => {
    if (playBtn.textContent === "Pause") playback!.pause();
    else { if (playBtn.textContent === "Replay") playback!.reset(); playback!.play(); }
  };

  document.querySelector<HTMLButtonElement>("#export")!.onclick = () => {
    const { c, other } = current();
    const ratio = c.geomean.cascade / c.geomean[other];
    downloadJson(`coarsening-case-${c.device}-${c.kernel}.json`, {
      case_id: c.id, compared_with: other, oracle_cf: c.oracle_cf, ladder: c.ladder,
      picks: { cascade: c.picks.cascade, [other]: c.picks[other] },
      geomean: { cascade: c.geomean.cascade, [other]: c.geomean[other] },
      ratio_cascade_over_other: ratio,
      check_geomean_cascade: geomean(c.picks.cascade.map((p) => p.speedup)),
    }, data, data.case_claim_ids);
  };
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
