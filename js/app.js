import { simulateStellaModel, optimizePortfolio } from './model-engine.js';

// Precompute Policy #0 (BAU) baseline once (every 3 months = 12 steps of dt=0.25 -> 161 points)
const SAVE_STEP = 12;
const bauSeries = simulateStellaModel({}, SAVE_STEP);

// Active Control State (En-ROADS style levers)
const state = {
  p1On: 1, p1Budget: 1.4e9,
  p2On: 1, p2Budget: 4.0e9,
  p3On: 1, p3Budget: 3.6e9,
  p4On: 1, p4Budget: 3.0e9,
  backfillOn: 1,
  maintOn: 1,
  discountRate: 0.03,
  wtpPerQaly: 160000,
  scrubYear: 2066,
  chartVars: [
    'annual_t2dm_onset_rate_per_1000_at_risk',
    'total_active_bypasser_patients',
    'total_monthly_t2dm_expenditure'
  ]
};

const METRICS = {
  annual_t2dm_onset_rate_per_1000_at_risk: {
    label: '1. T2DM Onset Rate (per 1,000 adults 35+/yr)',
    unit: 'cases / 1k / yr', scale: 1, dec: 2, color: '#1D4ED8'
  },
  monthly_new_t2dm_onset: {
    label: '1b. Monthly New T2DM Onset (People/mo)',
    unit: 'people / mo', scale: 1e-3, dec: 1, suffix: 'k', color: '#2563EB'
  },
  monthly_dka_admissions: {
    label: '2. Preventable DKA Admissions (per month)',
    unit: 'admissions / mo', scale: 1, dec: 0, color: '#B91C1C'
  },
  monthly_complication_episodes_all_settings: {
    label: '2b. All Complication Episodes (per month)',
    unit: 'episodes / mo', scale: 1e-3, dec: 2, suffix: 'k', color: '#DC2626'
  },
  controlled_glycemic_share_in_pc: {
    label: '2c. Controlled HbA1c Share in PC (%)',
    unit: '% controlled', scale: 100, dec: 1, suffix: '%', color: '#047857'
  },
  total_active_bypasser_patients: {
    label: '3. Total Active Bypassers: Stock 5 + Sub 4 (M)',
    unit: 'million people', scale: 1e-6, dec: 2, suffix: 'M', color: '#DC2626'
  },
  habitual_bypassers_uncomplicated_t2dm_in_hospital_opd: {
    label: '3b. Habitual Bypassers [Stock 5] (Million)',
    unit: 'million people', scale: 1e-6, dec: 2, suffix: 'M', color: '#DC2626'
  },
  episodic_bypassers_in_pc_panel: {
    label: '3c. Episodic Walk-in Bypassers [Sub 4] (k)',
    unit: 'thousand people', scale: 1e-3, dec: 0, suffix: 'k', color: '#EA580C'
  },
  appropriate_pc_panel_uncomplicated_t2dm: {
    label: '3d. Appropriate PC Panel [Stock 4] (Million)',
    unit: 'million people', scale: 1e-6, dec: 2, suffix: 'M', color: '#047857'
  },
  monthly_hospital_bypass_visits: {
    label: '3e. Monthly Hospital Bypass Visits (k/mo)',
    unit: 'thousand visits/mo', scale: 1e-3, dec: 0, suffix: 'k', color: '#D97706'
  },
  total_monthly_t2dm_expenditure: {
    label: '4. Total Monthly T2DM Expenditure (B baht/mo)',
    unit: 'billion baht / mo', scale: 1e-9, dec: 2, suffix: 'B', color: '#0F172A'
  },
  hospital_bypass_opd_cost_monthly: {
    label: '4b. Hospital Bypass OPD Cost (M baht/mo)',
    unit: 'million baht / mo', scale: 1e-6, dec: 0, suffix: 'M', color: '#D97706'
  },
  esrd_patients_in_specialist_care: {
    label: '4c. ESRD Dialysis Cohort Size (k People)',
    unit: 'thousand people', scale: 1e-3, dec: 1, suffix: 'k', color: '#7F1D1D'
  },
  active_multidisciplinary_pc_teams: {
    label: '5. Active Multidisciplinary PC Teams',
    unit: 'teams', scale: 1, dec: 0, color: '#047857'
  },
  patient_trust_in_primary_care: {
    label: '5b. Patient Trust in Primary Care (%)',
    unit: '% index', scale: 100, dec: 1, suffix: '%', color: '#7C3AED'
  },
  cross_setting_care_integration: {
    label: '5c. Cross-Setting Care Integration (%)',
    unit: '% index', scale: 100, dec: 1, suffix: '%', color: '#6D28D9'
  }
};

