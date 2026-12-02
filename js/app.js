import { simulateStellaModel, optimizePortfolio } from './model-engine.js';

const SAVE_STEP = 12; // every 3 months (161 points over 2026-2066)
const bauSeries = simulateStellaModel({}, SAVE_STEP);

const state = {
  p1On: 1, p1Budget: 1.4e9,
  p2On: 1, p2Budget: 4.0e9,
  p3On: 1, p3Budget: 3.6e9,
  p4On: 1, p4Budget: 3.0e9,
  backfillOn: 1,
  maintOn: 1,
  discountRate: 0.03,
  wtpPerQaly: 160000,
  optObjective: '5goal',
  scrubYear: 2066,
  goalVars: [
    'annual_t2dm_onset_rate_per_1000_at_risk',
    'pc_complication_rate_per_1000_per_year',
    'total_active_bypasser_patients',
    'total_monthly_t2dm_expenditure',
    'excess_expenditure_from_bypassing_monthly'
  ]
};

// Strictly organized per-Goal options so ALL 5 GOALS are always visible simultaneously!
const GOAL_DEFS = [
  {
    goalNum: 1,
    tag: 'BOT 1 · DISEASE INCIDENCE',
    options: {
      annual_t2dm_onset_rate_per_1000_at_risk: {
        label: 'Annual T2DM Onset Rate (cases / 1,000 / yr)',
        yTitle: 'Cases / 1,000 / yr',
        scale: 1, dec: 2, suffix: '', color: '#1D4ED8'
      },
      monthly_new_t2dm_onset: {
        label: 'Monthly New T2DM Onset (thousand people / mo)',
        yTitle: 'Thousand people / mo',
        scale: 1e-3, dec: 1, suffix: 'k', color: '#2563EB'
      },
      cumulative_new_t2dm_onset: {
        label: 'Cumulative New T2DM Onset (million people)',
        yTitle: 'Million people',
        scale: 1e-6, dec: 2, suffix: 'M', color: '#1E40AF'
      }
    }
  },
  {
    goalNum: 2,
    tag: 'BOT 2 · PRIMARY CARE COMPLICATIONS',
    options: {
      pc_complication_rate_per_1000_per_year: {
        label: 'PC Complication Incidence Rate (episodes / 1,000 PC / yr)',
        yTitle: 'Episodes / 1,000 PC / yr',
        scale: 1, dec: 1, suffix: '', color: '#047857'
      },
      gross_new_complications_in_pc: {
        label: 'Monthly New PC Complications (people / mo)',
        yTitle: 'People / month',
        scale: 1, dec: 0, suffix: '', color: '#059669'
      },
      monthly_dka_admissions: {
        label: 'Preventable DKA Admissions (admissions / mo)',
        yTitle: 'Admissions / month',
        scale: 1, dec: 0, suffix: '', color: '#B91C1C'
      },
      monthly_complication_episodes_all_settings: {
        label: 'All-Settings Complication Episodes (thousand / mo)',
        yTitle: 'Thousand episodes / mo',
        scale: 1e-3, dec: 2, suffix: 'k', color: '#DC2626'
      }
    }
  },
  {
    goalNum: 3,
    tag: 'BOT 3 · HOSPITAL BYPASSING',
    options: {
      total_active_bypasser_patients: {
        label: 'Total Active Bypasser Patients [Stock 5 + Sub 4] (million)',
        yTitle: 'Million people',
        scale: 1e-6, dec: 2, suffix: 'M', color: '#DC2626'
      },
      habitual_bypassers_uncomplicated_t2dm_in_hospital_opd: {
        label: 'Habitual Bypassers in OPD [Stock 5] (million people)',
        yTitle: 'Million people',
        scale: 1e-6, dec: 2, suffix: 'M', color: '#B91C1C'
      },
      episodic_bypassers_in_pc_panel: {
        label: 'Episodic Walk-in Bypassers [Sub 4] (thousand people)',
        yTitle: 'Thousand people',
        scale: 1e-3, dec: 0, suffix: 'k', color: '#EA580C'
      },
      monthly_hospital_bypass_visits: {
        label: 'Monthly Hospital Bypass Visits (thousand visits / mo)',
        yTitle: 'Thousand visits / mo',
        scale: 1e-3, dec: 0, suffix: 'k', color: '#D97706'
      }
    }
  },
  {
    goalNum: 4,
    tag: 'BOT 4 · TOTAL T2DM EXPENDITURE',
    options: {
      total_monthly_t2dm_expenditure: {
        label: 'Total Monthly T2DM Expenditure: PC + Hospital (B baht/mo)',
        yTitle: 'Billion baht / month',
        scale: 1e-9, dec: 2, suffix: 'B', color: '#0F172A'
      },
      pv_total_health_system_expenditure: {
        label: 'Cumulative Discounted PV Expenditure (trillion baht)',
        yTitle: 'Trillion baht (PV)',
        scale: 1e-12, dec: 2, suffix: 'T', color: '#1E293B'
      },
      hospital_total_expenditure_monthly: {
        label: 'Monthly Hospital T2DM Expenditure (billion baht / mo)',
        yTitle: 'Billion baht / month',
        scale: 1e-9, dec: 2, suffix: 'B', color: '#7F1D1D'
      }
    }
  },
  {
    goalNum: 5,
    tag: 'BOT 5 · EXCESS BYPASSING EXPENDITURE',
    options: {
      excess_expenditure_from_bypassing_monthly: {
        label: 'Monthly Excess Expenditure from Bypassing (M baht/mo)',
        yTitle: 'Million baht / month',
        scale: 1e-6, dec: 0, suffix: 'M', color: '#BE123C'
      },
      hospital_bypass_opd_cost_monthly: {
        label: 'Monthly Hospital Bypass OPD Expenditure (M baht/mo)',
        yTitle: 'Million baht / month',
        scale: 1e-6, dec: 0, suffix: 'M', color: '#D97706'
      },
      pv_excess_bypass_expenditure: {
        label: 'Cumulative PV Excess Bypass Expenditure (B baht)',
        yTitle: 'Billion baht (PV)',
        scale: 1e-9, dec: 1, suffix: 'B', color: '#9F1239'
      }
    }
  }
];

