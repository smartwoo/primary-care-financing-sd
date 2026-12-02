#!/usr/bin/env python3
"""Transpiles Adequate Primary Care Financing - V64 Sterman Simplified.stmx directly into js/model-engine.js."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__))
from xmile_sim import XmileModel

STMX = "/home/antigravity/primary_care_financing/Adequate Primary Care Financing - V64 Sterman Simplified.stmx"
OUT_JS = "/home/antigravity/smartwoo/primary-care-financing-sd/js/model-engine.js"

m = XmileModel(STMX)

def py_to_js(py_expr):
    s = py_expr
    s = re.sub(r"GFS\['([a-z0-9_]+)'\]\(", r"evalGF(GF.\1, ", s)
    s = re.sub(r"S\['time'\]", "TIME", s)
    s = re.sub(r"S\['dt'\]", "DT", s)
    s = re.sub(r"S\['([a-z0-9_]+)'\]", r"V.\1", s)
    s = re.sub(r"I\['([a-z0-9_]+)'\]", r"I.\1", s)
    s = re.sub(r"\bfn_min\(", "Math.min(", s)
    s = re.sub(r"\bfn_max\(", "Math.max(", s)
    s = re.sub(r"\bfn_safediv\(", "safediv(", s)
    s = re.sub(r"\bfn_exp\(", "Math.exp(", s)
    s = re.sub(r"\bfn_sqrt\(", "Math.sqrt(", s)
    s = re.sub(r"\bfn_abs\(", "Math.abs(", s)
    return s

gf_dict = {}
for k, gf_obj in m.gfs.items():
    gf_dict[k] = {"x": gf_obj.xpts, "y": gf_obj.ypts}

stocks_meta = []
for s in m.stocks:
    d = m.vars[s]
    stocks_meta.append({
        "id": s,
        "initExpr": py_to_js(m.py_exprs[s]),
        "inflows": d["inflows"],
        "outflows": d["outflows"],
        "nonNeg": d["non_neg"]
    })

eval_steps = []
for k in m.eval_order:
    eval_steps.append(f"    V.{k} = {py_to_js(m.py_exprs[k])};")

js_lines = [
    "// AUTO-GENERATED DIRECTLY FROM: Adequate Primary Care Financing - V64 Sterman Simplified.stmx",
    "// Method: Euler Integration | Start: 0 | Stop: 480 Months (2026-2066) | DT: 0.25 Months",
    "",
    "function safediv(a, b, c = 0.0) { return b === 0.0 ? c : a / b; }",
    "",
    "function evalGF(gf, x) {",
    "  const xs = gf.x, ys = gf.y;",
    "  if (x <= xs[0]) return ys[0];",
    "  const n = xs.length;",
    "  if (x >= xs[n - 1]) return ys[n - 1];",
    "  let lo = 0, hi = n - 1;",
    "  while (hi - lo > 1) {",
    "    const mid = (lo + hi) >> 1;",
    "    if (xs[mid] <= x) lo = mid; else hi = mid;",
    "  }",
    "  const x0 = xs[lo], x1 = xs[lo + 1];",
    "  return x1 === x0 ? ys[lo] : ys[lo] + ((x - x0) * (ys[lo + 1] - ys[lo])) / (x1 - x0);",
    "}",
    "",
    f"const GF = {json.dumps(gf_dict)};",
    f"const STOCKS_SPEC = {json.dumps(stocks_meta, indent=2)};",
    "",
    "export function simulateStellaModel(overrides = {}, saveEverySteps = 4) {",
    "  const DT = 0.25;",
    "  const STOP = 480.0;",
    "  const nSteps = Math.round(STOP / DT);",
    "  const V = {};",
    "  const I = {};",
    "  let TIME = 0.0;",
    "",
    "  // 1. Initialize stocks",
    "  for (const st of STOCKS_SPEC) {",
    "    V[st.id] = overrides[st.id] !== undefined ? overrides[st.id] : Number(st.initExpr);",
    "    I[st.id] = V[st.id];",
    "  }",
    "",
    "  function evalAuxAndFlows() {",
]

for k in m.eval_order:
    expr_js = py_to_js(m.py_exprs[k])
    js_lines.append(f"    V.{k} = overrides.{k} !== undefined ? overrides.{k} : ({expr_js});")

js_lines += [
    "  }",
    "",
    "  evalAuxAndFlows();",
    "  Object.assign(I, V);",
    "  const series = [];",
    "  series.push({ t: 0, year: 2026, ...V });",
    "",
    "  for (let step = 1; step <= nSteps; step++) {",
    "    for (const st of STOCKS_SPEC) {",
    "      let net = 0.0;",
    "      for (const inf of st.inflows) net += V[inf];",
    "      for (const outf of st.outflows) net -= V[outf];",
    "      let nxt = V[st.id] + net * DT;",
    "      if (st.nonNeg && nxt < 0.0) nxt = 0.0;",
    "      V[st.id] = nxt;",
    "    }",
    "    TIME = step * DT;",
    "    evalAuxAndFlows();",
    "    if (step % saveEverySteps === 0) {",
    "      series.push({ t: TIME, year: 2026 + TIME / 12.0, ...V });",
    "    }",
    "  }",
    "  return series;",
    "}",
    "",
    "// Fast Coordinate-Ascent Portfolio Optimizer (matching Stella Powell objective)",
    "export function optimizePortfolio(totalAnnualCapBaht = 12e9, objective = 'nmb', extraOverrides = {}) {",
    "  let bestAlloc = [1.4e9, 4.0e9, 3.6e9, 3.0e9];",
    "  const scale0 = totalAnnualCapBaht / 12e9;",
    "  bestAlloc = bestAlloc.map(v => Math.round((v * scale0) / 1e8) * 1e8);",
    "  const sum0 = bestAlloc.reduce((a, b) => a + b, 0);",
    "  bestAlloc[1] += (totalAnnualCapBaht - sum0);",
    "",
    "  function score(alloc) {",
    "    if (alloc.some(v => v < 0.2e9)) return -1e18;",
    "    const s = simulateStellaModel({",
    "      ...extraOverrides,",
    "      policy_1_modernization_switch: 1, policy_1_annual_budget: alloc[0],",
    "      policy_2_workforce_switch: 1, policy_2_annual_budget: alloc[1],",
    "      policy_3_prevention_and_cde_switch: 1, policy_3_annual_budget: alloc[2],",
    "      policy_4_vbp_switch: 1, policy_4_annual_budget: alloc[3],",
    "    }, 480);",
    "    const last = s[s.length - 1];",
    "    if (objective === 'fiscal') return last.net_pv_fiscal_savings_vs_bau_billion_baht;",
    "    if (objective === 'bypass') return last.pv_bypass_cost_savings_billion_baht - (last.total_active_bypasser_patients / 1e5);",
    "    if (objective === 'clinical') return -(last.annual_t2dm_onset_rate_per_1000_at_risk * 10 + last.pc_complication_rate_per_1000_per_year * 4);",
    "    if (objective === '5goal') {",
    "      const g1 = (6.13 - last.annual_t2dm_onset_rate_per_1000_at_risk) / 6.13;",
    "      const g2 = (25.2 - last.pc_complication_rate_per_1000_per_year) / 25.2;",
    "      const g3 = (3.792e6 - last.total_active_bypasser_patients) / 3.792e6;",
    "      const g4 = last.net_pv_fiscal_savings_vs_bau_billion_baht / 500.0;",
    "      const g5 = last.pv_bypass_cost_savings_billion_baht / 120.0;",
    "      return (g1 + g2 + g3 + g4 + g5) * 200.0 + last.net_monetary_benefit_billion_baht * 0.25;",
    "    }",
    "    return last.net_monetary_benefit_billion_baht;",
    "  }",
    "",
    "  let bestVal = score(bestAlloc);",
    "  for (const step of [0.8e9, 0.4e9, 0.2e9]) {",
    "    let improved = true;",
    "    while (improved) {",
    "      improved = false;",
    "      for (let i = 0; i < 4; i++) {",
    "        for (let j = 0; j < 4; j++) {",
    "          if (i === j) continue;",
    "          const cand = [...bestAlloc];",
    "          cand[i] += step;",
    "          cand[j] -= step;",
    "          if (cand[j] < 0.2e9) continue;",
    "          const val = score(cand);",
    "          if (val > bestVal + 1e-6) {",
    "            bestVal = val;",
    "            bestAlloc = cand;",
    "            improved = true;",
    "          }",
    "        }",
    "      }",
    "    }",
    "  }",
    "  return { alloc: bestAlloc, score: bestVal };",
    "}",
]

with open(OUT_JS, "w", encoding="utf-8") as f:
    f.write("\n".join(js_lines) + "\n")
print("Wrote", OUT_JS, os.path.getsize(OUT_JS), "bytes")