const KNOB_CONFIGS = [
  {
    id: 'p1', switchKey: 'p1On', valKey: 'p1Budget', min: 0, max: 8e9, step: 0.2e9, def: 1.4e9,
    color: '#0057B8', unitFmt: v => `${(v / 1e9).toFixed(1)}B baht/yr`,
    statusFn: (on, v) => !on || v === 0 ? 'Status Quo (Off)' : (v < 1.2e9 ? 'Partial Rollout' : (v <= 2.4e9 ? 'Optimal CapEx + POCT' : 'Accelerated National'))
  },
  {
    id: 'p2', switchKey: 'p2On', valKey: 'p2Budget', min: 0, max: 10e9, step: 0.2e9, def: 4.0e9,
    color: '#047857', unitFmt: v => `${(v / 1e9).toFixed(1)}B baht/yr`,
    statusFn: (on, v) => !on || v === 0 ? 'Status Quo (5,123 teams)' : (v < 3.0e9 ? 'Gradual Expansion' : (v <= 5.0e9 ? '6,700 Act Target + Capitation' : 'High Capacity Cushion'))
  },
  {
    id: 'p3', switchKey: 'p3On', valKey: 'p3Budget', min: 0, max: 8e9, step: 0.2e9, def: 3.6e9,
    color: '#B45309', unitFmt: v => `${(v / 1e9).toFixed(1)}B baht/yr`,
    statusFn: (on, v) => !on || v === 0 ? 'Status Quo (0.1 CDE/team)' : (v < 2.0e9 ? 'Targeted DSMS' : (v <= 4.2e9 ? 'Full CDE + IFG Prevention' : 'Intensive Population DPP'))
  },
  {
    id: 'p4', switchKey: 'p4On', valKey: 'p4Budget', min: 0, max: 8e9, step: 0.2e9, def: 3.0e9,
    color: '#6D28D9', unitFmt: v => `${(v / 1e9).toFixed(1)}B baht/yr`,
    statusFn: (on, v) => !on || v === 0 ? 'Siloed Capitation & DRG' : (v < 2.0e9 ? 'Modest P4P Bonus' : (v <= 3.6e9 ? 'Full Cross-Setting Shared Savings' : 'High VBP Pool'))
  },
  {
    id: 'disc', switchKey: null, valKey: 'discountRate', min: 0, max: 0.06, step: 0.005, def: 0.03,
    color: '#334155', unitFmt: v => `${(v * 100).toFixed(1)}% / yr`,
    statusFn: (_, v) => Math.abs(v - 0.03) < 0.001 ? 'Thai HTA Standard (3%)' : (v < 0.03 ? 'Low Discounting' : 'High Discounting')
  }
];

let currentSeries = [];
let currentBauCustom = bauSeries;

function buildOverrides() {
  return {
    policy_1_modernization_switch: state.p1On ? 1 : 0,
    policy_1_annual_budget: state.p1Budget,
    policy_2_workforce_switch: state.p2On ? 1 : 0,
    policy_2_annual_budget: state.p2Budget,
    policy_3_prevention_and_cde_switch: state.p3On ? 1 : 0,
    policy_3_annual_budget: state.p3Budget,
    policy_4_vbp_switch: state.p4On ? 1 : 0,
    policy_4_annual_budget: state.p4Budget,
    subsidized_backfill_enabled: state.backfillOn ? 1 : 0,
    recurring_maintenance_and_it_enabled: state.maintOn ? 1 : 0,
    annual_discount_rate: state.discountRate,
    thai_hta_wtp_per_qaly: state.wtpPerQaly
  };
}

// Polar helper for SVG Rotary Knob arc (-135 deg to +135 deg)
function polar(cx, cy, r, deg) {
  const rad = ((deg - 90) * Math.PI) / 180;
  return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
}

function arcPath(cx, cy, r, startDeg, endDeg) {
  if (Math.abs(endDeg - startDeg) < 0.5) return '';
  const [x1, y1] = polar(cx, cy, r, startDeg);
  const [x2, y2] = polar(cx, cy, r, endDeg);
  const large = endDeg - startDeg > 180 ? 1 : 0;
  return `M ${x1.toFixed(2)} ${y1.toFixed(2)} A ${r} ${r} 0 ${large} 1 ${x2.toFixed(2)} ${y2.toFixed(2)}`;
}