const EXTRA_METRICS = {
  hospital_bypass_opd_cost_monthly: { yTitle: 'Million baht / month', scale: 1e-6, dec: 0, suffix: 'M', color: '#D97706' },
  esrd_patients_in_specialist_care: { yTitle: 'Thousand people', scale: 1e-3, dec: 1, suffix: 'k', color: '#7F1D1D' }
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
  const startDeg = -135, endDeg = 135;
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

    let dragging = false, startY = 0, startVal = 0;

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
    knobEl.addEventListener('dblclick', () => { state[cfg.valKey] = cfg.def; updateSimulation(); });

    knobEl.addEventListener('wheel', e => {
      e.preventDefault();
      if (cfg.switchKey && !state[cfg.switchKey]) state[cfg.switchKey] = 1;
      const dir = e.deltaY < 0 ? 1 : -1;
      const nxt = state[cfg.valKey] + dir * cfg.step;
      state[cfg.valKey] = Math.max(cfg.min, Math.min(cfg.max, Number(nxt.toFixed(6))));
      updateSimulation();
    }, { passive: false });

    document.getElementById(`minus-${cfg.id}`)?.addEventListener('click', () => {
      state[cfg.valKey] = Math.max(cfg.min, Number((state[cfg.valKey] - cfg.step).toFixed(6)));
      updateSimulation();
    });
    document.getElementById(`plus-${cfg.id}`)?.addEventListener('click', () => {
      if (cfg.switchKey && !state[cfg.switchKey]) state[cfg.switchKey] = 1;
      state[cfg.valKey] = Math.min(cfg.max, Number((state[cfg.valKey] + cfg.step).toFixed(6)));
      updateSimulation();
    });

    document.getElementById(`range-${cfg.id}`)?.addEventListener('input', e => {
      if (cfg.switchKey && !state[cfg.switchKey]) state[cfg.switchKey] = 1;
      state[cfg.valKey] = parseFloat(e.target.value);
      updateSimulation();
    });

    if (cfg.switchKey) {
      document.getElementById(`sw-${cfg.id}`)?.addEventListener('change', e => {
        state[cfg.switchKey] = e.target.checked ? 1 : 0;
        updateSimulation();
      });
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

// Render Comparative Minimization Chart with Shaded Avoided/Saved Wedge!
function renderMinimizationChart(containerId, footerId, pillId, varKey, meta) {
  const host = document.getElementById(containerId);
  if (!host || !meta) return;

  const W = 410, H = 186;
  const padL = 62, padR = 12, padT = 10, padB = 32;
  const gw = W - padL - padR, gh = H - padT - padB;

  let maxV = 0;
  for (const pt of currentBauCustom) maxV = Math.max(maxV, pt[varKey] * meta.scale);
  for (const pt of currentSeries) maxV = Math.max(maxV, pt[varKey] * meta.scale);
  const yMax = maxV <= 0 ? 1 : maxV * 1.14;
  const yMin = 0;

  const xyPairs = series => series.map(pt => {
    const x = padL + ((pt.year - 2026) / 40) * gw;
    const v = Math.max(yMin, Math.min(yMax, pt[varKey] * meta.scale));
    const y = padT + gh - ((v - yMin) / (yMax - yMin)) * gh;
    return [x, y];
  });

  const bauXY = xyPairs(currentBauCustom);
  const simXY = xyPairs(currentSeries);

  const bauPtsStr = bauXY.map(p => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');
  const simPtsStr = simXY.map(p => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');

  const wedgePts = [
    ...bauXY.map(p => `${p[0].toFixed(1)},${p[1].toFixed(1)}`),
    ...[...simXY].reverse().map(p => `${p[0].toFixed(1)},${p[1].toFixed(1)}`)
  ].join(' ');

  let grid = '';
  for (let i = 0; i <= 3; i++) {
    const yv = yMin + ((yMax - yMin) * i) / 3;
    const yp = padT + gh - (i / 3) * gh;
    grid += `<line x1="${padL}" y1="${yp.toFixed(1)}" x2="${padL + gw}" y2="${yp.toFixed(1)}" stroke="#E2E8F0" stroke-width="1"/>`;
    grid += `<text x="${padL - 6}" y="${(yp + 3.5).toFixed(1)}" text-anchor="end" font-size="9.5" fill="#64748B" font-family="JetBrains Mono, monospace">${yv.toFixed(meta.dec)}${meta.suffix || ''}</text>`;
  }

  for (const yr of [2026, 2036, 2046, 2056, 2066]) {
    const xp = padL + ((yr - 2026) / 40) * gw;
    grid += `<text x="${xp.toFixed(1)}" y="${padT + gh + 14}" text-anchor="middle" font-size="9.5" fill="#64748B">${yr}</text>`;
  }

  const yMid = (padT + gh / 2).toFixed(1);
  const xMid = (padL + gw / 2).toFixed(1);
  const yUnitLabel = meta.yTitle || '';

  const bauEnd = currentBauCustom[currentBauCustom.length - 1][varKey] * meta.scale;
  const simEnd = currentSeries[currentSeries.length - 1][varKey] * meta.scale;
  const pct = bauEnd !== 0 ? ((simEnd - bauEnd) / bauEnd) * 100 : 0;
  const isBetter = pct <= 0.05;
  const wedgeFill = isBetter ? 'rgba(16, 185, 129, 0.16)' : 'rgba(239, 68, 68, 0.12)';

  host.innerHTML = `
    <svg viewBox="0 0 ${W} ${H}">
      ${grid}
      <text x="12" y="${yMid}" transform="rotate(-90, 12, ${yMid})" text-anchor="middle" font-size="10" font-weight="600" fill="#475569">${yUnitLabel}</text>
      <text x="${xMid}" y="${H - 3}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#64748B">Calendar year</text>
      <polygon points="${wedgePts}" fill="${wedgeFill}"/>
      <rect x="${padL}" y="${padT}" width="${gw}" height="${gh}" fill="none" stroke="#CBD5E1" stroke-width="1"/>
      <polyline fill="none" stroke="#475569" stroke-width="2" stroke-dasharray="5,4" points="${bauPtsStr}"/>
      <polyline fill="none" stroke="${meta.color}" stroke-width="2.7" points="${simPtsStr}"/>
    </svg>
  `;

  const sign = pct > 0 ? '+' : '';
  const foot = document.getElementById(footerId);
  if (foot) {
    foot.innerHTML = `
      <span>BAU 2066: <strong>${bauEnd.toFixed(meta.dec)}${meta.suffix || ''}</strong></span>
      <span style="color:${meta.color}">Policy 2066: <strong>${simEnd.toFixed(meta.dec)}${meta.suffix || ''}</strong></span>
    `;
  }

  const pill = document.getElementById(pillId);
  if (pill) {
    pill.textContent = `${sign}${pct.toFixed(1)}% vs BAU`;
    pill.style.background = pct <= -0.1 ? '#ECFDF5' : (pct > 0.1 ? '#FEF2F2' : '#F1F5F9');
    pill.style.color = pct <= -0.1 ? '#047857' : (pct > 0.1 ? '#DC2626' : '#475569');
  }
}

function renderBypasserSFD() {
  const svgHost = document.getElementById('sfd-live-svg');
  if (!svgHost) return;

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

      <path d="M 555 155 L 555 68 L 1085 68 L 1085 155" fill="none" stroke="#DC2626" stroke-width="3" marker-end="url(#arr-red)"/>
      <circle cx="820" cy="68" r="10" fill="#FFFFFF" stroke="#DC2626" stroke-width="2"/>
      <text x="820" y="48" text-anchor="middle" font-size="11.5" fill="#DC2626" font-weight="600">entry bypassing at diagnosis (${fmtK(snap.entry_bypassing_at_diagnosis)}/mo)</text>

      <rect x="30" y="160" width="165" height="90" rx="3" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="2"/>
      <text x="112" y="192" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1D4ED8">Normoglycemic</text>
      <text x="112" y="209" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1D4ED8">Adults 35 Plus</text>
      <text x="112" y="233" text-anchor="middle" font-size="13" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.normoglycemic_adults_35_plus)}</text>

      <line x1="195" y1="205" x2="255" y2="205" stroke="#1E40AF" stroke-width="2.5" marker-end="url(#arr-blue)"/>

      <rect x="260" y="160" width="165" height="90" rx="3" fill="#FFFFFF" stroke="#2563EB" stroke-width="2"/>
      <text x="342" y="192" text-anchor="middle" font-size="12.5" font-weight="700" fill="#2563EB">Adults With</text>
      <text x="342" y="209" text-anchor="middle" font-size="12.5" font-weight="700" fill="#2563EB">Prediabetes IFG</text>
      <text x="342" y="233" text-anchor="middle" font-size="13" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.adults_with_prediabetes_ifg)}</text>

      <line x1="425" y1="205" x2="480" y2="205" stroke="#1E40AF" stroke-width="2.5" marker-end="url(#arr-blue)"/>

      <rect x="485" y="160" width="150" height="90" rx="3" fill="#FFFFFF" stroke="#D97706" stroke-width="2"/>
      <text x="560" y="192" text-anchor="middle" font-size="12.5" font-weight="700" fill="#D97706">Undiagnosed</text>
      <text x="560" y="209" text-anchor="middle" font-size="12.5" font-weight="700" fill="#D97706">T2DM</text>
      <text x="560" y="233" text-anchor="middle" font-size="13" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.undiagnosed_t2dm)}</text>

      <line x1="635" y1="205" x2="725" y2="205" stroke="#047857" stroke-width="2.8" marker-end="url(#arr-green)"/>
      <circle cx="680" cy="205" r="9" fill="#FFFFFF" stroke="#047857" stroke-width="2"/>
      <text x="680" y="232" text-anchor="middle" font-size="10.5" fill="#047857">diagnosing into PC</text>

      <rect x="730" y="118" width="190" height="24" rx="4" fill="#ECFDF5" stroke="#047857" stroke-width="1"/>
      <text x="825" y="134" text-anchor="middle" font-size="10.5" font-weight="700" fill="#047857">STOCK 4: Appropriate PC Panel</text>
      <rect x="730" y="155" width="190" height="100" rx="3" fill="#FFFFFF" stroke="#047857" stroke-width="2.6"/>
      <text x="825" y="186" text-anchor="middle" font-size="12.5" font-weight="700" fill="#047857">Appropriate PC Panel</text>
      <text x="825" y="203" text-anchor="middle" font-size="12.5" font-weight="700" fill="#047857">Uncomplicated T2DM</text>
      <text x="825" y="232" text-anchor="middle" font-size="15" font-weight="800" fill="#047857" font-family="JetBrains Mono, monospace">${fmtM(snap.appropriate_pc_panel_uncomplicated_t2dm)}</text>

      <line x1="920" y1="184" x2="1002" y2="184" stroke="#DC2626" stroke-width="2.6" marker-end="url(#arr-red)"/>
      <circle cx="961" cy="184" r="8.5" fill="#FFFFFF" stroke="#DC2626" stroke-width="2"/>
      <text x="961" y="169" text-anchor="middle" font-size="10.5" fill="#DC2626" font-weight="600">switching to bypass (${fmtK(snap.switching_from_pc_to_habitual_hospital_bypass)}/mo)</text>

      <line x1="1008" y1="226" x2="926" y2="226" stroke="#047857" stroke-width="2.8" marker-end="url(#arr-green)"/>
      <circle cx="967" cy="226" r="8.5" fill="#FFFFFF" stroke="#047857" stroke-width="2"/>
      <text x="967" y="249" text-anchor="middle" font-size="10.5" fill="#047857" font-weight="600">counter referring (${fmtK(snap.counter_referring_bypassers_back_to_pc)}/mo)</text>

      <rect x="1010" y="118" width="235" height="24" rx="4" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.2"/>
      <text x="1127" y="134" text-anchor="middle" font-size="10.5" font-weight="800" fill="#DC2626">BYPASSER GROUP A (STOCK 5 — 100%)</text>
      <rect x="1010" y="155" width="235" height="100" rx="3" fill="#FFF5F5" stroke="#DC2626" stroke-width="2.8"/>
      <text x="1127" y="182" text-anchor="middle" font-size="12.5" font-weight="700" fill="#DC2626">Habitual Bypassers</text>
      <text x="1127" y="199" text-anchor="middle" font-size="12" font-weight="700" fill="#DC2626">Uncomplicated T2DM in OPD</text>
      <text x="1127" y="232" text-anchor="middle" font-size="16" font-weight="800" fill="#DC2626" font-family="JetBrains Mono, monospace">${fmtM(snap.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd)}</text>

      <path d="M 790 255 Q 760 315 660 330" fill="none" stroke="#94A3B8" stroke-width="1.5" marker-end="url(#arr-slate)"/>
      <circle cx="640" cy="335" r="16" fill="#FFF7ED" stroke="#EA580C" stroke-width="2.2"/>
      <text x="640" y="368" text-anchor="middle" font-size="11.5" font-weight="700" fill="#EA580C">episodic bypassers in PC panel</text>
      <text x="640" y="384" text-anchor="middle" font-size="12" font-weight="800" fill="#EA580C" font-family="JetBrains Mono, monospace">[Subset of Stock 4]: ${fmtK(snap.episodic_bypassers_in_pc_panel)} people</text>

      <line x1="825" y1="255" x2="825" y2="395" stroke="#0D9488" stroke-width="2.4" marker-end="url(#arr-green)"/>
      <rect x="730" y="400" width="190" height="92" rx="3" fill="#FFFFFF" stroke="#0D9488" stroke-width="2"/>
      <text x="825" y="428" text-anchor="middle" font-size="12" font-weight="700" fill="#0D9488">Complex T2DM Co Managed</text>
      <text x="825" y="444" text-anchor="middle" font-size="12" font-weight="700" fill="#0D9488">in Primary Care [Stock 6]</text>
      <text x="825" y="470" text-anchor="middle" font-size="13.5" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.complex_t2dm_co_managed_in_primary_care)} (NOT Bypass)</text>

      <line x1="1095" y1="255" x2="1095" y2="395" stroke="#DC2626" stroke-width="2.4" marker-end="url(#arr-red)"/>
      <line x1="1165" y1="400" x2="1165" y2="262" stroke="#DC2626" stroke-width="2.4" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>
      <text x="1225" y="332" text-anchor="middle" font-size="10" fill="#991B1B" font-weight="600">retaining stabilized</text>
      <text x="1225" y="345" text-anchor="middle" font-size="10" fill="#991B1B" font-weight="600">in OPD (${fmtK(snap.hospital_retaining_stabilized_patients_in_opd)}/mo)</text>

      <rect x="1010" y="400" width="235" height="92" rx="3" fill="#FFFFFF" stroke="#7F1D1D" stroke-width="2"/>
      <text x="1127" y="428" text-anchor="middle" font-size="12" font-weight="700" fill="#7F1D1D">Appropriate Specialist Care</text>
      <text x="1127" y="444" text-anchor="middle" font-size="12" font-weight="700" fill="#7F1D1D">Complex &amp; ESRD [Stock 7]</text>
      <text x="1127" y="470" text-anchor="middle" font-size="13.5" font-weight="800" fill="#0F172A" font-family="JetBrains Mono, monospace">${fmtM(snap.appropriate_specialist_care_complex_t2dm_and_esrd)} (NOT Bypass)</text>

      <rect x="30" y="395" width="490" height="98" rx="6" fill="#FEF2F2" stroke="#FECACA" stroke-width="1.5"/>
      <text x="48" y="420" font-size="12" font-weight="800" fill="#991B1B">YEAR ${Math.round(snap.year)} BYPASSERS &amp; EXCESS BYPASS COST (Goals 3 &amp; 5):</text>
      <text x="48" y="448" font-size="20" font-weight="800" fill="#DC2626" font-family="JetBrains Mono, monospace">${fmtM(snap.total_active_bypasser_patients)} people · ${(snap.excess_expenditure_from_bypassing_monthly / 1e6).toFixed(0)}M baht/mo excess</text>
      <text x="48" y="474" font-size="11.5" fill="#475569">Patient trust: ${(snap.patient_trust_in_primary_care * 100).toFixed(0)}% · Provider trust: ${(snap.provider_trust_in_primary_care * 100).toFixed(0)}% · Commitment: ${(snap.first_contact_commitment_to_pc * 100).toFixed(0)}%</text>
    </svg>
  `;
}

function renderSynthesizedCLD() {
  const host = document.getElementById('cld-live-svg');
  if (!host || !currentSeries.length) return;
  const idx = Math.min(currentSeries.length - 1, Math.max(0, Math.round(((state.scrubYear - 2026) * 12) / SAVE_STEP)));
  const s = currentSeries[idx];
  const pct = v => `${(v * 100).toFixed(0)}%`;

  host.innerHTML = `
    <svg viewBox="0 0 1280 620" style="width:100%; height:auto; display:block;">
      <defs>
        <marker id="cld-pos" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#0284C7"/>
        </marker>
        <marker id="cld-neg" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#E11D48"/>
        </marker>
      </defs>

      <!-- Financing Levers Box (Left) -->
      <rect x="16" y="18" width="248" height="584" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.4"/>
      <text x="140" y="42" text-anchor="middle" font-size="11.5" font-weight="800" fill="#0F172A">5 INTEGRATED FINANCING LEVERS</text>
      <text x="140" y="57" text-anchor="middle" font-size="10" fill="#64748B">(Capital Investment + Service Improvement)</text>

      <rect x="28" y="76" width="224" height="68" rx="6" fill="#EFF6FF" stroke="#0057B8" stroke-width="1.5"/>
      <text x="140" y="98" text-anchor="middle" font-size="11" font-weight="700" fill="#0057B8">Policy #1: Clinic &amp; POCT CapEx</text>
      <text x="140" y="115" text-anchor="middle" font-size="10" fill="#334155">POCT ready: ${pct(s.poct_equipped_team_share)} · Modern: ${pct(s.modernized_clinic_share)}</text>
      <text x="140" y="132" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0057B8">${state.p1On ? (state.p1Budget / 1e9).toFixed(1) + 'B/yr' : 'OFF (BAU)'}</text>

      <rect x="28" y="166" width="224" height="74" rx="6" fill="#ECFDF5" stroke="#047857" stroke-width="1.5"/>
      <text x="140" y="188" text-anchor="middle" font-size="11" font-weight="700" fill="#047857">Policy #2: Workforce &amp; Outreach</text>
      <text x="140" y="205" text-anchor="middle" font-size="10" fill="#334155">Active PC Teams: ${Math.round(s.active_multidisciplinary_pc_teams).toLocaleString()} / 6,700</text>
      <text x="140" y="223" text-anchor="middle" font-size="10.5" font-weight="700" fill="#047857">${state.p2On ? (state.p2Budget / 1e9).toFixed(1) + 'B/yr' : 'OFF (5,123 BAU)'}</text>

      <rect x="28" y="262" width="224" height="74" rx="6" fill="#FFFBEB" stroke="#B45309" stroke-width="1.5"/>
      <text x="140" y="284" text-anchor="middle" font-size="11" font-weight="700" fill="#B45309">Policy #3: Blended CDE &amp; DSMS</text>
      <text x="140" y="301" text-anchor="middle" font-size="10" fill="#334155">IFG DPP: ${pct(s.ifg_prevention_coverage)} · DSMS: ${pct(s.pc_dsms_coverage)}</text>
      <text x="140" y="319" text-anchor="middle" font-size="10.5" font-weight="700" fill="#B45309">${state.p3On ? (state.p3Budget / 1e9).toFixed(1) + 'B/yr' : 'OFF (BAU)'}</text>

      <rect x="28" y="358" width="224" height="82" rx="6" fill="#FAF5FF" stroke="#6D28D9" stroke-width="1.5"/>
      <text x="140" y="380" text-anchor="middle" font-size="11" font-weight="700" fill="#6D28D9">Policies #4 &amp; #5: Shared EMR</text>
      <text x="140" y="395" text-anchor="middle" font-size="11" font-weight="700" fill="#6D28D9">&amp; Whole-Journey Pathway VBP</text>
      <text x="140" y="413" text-anchor="middle" font-size="10" fill="#334155">Network Integration: ${pct(s.cross_setting_care_integration)}</text>
      <text x="140" y="430" text-anchor="middle" font-size="10.5" font-weight="700" fill="#6D28D9">${state.p4On ? (state.p4Budget / 1e9).toFixed(1) + 'B/yr' : 'OFF (Siloed DRG)'}</text>

      <rect x="28" y="462" width="224" height="122" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.2"/>
      <text x="140" y="484" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1E293B">CLD LINK POLARITY LEGEND</text>
      <line x1="44" y1="506" x2="88" y2="506" stroke="#0284C7" stroke-width="2.5" marker-end="url(#cld-pos)"/>
      <text x="98" y="510" font-size="10.5" fill="#0284C7" font-weight="700">(+) Same-direction causal link</text>
      <line x1="44" y1="532" x2="88" y2="532" stroke="#E11D48" stroke-width="2.5" marker-end="url(#cld-neg)"/>
      <text x="98" y="536" font-size="10.5" fill="#E11D48" font-weight="700">(−) Opposite-direction link</text>
      <text x="44" y="562" font-size="10" fill="#475569">‖  Accumulation / perception delay</text>
      <text x="44" y="577" font-size="10" fill="#475569">Values shown at Year ${Math.round(s.year)}</text>

      <!-- Curved Zero-Crossing Causal Links -->
      <!-- R1 Circle (Center: PHC Engagement -> Quality -> Control -> Patient Trust -> Engagement) -->
      <path d="M 605 430 Q 690 455 765 430" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#cld-pos)"/>
      <text x="688" y="456" font-size="12" font-weight="800" fill="#0284C7">+</text>
      <path d="M 825 395 Q 855 340 825 288" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#cld-pos)"/>
      <text x="850" y="345" font-size="11.5" font-weight="800" fill="#0284C7">+ ‖</text>
      <path d="M 755 258 Q 685 232 612 258" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#cld-pos)"/>
      <text x="680" y="238" font-size="11.5" font-weight="800" fill="#0284C7">+ ‖</text>
      <path d="M 560 290 Q 535 345 560 395" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#cld-pos)"/>
      <text x="532" y="346" font-size="12" font-weight="800" fill="#0284C7">+</text>

      <!-- R2 Loop (Patient Trust -> First-Contact Commitment -> PHC Engagement) -->
      <path d="M 505 272 Q 415 295 395 345" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#cld-pos)"/>
      <text x="425" y="294" font-size="11.5" font-weight="800" fill="#0284C7">+ ‖</text>
      <path d="M 415 392 Q 455 432 508 426" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#cld-pos)"/>
      <text x="452" y="432" font-size="12" font-weight="800" fill="#0284C7">+</text>

      <!-- B1 Loop (PHC Engagement -> PC Workload -> Rushed Visits -> Quality) -->
      <path d="M 585 445 Q 620 515 665 545" fill="none" stroke="#0284C7" stroke-width="2.3" marker-end="url(#cld-pos)"/>
      <text x="605" y="512" font-size="11.5" font-weight="800" fill="#0284C7">+ ‖</text>
      <path d="M 745 545 Q 795 510 812 446" fill="none" stroke="#E11D48" stroke-width="2.4" marker-end="url(#cld-neg)"/>
      <text x="795" y="512" font-size="13" font-weight="800" fill="#E11D48">−</text>
      <!-- PC Capacity relieves Workload -->
      <path d="M 465 558 Q 555 582 640 562" fill="none" stroke="#E11D48" stroke-width="2.3" marker-end="url(#cld-neg)"/>
      <text x="552" y="586" font-size="13" font-weight="800" fill="#E11D48">−</text>

      <!-- R3 / R4 Loop (Shifting the Burden: Low Trust -> Bypassing -> Non-PHC Advantage -> Erodes Commitment) -->
      <path d="M 580 242 Q 618 196 645 162" fill="none" stroke="#E11D48" stroke-width="2.4" marker-end="url(#cld-neg)"/>
      <text x="624" y="205" font-size="13" font-weight="800" fill="#E11D48">−</text>
      <path d="M 668 128 Q 675 98 682 78" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#cld-pos)"/>
      <text x="686" y="108" font-size="11.5" font-weight="800" fill="#0284C7">+</text>
      <path d="M 615 62 Q 475 78 425 148" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#cld-pos)"/>
      <text x="498" y="78" font-size="12" font-weight="800" fill="#0284C7">+</text>
      <path d="M 392 192 Q 362 268 378 342" fill="none" stroke="#E11D48" stroke-width="2.4" marker-end="url(#cld-neg)"/>
      <text x="352" y="272" font-size="12.5" font-weight="800" fill="#E11D48">− ‖</text>

      <!-- B3 Loop (Hospital Bypassers -> Hospital Congestion -> Hospital Adequacy) -->
      <path d="M 775 56 Q 885 35 975 56" fill="none" stroke="#0284C7" stroke-width="2.3" marker-end="url(#cld-pos)"/>
      <text x="875" y="38" font-size="11.5" font-weight="800" fill="#0284C7">+ ‖</text>
      <path d="M 1015 86 Q 975 128 925 144" fill="none" stroke="#E11D48" stroke-width="2.3" marker-end="url(#cld-neg)"/>
      <text x="982" y="128" font-size="13" font-weight="800" fill="#E11D48">−</text>
      <path d="M 835 144 Q 775 118 738 82" fill="none" stroke="#0284C7" stroke-width="2.2" marker-end="url(#cld-pos)"/>
      <text x="772" y="125" font-size="12" font-weight="800" fill="#0284C7">+</text>

      <!-- B5 & R5 Loops (Controlled PC -> Provider Trust -> Counter-Referral vs Hospital Case Retention) -->
      <path d="M 885 268 Q 945 250 1002 268" fill="none" stroke="#0284C7" stroke-width="2.4" marker-end="url(#cld-pos)"/>
      <text x="942" y="250" font-size="11.5" font-weight="800" fill="#0284C7">+ ‖</text>
      <path d="M 1028 248 Q 985 212 945 198" fill="none" stroke="#0284C7" stroke-width="2.3" marker-end="url(#cld-pos)"/>
      <text x="992" y="216" font-size="12" font-weight="800" fill="#0284C7">+</text>
      <path d="M 855 186 Q 765 145 722 84" fill="none" stroke="#E11D48" stroke-width="2.3" marker-end="url(#cld-neg)"/>
      <text x="775" y="158" font-size="13" font-weight="800" fill="#E11D48">−</text>

      <!-- R5 Case Retention -->
      <path d="M 1105 252 Q 1152 218 1168 182" fill="none" stroke="#E11D48" stroke-width="2.3" marker-end="url(#cld-neg)"/>
      <text x="1152" y="224" font-size="13" font-weight="800" fill="#E11D48">−</text>
      <path d="M 1165 142 Q 1135 98 1085 76" fill="none" stroke="#0284C7" stroke-width="2.3" marker-end="url(#cld-pos)"/>
      <text x="1142" y="102" font-size="12" font-weight="800" fill="#0284C7">+</text>

      <!-- B6 & R6 Specialist Consultation Openness -->
      <path d="M 1085 294 Q 1125 345 1135 395" fill="none" stroke="#0284C7" stroke-width="2.3" marker-end="url(#cld-pos)"/>
      <text x="1124" y="348" font-size="12" font-weight="800" fill="#0284C7">+</text>
      <path d="M 1095 72 Q 1265 195 1185 395" fill="none" stroke="#E11D48" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#cld-neg)"/>
      <text x="1235" y="245" font-size="12.5" font-weight="800" fill="#E11D48">− (R6)</text>
      <path d="M 1085 426 Q 965 452 885 426" fill="none" stroke="#0284C7" stroke-width="2.3" marker-end="url(#cld-pos)"/>
      <text x="985" y="456" font-size="12" font-weight="800" fill="#0284C7">+</text>

      <!-- Loop Indicator Badges -->
      <text x="688" y="342" text-anchor="middle" font-size="12" font-weight="800" fill="#0284C7">↺ R1a/b: PHC Competence</text>
      <text x="688" y="357" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0284C7">&amp; Care Experience</text>
      <text x="478" y="356" text-anchor="middle" font-size="11.5" font-weight="800" fill="#2563EB">↺ R2: First-Contact</text>
      <text x="698" y="498" text-anchor="middle" font-size="11.5" font-weight="800" fill="#E11D48">↻ B1: Load Saturation</text>
      <text x="518" y="155" text-anchor="middle" font-size="11.5" font-weight="800" fill="#DC2626">↺ R3/R4: Non-PHC Addiction</text>
      <text x="885" y="88" text-anchor="middle" font-size="11" font-weight="800" fill="#B91C1C">↻ B3: OPD Congestion</text>
      <text x="905" y="226" text-anchor="middle" font-size="11" font-weight="800" fill="#047857">↺ B5: Refer-Back</text>
      <text x="1085" y="152" text-anchor="middle" font-size="11" font-weight="800" fill="#E11D48">↻ R5: Retention</text>
      <text x="1015" y="372" text-anchor="middle" font-size="11" font-weight="800" fill="#0284C7">↻ B6: Tele-Consult</text>

      <!-- CLD Variable Nodes (Text Pills with Live Simulated Values!) -->
      <g font-family="Inter, sans-serif" text-anchor="middle">
        <rect x="492" y="248" width="144" height="42" rx="6" fill="#FAF5FF" stroke="#7C3AED" stroke-width="1.8"/>
        <text x="564" y="266" font-size="11" font-weight="800" fill="#6D28D9">Patient Trust in PC</text>
        <text x="564" y="282" font-size="11" font-weight="700" fill="#1E293B">${pct(s.patient_trust_in_primary_care)}</text>

        <rect x="302" y="348" width="154" height="42" rx="6" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.8"/>
        <text x="379" y="366" font-size="11" font-weight="800" fill="#1D4ED8">First-Contact Commit</text>
        <text x="379" y="382" font-size="11" font-weight="700" fill="#1E293B">${pct(s.first_contact_commitment_to_pc)}</text>

        <rect x="492" y="400" width="148" height="42" rx="6" fill="#ECFDF5" stroke="#047857" stroke-width="1.8"/>
        <text x="566" y="418" font-size="11" font-weight="800" fill="#047857">Appropriate PC Panel</text>
        <text x="566" y="434" font-size="11" font-weight="700" fill="#1E293B">${(s.appropriate_pc_panel_uncomplicated_t2dm / 1e6).toFixed(2)}M people</text>

        <rect x="748" y="400" width="152" height="42" rx="6" fill="#F0FDFA" stroke="#0F766E" stroke-width="1.6"/>
        <text x="824" y="418" font-size="11" font-weight="700" fill="#0F766E">PHC Care Quality</text>
        <text x="824" y="434" font-size="11" font-weight="700" fill="#1E293B">Cap: ${pct(s.pc_clinical_capability)}</text>

        <rect x="748" y="248" width="152" height="42" rx="6" fill="#ECFDF5" stroke="#047857" stroke-width="1.8"/>
        <text x="824" y="266" font-size="11" font-weight="800" fill="#047857">Controlled Share in PC</text>
        <text x="824" y="282" font-size="11" font-weight="700" fill="#1E293B">${pct(s.controlled_glycemic_share_in_pc)} HbA1c&lt;7%</text>

        <rect x="632" y="538" width="146" height="42" rx="6" fill="#FFFBEB" stroke="#D97706" stroke-width="1.6"/>
        <text x="705" y="556" font-size="11" font-weight="700" fill="#B45309">PC Workload Pressure</text>
        <text x="705" y="572" font-size="11" font-weight="700" fill="#1E293B">${s.pc_workload_pressure.toFixed(2)}x capacity</text>

        <rect x="312" y="538" width="154" height="42" rx="6" fill="#ECFDF5" stroke="#047857" stroke-width="1.8"/>
        <text x="389" y="556" font-size="11" font-weight="800" fill="#047857">Active PC Teams</text>
        <text x="389" y="572" font-size="11" font-weight="700" fill="#1E293B">${Math.round(s.active_multidisciplinary_pc_teams).toLocaleString()} teams</text>

        <text x="660" y="152" font-size="11" font-weight="700" fill="#EA580C">willingness to bypass PHC</text>

        <rect x="612" y="40" width="166" height="42" rx="6" fill="#FEF2F2" stroke="#DC2626" stroke-width="2"/>
        <text x="695" y="58" font-size="11" font-weight="800" fill="#DC2626">Hospital Bypassers [3 &amp; 5]</text>
        <text x="695" y="74" font-size="11" font-weight="700" fill="#991B1B">${(s.total_active_bypasser_patients / 1e6).toFixed(2)}M people</text>

        <rect x="330" y="148" width="152" height="42" rx="6" fill="#FFF1F2" stroke="#E11D48" stroke-width="1.5"/>
        <text x="406" y="166" font-size="10.5" font-weight="700" fill="#BE123C">non-PHC value advantage</text>
        <text x="406" y="182" font-size="11" font-weight="700" fill="#1E293B">${pct(s.perceived_non_phc_value_advantage)}</text>

        <rect x="968" y="42" width="156" height="42" rx="6" fill="#FEF2F2" stroke="#B91C1C" stroke-width="1.6"/>
        <text x="1046" y="60" font-size="11" font-weight="700" fill="#991B1B">Hospital OPD Workload</text>
        <text x="1046" y="76" font-size="10.5" font-weight="700" fill="#1E293B">${(s.monthly_hospital_bypass_visits / 1e3).toFixed(0)}k bypass vis/mo</text>

        <text x="882" y="154" font-size="10.5" font-weight="700" fill="#991B1B">hospital OPD adequacy (${pct(s.hospital_opd_adequacy)})</text>

        <rect x="996" y="248" width="148" height="42" rx="6" fill="#F0FDFA" stroke="#0D9488" stroke-width="1.8"/>
        <text x="1070" y="266" font-size="11" font-weight="800" fill="#0F766E">Provider Trust in PC</text>
        <text x="1070" y="282" font-size="11" font-weight="700" fill="#1E293B">${pct(s.provider_trust_in_primary_care)}</text>

        <text x="898" y="194" font-size="10.5" font-weight="700" fill="#047857">refer-back (${(s.counter_referring_bypassers_back_to_pc / 1e3).toFixed(1)}k/mo)</text>
        <text x="1175" y="166" font-size="10.5" font-weight="700" fill="#DC2626">case retention in OPD</text>

        <rect x="1072" y="400" width="164" height="42" rx="6" fill="#F0F9FF" stroke="#0284C7" stroke-width="1.6"/>
        <text x="1154" y="418" font-size="11" font-weight="700" fill="#0369A1">specialist consult openness</text>
        <text x="1154" y="434" font-size="11" font-weight="700" fill="#1E293B">${pct(s.specialist_consultation_openness)}</text>

        <rect x="975" y="532" width="285" height="54" rx="6" fill="#F8FAFC" stroke="#7F1D1D" stroke-width="1.6"/>
        <text x="1117" y="553" font-size="10.5" font-weight="800" fill="#7F1D1D">PRESERVED NECESSARY REFERRAL [Stock 7]</text>
        <text x="1117" y="572" font-size="11" font-weight="700" fill="#1E293B">Specialist &amp; ESRD: ${(s.appropriate_specialist_care_complex_t2dm_and_esrd / 1e6).toFixed(2)}M (NOT Bypass)</text>
      </g>
    </svg>
  `;
}

function updateSimulation() {
  syncKnobsUI();

  currentBauCustom = Math.abs(state.discountRate - 0.03) < 1e-6
    ? bauSeries
    : simulateStellaModel({ annual_discount_rate: state.discountRate }, SAVE_STEP);

  currentSeries = simulateStellaModel(buildOverrides(), SAVE_STEP);

  const bEnd = currentBauCustom[currentBauCustom.length - 1];
  const sEnd = currentSeries[currentSeries.length - 1];

  const pvSaveB = (bEnd.pv_total_health_system_expenditure - sEnd.pv_total_health_system_expenditure) / 1e9;
  const pvBypassSaveB = (bEnd.pv_excess_bypass_expenditure - sEnd.pv_excess_bypass_expenditure) / 1e9;
  const qalyGainM = (sEnd.pv_cohort_qalys - bEnd.pv_cohort_qalys) / 1e6;
  const nmbB = ((sEnd.pv_cohort_qalys - bEnd.pv_cohort_qalys) * state.wtpPerQaly +
    (bEnd.pv_total_health_system_expenditure - sEnd.pv_total_health_system_expenditure)) / 1e9;

  const annSpendB = (
    (state.p1On ? state.p1Budget : 0) +
    (state.p2On ? state.p2Budget : 0) +
    (state.p3On ? state.p3Budget : 0) +
    (state.p4On ? state.p4Budget : 0)
  ) / 1e9;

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

  const bypSavEl = document.getElementById('kpi-bypass-savings');
  if (bypSavEl) {
    bypSavEl.textContent = `${pvBypassSaveB >= 0 ? '+' : ''}${pvBypassSaveB.toFixed(1)}B`;
    bypSavEl.style.color = pvBypassSaveB >= 0 ? '#BE123C' : '#64748B';
  }

  document.getElementById('kpi-qalys').textContent = `${qalyGainM >= 0 ? '+' : ''}${qalyGainM.toFixed(2)}M`;
  document.getElementById('kpi-breakeven').textContent = breakEven;
  document.getElementById('kpi-onset-prevented').textContent =
    `${((bEnd.cumulative_new_t2dm_onset - sEnd.cumulative_new_t2dm_onset) / 1e6).toFixed(2)}M`;
  document.getElementById('kpi-dka-cut').textContent =
    `${(((sEnd.monthly_dka_admissions - bEnd.monthly_dka_admissions) / bEnd.monthly_dka_admissions) * 100).toFixed(1)}%`;

  // Render ALL 5 GOALS simultaneously!
  GOAL_DEFS.forEach((g, idx) => {
    const vKey = state.goalVars[idx];
    const meta = g.options[vKey];
    renderMinimizationChart(`goal-box-${idx}`, `goal-foot-${idx}`, `goal-pill-${idx}`, vKey, meta);
  });

  // Tab 4 auxiliary charts
  renderMinimizationChart('cost-chart-0', 'cost-foot-0', 'cost-pill-0', 'hospital_bypass_opd_cost_monthly', EXTRA_METRICS.hospital_bypass_opd_cost_monthly);
  renderMinimizationChart('cost-chart-1', 'cost-foot-1', 'cost-pill-1', 'esrd_patients_in_specialist_care', EXTRA_METRICS.esrd_patients_in_specialist_care);

  renderBypasserSFD();
  renderSynthesizedCLD();
}

function initSelectorsAndTabs() {
  GOAL_DEFS.forEach((g, idx) => {
    const sel = document.getElementById(`goal-sel-${idx}`);
    if (!sel) return;
    sel.innerHTML = Object.entries(g.options)
      .map(([k, m]) => `<option value="${k}" ${state.goalVars[idx] === k ? 'selected' : ''}>${m.label}</option>`)
      .join('');
    sel.addEventListener('change', e => {
      state.goalVars[idx] = e.target.value;
      updateSimulation();
    });
  });

  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(btn.dataset.target)?.classList.add('active');
    });
  });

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

  const optModeSel = document.getElementById('opt-objective-sel');
  if (optModeSel) {
    optModeSel.addEventListener('change', e => {
      state.optObjective = e.target.value;
    });
  }

  document.getElementById('btn-auto-opt')?.addEventListener('click', () => {
    const curSum =
      (state.p1On ? state.p1Budget : 0) +
      (state.p2On ? state.p2Budget : 0) +
      (state.p3On ? state.p3Budget : 0) +
      (state.p4On ? state.p4Budget : 0);
    const budgetEnvelope = curSum >= 4e9 ? curSum : 12e9;
    const res = optimizePortfolio(budgetEnvelope, state.optObjective, {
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
      renderSynthesizedCLD();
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