function renderRotaryKnobSVG(cfg) {
  const val = state[cfg.valKey];
  const frac = Math.max(0, Math.min(1, (val - cfg.min) / (cfg.max - cfg.min)));
  const startDeg = -135;
  const endDeg = 135;
  const curDeg = startDeg + frac * 270;
  const cx = 48, cy = 48, rTrack = 37, rBody = 27;

  let ticks = '';
  for (let i = 0; i <= 10; i++) {
    const td = startDeg + i * 27;
    const [tx1, ty1] = polar(cx, cy, 41, td);
    const [tx2, ty2] = polar(cx, cy, 44.5, td);
    ticks += `<line x1="${tx1.toFixed(1)}" y1="${ty1.toFixed(1)}" x2="${tx2.toFixed(1)}" y2="${ty2.toFixed(1)}" stroke="#94A3B8" stroke-width="${i % 5 === 0 ? 1.8 : 1}"/>`;
  }

  const [px, py] = polar(cx, cy, rBody - 6, curDeg);
  const bgTrack = arcPath(cx, cy, rTrack, startDeg, endDeg);
  const valArc = frac > 0.004 ? arcPath(cx, cy, rTrack, startDeg, curDeg) : '';

  return `
    <svg viewBox="0 0 96 96" class="rotary-knob-svg">
      ${ticks}
      <path d="${bgTrack}" fill="none" stroke="#E2E8F0" stroke-width="5.5" stroke-linecap="round"/>
      ${valArc ? `<path d="${valArc}" fill="none" stroke="${cfg.color}" stroke-width="5.5" stroke-linecap="round"/>` : ''}
      <circle cx="${cx}" cy="${cy + 1.5}" r="${rBody}" fill="rgba(15,23,42,0.08)"/>
      <circle cx="${cx}" cy="${cy}" r="${rBody}" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.6"/>
      <line x1="${cx}" y1="${cy}" x2="${px.toFixed(1)}" y2="${py.toFixed(1)}" stroke="${cfg.color}" stroke-width="3" stroke-linecap="round"/>
      <circle cx="${cx}" cy="${cy}" r="3.5" fill="${cfg.color}"/>
    </svg>
  `;
}

function syncKnobsUI() {
  for (const cfg of KNOB_CONFIGS) {
    const host = document.getElementById(`knob-${cfg.id}`);
    if (!host) continue;
    host.innerHTML = renderRotaryKnobSVG(cfg);
    const readout = document.getElementById(`readout-${cfg.id}`);
    if (readout) readout.textContent = cfg.unitFmt(state[cfg.valKey]);
    const stag = document.getElementById(`status-${cfg.id}`);
    const isOn = cfg.switchKey ? !!state[cfg.switchKey] : true;
    if (stag) stag.textContent = cfg.statusFn(isOn, state[cfg.valKey]);
    const wrap = document.getElementById(`assembly-${cfg.id}`);
    if (wrap) wrap.classList.toggle('disabled', !isOn);
    const slider = document.getElementById(`range-${cfg.id}`);
    if (slider) slider.value = state[cfg.valKey];
    if (cfg.switchKey) {
      const sw = document.getElementById(`sw-${cfg.id}`);
      if (sw) sw.checked = !!state[cfg.switchKey];
    }
  }
  const bf = document.getElementById('sw-backfill');
  if (bf) bf.checked = !!state.backfillOn;
  const mt = document.getElementById('sw-maint');
  if (mt) mt.checked = !!state.maintOn;
}

function attachKnobInteractions() {
  for (const cfg of KNOB_CONFIGS) {
    const knobEl = document.getElementById(`knob-${cfg.id}`);
    if (!knobEl) continue;

    let dragging = false;
    let startY = 0;
    let startVal = 0;

    knobEl.addEventListener('pointerdown', e => {
      dragging = true;
      startY = e.clientY;
      startVal = state[cfg.valKey];
      if (cfg.switchKey && !state[cfg.switchKey]) state[cfg.switchKey] = 1;
      knobEl.setPointerCapture(e.pointerId);
    });

    knobEl.addEventListener('pointermove', e => {
      if (!dragging) return;
      const dy = startY - e.clientY;
      const span = cfg.max - cfg.min;
      let raw = startVal + (dy / 130) * span;
      raw = Math.round(raw / cfg.step) * cfg.step;
      state[cfg.valKey] = Math.max(cfg.min, Math.min(cfg.max, Number(raw.toFixed(6))));
      updateSimulation();
    });

    knobEl.addEventListener('pointerup', () => { dragging = false; });
    knobEl.addEventListener('dblclick', () => {
      state[cfg.valKey] = cfg.def;
      updateSimulation();
    });

    knobEl.addEventListener('wheel', e => {
      e.preventDefault();
      if (cfg.switchKey && !state[cfg.switchKey]) state[cfg.switchKey] = 1;
      const dir = e.deltaY < 0 ? 1 : -1;
      const nxt = state[cfg.valKey] + dir * cfg.step;
      state[cfg.valKey] = Math.max(cfg.min, Math.min(cfg.max, Number(nxt.toFixed(6))));
      updateSimulation();
    }, { passive: false });

    const btnMinus = document.getElementById(`minus-${cfg.id}`);
    const btnPlus = document.getElementById(`plus-${cfg.id}`);
    if (btnMinus) btnMinus.addEventListener('click', () => {
      state[cfg.valKey] = Math.max(cfg.min, Number((state[cfg.valKey] - cfg.step).toFixed(6)));
      updateSimulation();
    });
    if (btnPlus) btnPlus.addEventListener('click', () => {
      if (cfg.switchKey && !state[cfg.switchKey]) state[cfg.switchKey] = 1;
      state[cfg.valKey] = Math.min(cfg.max, Number((state[cfg.valKey] + cfg.step).toFixed(6)));
      updateSimulation();
    });

    const slider = document.getElementById(`range-${cfg.id}`);
    if (slider) {
      slider.addEventListener('input', e => {
        if (cfg.switchKey && !state[cfg.switchKey]) state[cfg.switchKey] = 1;
        state[cfg.valKey] = parseFloat(e.target.value);
        updateSimulation();
      });
    }

    if (cfg.switchKey) {
      const sw = document.getElementById(`sw-${cfg.id}`);
      if (sw) {
        sw.addEventListener('change', e => {
          state[cfg.switchKey] = e.target.checked ? 1 : 0;
          updateSimulation();
        });
      }
    }
  }

  document.getElementById('sw-backfill')?.addEventListener('change', e => {
    state.backfillOn = e.target.checked ? 1 : 0;
    updateSimulation();
  });
  document.getElementById('sw-maint')?.addEventListener('change', e => {
    state.maintOn = e.target.checked ? 1 : 0;
    updateSimulation();
  });
}

// Render En-ROADS Comparative SVG Time-Series Chart
function renderLineChart(containerId, footerId, varKey) {
  const meta = METRICS[varKey];
  const host = document.getElementById(containerId);
  if (!host || !meta) return;

  const W = 400, H = 235;
  const padL = 46, padR = 14, padT = 14, padB = 26;
  const gw = W - padL - padR, gh = H - padT - padB;

  let maxV = 0;
  for (const pt of currentBauCustom) maxV = Math.max(maxV, pt[varKey] * meta.scale);
  for (const pt of currentSeries) maxV = Math.max(maxV, pt[varKey] * meta.scale);
  const yMax = maxV <= 0 ? 1 : maxV * 1.14;
  const yMin = 0;

  const toPts = series => series.map(pt => {
    const x = padL + ((pt.year - 2026) / 40) * gw;
    const v = Math.max(yMin, Math.min(yMax, pt[varKey] * meta.scale));
    const y = padT + gh - ((v - yMin) / (yMax - yMin)) * gh;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(' ');

  let grid = '';
  for (let i = 0; i <= 4; i++) {
    const yv = yMin + ((yMax - yMin) * i) / 4;
    const yp = padT + gh - (i / 4) * gh;
    grid += `<line x1="${padL}" y1="${yp.toFixed(1)}" x2="${padL + gw}" y2="${yp.toFixed(1)}" stroke="#E2E8F0" stroke-width="1"/>`;
    grid += `<text x="${padL - 6}" y="${(yp + 3.5).toFixed(1)}" text-anchor="end" font-size="10" fill="#64748B" font-family="JetBrains Mono, monospace">${yv.toFixed(meta.dec)}${meta.suffix || ''}</text>`;
  }

  for (const yr of [2026, 2036, 2046, 2056, 2066]) {
    const xp = padL + ((yr - 2026) / 40) * gw;
    grid += `<text x="${xp.toFixed(1)}" y="${H - 6}" text-anchor="middle" font-size="10" fill="#64748B">${yr}</text>`;
  }

  host.innerHTML = `
    <svg viewBox="0 0 ${W} ${H}">
      ${grid}
      <rect x="${padL}" y="${padT}" width="${gw}" height="${gh}" fill="none" stroke="#CBD5E1" stroke-width="1"/>
      <polyline fill="none" stroke="#475569" stroke-width="2" stroke-dasharray="5,4" points="${toPts(currentBauCustom)}"/>
      <polyline fill="none" stroke="${meta.color}" stroke-width="2.8" points="${toPts(currentSeries)}"/>
    </svg>
  `;

  const bauEnd = currentBauCustom[currentBauCustom.length - 1][varKey] * meta.scale;
  const simEnd = currentSeries[currentSeries.length - 1][varKey] * meta.scale;
  const pct = bauEnd !== 0 ? ((simEnd - bauEnd) / bauEnd) * 100 : 0;
  const sign = pct > 0 ? '+' : '';
  const foot = document.getElementById(footerId);
  if (foot) {
    foot.innerHTML = `
      <span>BAU 2066: <strong>${bauEnd.toFixed(meta.dec)}${meta.suffix || ''}</strong></span>
      <span style="color:${meta.color}">Policy 2066: <strong>${simEnd.toFixed(meta.dec)}${meta.suffix || ''}</strong> (${sign}${pct.toFixed(1)}%)</span>
    `;
  }
}

// Render Tab 2: Live Interactive Bypasser Stock-and-Flow Diagram (exact Stella convention!)
function renderBypasserSFD() {
  const svgHost = document.getElementById('sfd-live-svg');
  if (!svgHost) return;

  // Find snapshot closest to state.scrubYear
  let snap = currentSeries[currentSeries.length - 1];
  let minDiff = 999;
  for (const pt of currentSeries) {
    const d = Math.abs(pt.year - state.scrubYear);
    if (d < minDiff) { minDiff = d; snap = pt; }
  }

  const fmtM = v => `${(v / 1e6).toFixed(2)}M`;
  const fmtK = v => `${(v / 1e3).toFixed(1)}k`;

  svgHost.innerHTML = `
    <svg viewBox="0 0 1280 540" style="width:100%; min-width:980px; height:auto; font-family:Inter, Arial, sans-serif;">
      <defs>
        <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#1E40AF"/></marker>
        <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#DC2626"/></marker>
        <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#047857"/></marker>
        <marker id="arr-slate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#94A3B8"/></marker>
      </defs>

      <!-- Top Entry Bypassing Orthogonal Pipe -->
      <path d="M 555 155 L 555 68 L 1085 68 L 1085 155" fill="none" stroke="#DC2626" stroke-width="3" marker-end="url(#arr-red)"/>
      <circle cx="820" cy="68" r="10" fill="#FFFFFF" stroke="#DC2626" stroke-width="2"/>
      <text x="820" y="48" text-anchor="middle" font-size="11.5" fill="#DC2626" font-weight="600">entry bypassing at diagnosis (${fmtK(snap.entry_bypassing_at_diagnosis)}/mo)</text>

      <!-- Stock 1: Normoglycemic -->
      <rect x="30" y="160" width="165" height="90" rx="3" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="2"/>
      <text x="112" y="192" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1D4ED8">Normoglycemic</text>
      <text x="112" y="209" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1D4ED8">Adults 35 Plus</text>
      <text x="112" y="233" text-anchor="middle" font-size="13" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.normoglycemic_adults_35_plus)}</text>

      <!-- Flow 1->2 -->
      <line x1="195" y1="205" x2="255" y2="205" stroke="#1E40AF" stroke-width="2.5" marker-end="url(#arr-blue)"/>

      <!-- Stock 2: Prediabetes IFG -->
      <rect x="260" y="160" width="165" height="90" rx="3" fill="#FFFFFF" stroke="#2563EB" stroke-width="2"/>
      <text x="342" y="192" text-anchor="middle" font-size="12.5" font-weight="700" fill="#2563EB">Adults With</text>
      <text x="342" y="209" text-anchor="middle" font-size="12.5" font-weight="700" fill="#2563EB">Prediabetes IFG</text>
      <text x="342" y="233" text-anchor="middle" font-size="13" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.adults_with_prediabetes_ifg)}</text>

      <!-- Flow 2->3 -->
      <line x1="425" y1="205" x2="480" y2="205" stroke="#1E40AF" stroke-width="2.5" marker-end="url(#arr-blue)"/>

      <!-- Stock 3: Undiagnosed T2DM -->
      <rect x="485" y="160" width="150" height="90" rx="3" fill="#FFFFFF" stroke="#D97706" stroke-width="2"/>
      <text x="560" y="192" text-anchor="middle" font-size="12.5" font-weight="700" fill="#D97706">Undiagnosed</text>
      <text x="560" y="209" text-anchor="middle" font-size="12.5" font-weight="700" fill="#D97706">T2DM</text>
      <text x="560" y="233" text-anchor="middle" font-size="13" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.undiagnosed_t2dm)}</text>

      <!-- Flow 3->4: diagnosing into primary care -->
      <line x1="635" y1="205" x2="725" y2="205" stroke="#047857" stroke-width="2.8" marker-end="url(#arr-green)"/>
      <circle cx="680" cy="205" r="9" fill="#FFFFFF" stroke="#047857" stroke-width="2"/>
      <text x="680" y="232" text-anchor="middle" font-size="10.5" fill="#047857">diagnosing into PC</text>

      <!-- STOCK 4: Appropriate PC Panel (GREEN) -->
      <rect x="730" y="118" width="190" height="24" rx="4" fill="#ECFDF5" stroke="#047857" stroke-width="1"/>
      <text x="825" y="134" text-anchor="middle" font-size="10.5" font-weight="700" fill="#047857">STOCK 4: Appropriate PC Panel</text>
      <rect x="730" y="155" width="190" height="100" rx="3" fill="#FFFFFF" stroke="#047857" stroke-width="2.6"/>
      <text x="825" y="186" text-anchor="middle" font-size="12.5" font-weight="700" fill="#047857">Appropriate PC Panel</text>
      <text x="825" y="203" text-anchor="middle" font-size="12.5" font-weight="700" fill="#047857">Uncomplicated T2DM</text>
      <text x="825" y="232" text-anchor="middle" font-size="15" font-weight="800" fill="#047857" font-family="JetBrains Mono, monospace">${fmtM(snap.appropriate_pc_panel_uncomplicated_t2dm)}</text>

      <!-- Bi-directional Flows 4 <-> 5 -->
      <line x1="920" y1="184" x2="1002" y2="184" stroke="#DC2626" stroke-width="2.6" marker-end="url(#arr-red)"/>
      <circle cx="961" cy="184" r="8.5" fill="#FFFFFF" stroke="#DC2626" stroke-width="2"/>
      <text x="961" y="169" text-anchor="middle" font-size="10.5" fill="#DC2626" font-weight="600">switching to bypass (${fmtK(snap.switching_from_pc_to_habitual_hospital_bypass)}/mo)</text>

      <line x1="1008" y1="226" x2="926" y2="226" stroke="#047857" stroke-width="2.8" marker-end="url(#arr-green)"/>
      <circle cx="967" cy="226" r="8.5" fill="#FFFFFF" stroke="#047857" stroke-width="2"/>
      <text x="967" y="249" text-anchor="middle" font-size="10.5" fill="#047857" font-weight="600">counter referring (${fmtK(snap.counter_referring_bypassers_back_to_pc)}/mo)</text>

      <!-- STOCK 5: HABITUAL BYPASSERS (RED) -->
      <rect x="1010" y="118" width="235" height="24" rx="4" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.2"/>
      <text x="1127" y="134" text-anchor="middle" font-size="10.5" font-weight="800" fill="#DC2626">BYPASSER GROUP A (STOCK 5 — 100%)</text>
      <rect x="1010" y="155" width="235" height="100" rx="3" fill="#FFF5F5" stroke="#DC2626" stroke-width="2.8"/>
      <text x="1127" y="182" text-anchor="middle" font-size="12.5" font-weight="700" fill="#DC2626">Habitual Bypassers</text>
      <text x="1127" y="199" text-anchor="middle" font-size="12" font-weight="700" fill="#DC2626">Uncomplicated T2DM in OPD</text>
      <text x="1127" y="232" text-anchor="middle" font-size="16" font-weight="800" fill="#DC2626" font-family="JetBrains Mono, monospace">${fmtM(snap.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd)}</text>

      <!-- BYPASSER GROUP B: Episodic Walk-in Converter Below Stock 4 -->
      <path d="M 790 255 Q 760 315 660 330" fill="none" stroke="#94A3B8" stroke-width="1.5" marker-end="url(#arr-slate)"/>
      <circle cx="640" cy="335" r="16" fill="#FFF7ED" stroke="#EA580C" stroke-width="2.2"/>
      <text x="640" y="368" text-anchor="middle" font-size="11.5" font-weight="700" fill="#EA580C">episodic bypassers in PC panel</text>
      <text x="640" y="384" text-anchor="middle" font-size="12" font-weight="800" fill="#EA580C" font-family="JetBrains Mono, monospace">[Subset of Stock 4]: ${fmtK(snap.episodic_bypassers_in_pc_panel)} people</text>

      <!-- Stock 6: Complex T2DM Co-Managed in PC -->
      <line x1="825" y1="255" x2="825" y2="395" stroke="#0D9488" stroke-width="2.4" marker-end="url(#arr-green)"/>
      <rect x="730" y="400" width="190" height="92" rx="3" fill="#FFFFFF" stroke="#0D9488" stroke-width="2"/>
      <text x="825" y="428" text-anchor="middle" font-size="12" font-weight="700" fill="#0D9488">Complex T2DM Co Managed</text>
      <text x="825" y="444" text-anchor="middle" font-size="12" font-weight="700" fill="#0D9488">in Primary Care [Stock 6]</text>
      <text x="825" y="470" text-anchor="middle" font-size="13.5" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.complex_t2dm_co_managed_in_primary_care)} (NOT Bypass)</text>

      <!-- Stock 7: Appropriate Specialist Care & ESRD -->
      <line x1="1095" y1="255" x2="1095" y2="395" stroke="#DC2626" stroke-width="2.4" marker-end="url(#arr-red)"/>
      <line x1="1165" y1="400" x2="1165" y2="262" stroke="#DC2626" stroke-width="2.4" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>
      <text x="1225" y="332" text-anchor="middle" font-size="10" fill="#991B1B" font-weight="600">retaining stabilized</text>
      <text x="1225" y="345" text-anchor="middle" font-size="10" fill="#991B1B" font-weight="600">in OPD (${fmtK(snap.hospital_retaining_stabilized_patients_in_opd)}/mo)</text>

      <rect x="1010" y="400" width="235" height="92" rx="3" fill="#FFFFFF" stroke="#7F1D1D" stroke-width="2"/>
      <text x="1127" y="428" text-anchor="middle" font-size="12" font-weight="700" fill="#7F1D1D">Appropriate Specialist Care</text>
      <text x="1127" y="444" text-anchor="middle" font-size="12" font-weight="700" fill="#7F1D1D">Complex &amp; ESRD [Stock 7]</text>
      <text x="1127" y="470" text-anchor="middle" font-size="13.5" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.appropriate_specialist_care_complex_t2dm_and_esrd)} (NOT Bypass)</text>

      <!-- Total Active Bypassers Summary Box (Bottom Left) -->
      <rect x="30" y="395" width="490" height="98" rx="6" fill="#FEF2F2" stroke="#FECACA" stroke-width="1.5"/>
      <text x="48" y="422" font-size="12.5" font-weight="800" fill="#991B1B">YEAR ${Math.round(snap.year)} TOTAL ACTIVE BYPASSERS (Stock 5 + Subset of Stock 4):</text>
      <text x="48" y="452" font-size="22" font-weight="800" fill="#DC2626" font-family="JetBrains Mono, monospace">${fmtM(snap.total_active_bypasser_patients)} people (${fmtK(snap.monthly_hospital_bypass_visits)} visits/mo)</text>
      <text x="48" y="476" font-size="11.5" fill="#475569">Patient trust: ${(snap.patient_trust_in_primary_care * 100).toFixed(0)}% · POCT teams: ${(snap.poct_equipped_team_share * 100).toFixed(0)}% · Cross-setting integration: ${(snap.cross_setting_care_integration * 100).toFixed(0)}%</text>
    </svg>
  `;
}

function updateSimulation() {
  syncKnobsUI();

  // Recompute BAU if discount rate changed so comparison uses identical discount rate!
  currentBauCustom = Math.abs(state.discountRate - 0.03) < 1e-6
    ? bauSeries
    : simulateStellaModel({ annual_discount_rate: state.discountRate }, SAVE_STEP);

  currentSeries = simulateStellaModel(buildOverrides(), SAVE_STEP);

  const bEnd = currentBauCustom[currentBauCustom.length - 1];
  const sEnd = currentSeries[currentSeries.length - 1];

  const pvSaveB = (bEnd.pv_total_health_system_expenditure - sEnd.pv_total_health_system_expenditure) / 1e9;
  const qalyGainM = (sEnd.pv_cohort_qalys - bEnd.pv_cohort_qalys) / 1e6;
  const nmbB = ((sEnd.pv_cohort_qalys - bEnd.pv_cohort_qalys) * state.wtpPerQaly +
    (bEnd.pv_total_health_system_expenditure - sEnd.pv_total_health_system_expenditure)) / 1e9;

  const annSpendB = (
    (state.p1On ? state.p1Budget : 0) +
    (state.p2On ? state.p2Budget : 0) +
    (state.p3On ? state.p3Budget : 0) +
    (state.p4On ? state.p4Budget : 0)
  ) / 1e9;

  // Find monthly expenditure break-even year
  let breakEven = '—';
  for (let i = 4; i < currentSeries.length; i++) {
    if (annSpendB > 0 && currentSeries[i].total_monthly_t2dm_expenditure < currentBauCustom[i].total_monthly_t2dm_expenditure) {
      breakEven = Math.round(currentSeries[i].year).toString();
      break;
    }
  }

  document.getElementById('hero-budget-pill').textContent = `${annSpendB.toFixed(1)}B baht/yr`;
  const nmbEl = document.getElementById('hero-nmb');
  nmbEl.textContent = `${nmbB >= 0 ? '+' : ''}${nmbB.toFixed(1)}B`;
  nmbEl.style.color = nmbB >= 0 ? '#0057B8' : '#DC2626';

  const savEl = document.getElementById('kpi-savings');
  savEl.textContent = `${pvSaveB >= 0 ? '+' : ''}${pvSaveB.toFixed(1)}B`;
  savEl.style.color = pvSaveB >= 0 ? '#047857' : '#DC2626';

  document.getElementById('kpi-qalys').textContent = `${qalyGainM >= 0 ? '+' : ''}${qalyGainM.toFixed(2)}M`;
  document.getElementById('kpi-bypassers').textContent = `${(sEnd.total_active_bypasser_patients / 1e6).toFixed(2)}M`;
  document.getElementById('kpi-breakeven').textContent = breakEven;
  document.getElementById('kpi-onset-prevented').textContent =
    `${((bEnd.cumulative_new_t2dm_onset - sEnd.cumulative_new_t2dm_onset) / 1e6).toFixed(2)}M`;
  document.getElementById('kpi-dka-cut').textContent =
    `${(((sEnd.monthly_dka_admissions - bEnd.monthly_dka_admissions) / bEnd.monthly_dka_admissions) * 100).toFixed(1)}%`;

  renderLineChart('chart-box-0', 'chart-foot-0', state.chartVars[0]);
  renderLineChart('chart-box-1', 'chart-foot-1', state.chartVars[1]);
  renderLineChart('chart-box-2', 'chart-foot-2', state.chartVars[2]);

  // Cost breakdown charts on Tab 3
  renderLineChart('cost-chart-0', 'cost-foot-0', 'hospital_bypass_opd_cost_monthly');
  renderLineChart('cost-chart-1', 'cost-foot-1', 'esrd_patients_in_specialist_care');

  renderBypasserSFD();
}

function initSelectorsAndTabs() {
  // Populate 3 En-ROADS chart dropdowns
  [0, 1, 2].forEach(idx => {
    const sel = document.getElementById(`chart-sel-${idx}`);
    if (!sel) return;
    sel.innerHTML = Object.entries(METRICS)
      .map(([k, m]) => `<option value="${k}" ${state.chartVars[idx] === k ? 'selected' : ''}>${m.label}</option>`)
      .join('');
    sel.addEventListener('change', e => {
      state.chartVars[idx] = e.target.value;
      updateSimulation();
    });
  });

  // Navigation tabs
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(btn.dataset.target)?.classList.add('active');
    });
  });

  // Scenario Preset Buttons
  document.getElementById('btn-preset-bau')?.addEventListener('click', () => {
    Object.assign(state, { p1On: 0, p2On: 0, p3On: 0, p4On: 0, backfillOn: 1, maintOn: 1 });
    updateSimulation();
  });

  document.getElementById('btn-preset-fiscal')?.addEventListener('click', () => {
    Object.assign(state, {
      p1On: 1, p1Budget: 1.6e9,
      p2On: 1, p2Budget: 4.4e9,
      p3On: 1, p3Budget: 0.8e9,
      p4On: 1, p4Budget: 2.2e9,
      backfillOn: 1, maintOn: 1
    });
    updateSimulation();
  });

  document.getElementById('btn-preset-nmb')?.addEventListener('click', () => {
    Object.assign(state, {
      p1On: 1, p1Budget: 1.4e9,
      p2On: 1, p2Budget: 4.0e9,
      p3On: 1, p3Budget: 3.6e9,
      p4On: 1, p4Budget: 3.0e9,
      backfillOn: 1, maintOn: 1
    });
    updateSimulation();
  });

  document.getElementById('btn-auto-opt')?.addEventListener('click', () => {
    const curTotal = Math.max(4e9,
      (state.p1On ? state.p1Budget : 0) +
      (state.p2On ? state.p2Budget : 0) +
      (state.p3On ? state.p3Budget : 0) +
      (state.p4On ? state.p4Budget : 0) || 12e9
    );
    const res = optimizePortfolio(curTotal, 'nmb', {
      subsidized_backfill_enabled: state.backfillOn ? 1 : 0,
      recurring_maintenance_and_it_enabled: state.maintOn ? 1 : 0,
      annual_discount_rate: state.discountRate
    });
    state.p1On = 1; state.p1Budget = res.alloc[0];
    state.p2On = 1; state.p2Budget = res.alloc[1];
    state.p3On = 1; state.p3Budget = res.alloc[2];
    state.p4On = 1; state.p4Budget = res.alloc[3];
    updateSimulation();
  });

  const scrub = document.getElementById('year-scrubber');
  const scrubLbl = document.getElementById('year-scrubber-val');
  if (scrub) {
    scrub.addEventListener('input', e => {
      state.scrubYear = parseInt(e.target.value, 10);
      if (scrubLbl) scrubLbl.textContent = state.scrubYear;
      renderBypasserSFD();
    });
  }

  document.getElementById('btn-copy-claude')?.addEventListener('click', async e => {
    const txt = document.getElementById('claude-prompt-box')?.textContent || '';
    await navigator.clipboard.writeText(txt);
    const btn = e.currentTarget;
    const orig = btn.textContent;
    btn.textContent = '✓ Copied to Clipboard!';
    setTimeout(() => { btn.textContent = orig; }, 2000);
  });
}

window.addEventListener('DOMContentLoaded', () => {
  initSelectorsAndTabs();
  attachKnobInteractions();
  updateSimulation();
});
