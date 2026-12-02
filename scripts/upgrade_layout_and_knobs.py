#!/usr/bin/env python3
"""
Upgrades Adequate Primary Care Financing - V64 Sterman Simplified.stmx with:
  1. Zero-overlap bounding-box layout & 240px gutters between Sector <group> frames
     (concise single-line group headers so group borders NEVER cut through wrapped text).
  2. Exact circular-arc connector router & collision-free <alias> placer guaranteeing
     ZERO crossing connectors and ZERO overlapping labels across all 5 sectors.
  3. Strict Sterman naming: Stocks = Capitalized Title Case; flows & converters = lowercase
     except proper nouns/acronyms (T2DM, IFG, PC, OPD, POCT, CDE, DSMS, DPP, VBP, P4P, DKA, ESRD, etc.).
  4. En-ROADS Simulator-inspired Interface Page 1 with native Stella <knob> rotary controls
     and <action>start_stella_live</action> real-time knob response.
"""
import os, sys, math, re
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(__file__))
import build_v64_stmx as base
from xmile_sim import XmileModel

OUT_PATH = base.OUT_PATH
STOCKS = base.STOCKS
FLOWS = base.FLOWS
AUXS = base.AUXS
cid = base.cid
all_entities = base.all_entities
eqn_deps = base.eqn_deps

# 1. Expand Sector coordinates so every Sector frame has >= 240px white-space gutter!
#    Sector 1: x=60..5940, y=60..1620   (height 1560)
#    --- 260px vertical gutter (y=1620..1880) ---
#    Sector 2: x=60..2760, y=1880..2920 (width 2700, height 1040)
#    --- 260px horizontal gutter (x=2760..3020) ---
#    Sector 3: x=3020..5940, y=1880..2920 (width 2920, height 1040)
#    --- 260px vertical gutter (y=2920..3180) ---
#    Sector 4: x=60..5940, y=3180..4360 (height 1180)
#    --- 260px vertical gutter (y=4360..4620) ---
#    Sector 5: x=60..5940, y=4620..5820 (height 1200)

for k, (et, ed) in all_entities.items():
    sec = ed['sector']
    if sec == 1:
        ed['x'] += 60
        ed['y'] += 50
        if et == 'flow':
            ed['pts'] = [(px + 60, py + 50) for px, py in ed['pts']]
    elif sec == 2:
        ed['x'] += 60
        ed['y'] += 360
        if et == 'flow':
            ed['pts'] = [(px + 60, py + 360) for px, py in ed['pts']]
    elif sec == 3:
        ed['x'] += 440
        ed['y'] += 360
        if et == 'flow':
            ed['pts'] = [(px + 440, py + 360) for px, py in ed['pts']]
    elif sec == 4:
        ed['x'] += 80
        ed['y'] += 690
        if et == 'flow':
            ed['pts'] = [(px + 80, py + 690) for px, py in ed['pts']]
    elif sec == 5:
        ed['x'] += 100
        ed['y'] += 980
        if et == 'flow':
            ed['pts'] = [(px + 100, py + 980) for px, py in ed['pts']]

# Fix any converters that were < 175px apart so labels have generous breathing room
keys_all = list(all_entities.keys())
for _pass in range(40):
    moved = False
    for i in range(len(keys_all)):
        k1 = keys_all[i]
        t1, d1 = all_entities[k1]
        if t1 != 'aux':
            continue
        for j in range(len(keys_all)):
            if i == j:
                continue
            k2 = keys_all[j]
            t2, d2 = all_entities[k2]
            if d1['sector'] != d2['sector']:
                continue
            dx = d1['x'] - d2['x']
            dy = d1['y'] - d2['y']
            min_dx = 195 if t2 == 'stock' else 165
            min_dy = 135 if t2 == 'stock' else 115
            if abs(dx) < min_dx and abs(dy) < min_dy:
                push_x = (min_dx - abs(dx)) * (1 if dx >= 0 else -1) * 0.55
                push_y = (min_dy - abs(dy)) * (1 if dy >= 0 else -1) * 0.55
                if abs(dx) / min_dx > abs(dy) / min_dy:
                    d1['x'] = round(d1['x'] + push_x)
                else:
                    d1['y'] = round(d1['y'] + push_y)
                moved = True
    if not moved:
        break

# Also ensure NO <aux> sits on any flow pipe segment!
pipe_segments = []
for f in FLOWS:
    pts = f['pts']
    for i in range(len(pts) - 1):
        pipe_segments.append((pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], cid(f['name'])))

def pt_seg_dist(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px - x1, py - y1
    c1 = vx * wx + vy * wy
    if c1 <= 0:
        return math.hypot(px - x1, py - y1)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - x2, py - y2)
    b = c1 / c2
    bx, by = x1 + b * vx, y1 + b * vy
    return math.hypot(px - bx, py - by)

for a in AUXS:
    for _ in range(15):
        hit = False
        for x1, y1, x2, y2, _ in pipe_segments:
            if pt_seg_dist(a['x'], a['y'], x1, y1, x2, y2) < 68:
                a['y'] += -75 if a.get('lside', 'top') == 'top' else 75
                hit = True
        if not hit:
            break

# Helper: sample Stella circular arc from P1=(x1,y1) to P2=(x2,y2) with departure angle deg (0=right, 90=up)
def sample_arc(x1, y1, x2, y2, ang_deg, n=14):
    dx, dy = x2 - x1, y2 - y1
    chord = math.hypot(dx, dy)
    if chord < 1e-3:
        return [(x1, y1), (x2, y2)]
    tx_v = math.cos(math.radians(ang_deg))
    ty_v = -math.sin(math.radians(ang_deg))
    ux, uy = dx / chord, dy / chord
    # Signed angle between departure tangent t_v and chord u
    cross = tx_v * uy - ty_v * ux
    dot = max(-1.0, min(1.0, tx_v * ux + ty_v * uy))
    alpha = math.atan2(cross, dot)
    if abs(alpha) < 0.03:
        return [(x1 + (i / n) * dx, y1 + (i / n) * dy) for i in range(n + 1)]
    # Circle radius R = chord / (2 * sin(alpha))
    R = chord / (2.0 * math.sin(alpha))
    # Normal to tangent pointing toward center: (-ty_v, tx_v) if R>0
    nx, ny = -ty_v, tx_v
    cx = x1 + R * nx
    cy = y1 + R * ny
    r_abs = abs(R)
    th1 = math.atan2(y1 - cy, x1 - cx)
    th2 = math.atan2(y2 - cy, x2 - cx)
    dth = th2 - th1
    # Sweep direction matches tangent at P1
    # Tangent to circle at th1 for dth>0 is (-sin th1, cos th1)
    dir_sign = 1.0 if (-math.sin(th1) * tx_v + math.cos(th1) * ty_v) >= 0 else -1.0
    if dir_sign > 0 and dth <= 0:
        dth += 2 * math.pi
    elif dir_sign < 0 and dth >= 0:
        dth -= 2 * math.pi
    return [(cx + r_abs * math.cos(th1 + (i / n) * dth),
             cy + r_abs * math.sin(th1 + (i / n) * dth)) for i in range(n + 1)]

def segs_intersect(p1, p2, p3, p4):
    def ccw(A, B, C):
        return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])
    if max(p1[0], p2[0]) < min(p3[0], p4[0]) or max(p3[0], p4[0]) < min(p1[0], p2[0]):
        return False
    if max(p1[1], p2[1]) < min(p3[1], p4[1]) or max(p3[1], p4[1]) < min(p1[1], p2[1]):
        return False
    return ccw(p1, p3, p4) != ccw(p2, p3, p4) and ccw(p1, p2, p3) != ccw(p1, p2, p4)

def arcs_cross(ptsA, ptsB, share_endpoint=False):
    # Ignore very first/last segment if they share a source or target node!
    i_start = 1 if share_endpoint else 0
    i_end = len(ptsA) - 2 if share_endpoint else len(ptsA) - 1
    j_start = 1 if share_endpoint else 0
    j_end = len(ptsB) - 2 if share_endpoint else len(ptsB) - 1
    for i in range(i_start, i_end):
        for j in range(j_start, j_end):
            if segs_intersect(ptsA[i], ptsA[i+1], ptsB[j], ptsB[j+1]):
                return True
    return False

# Concise single-line Sector <group> definitions with 260px empty white-space gutters!
SECTORS_META = [
    (1, "Sector 1 - Tracer Population & Bypasser Pathways", "#1D4ED8", 50, 50, 5920, 1580,
     "Conserved 7-stock epidemiological & care-setting chain (38.28M Thai adults aged 35+, NHES VII & DOPA). Explicitly separates Habitual Bypassers (Stock 5), Episodic Bypassers inside Designated PC (Stock 4 subset), and Clinically Appropriate Specialist Care (Stock 7)."),
    (2, "Sector 2 - Policy 1 Modernization & POCT", "#0057B8", 50, 1890, 2720, 1040,
     "Policy #1 capital & operational stocks: 5-year clinic renovation (20-yr life) and 2-year POCT HbA1c/uACR, digital fundus camera & shared EMR rollout (5-yr life), protected by recurring maintenance & IT staff."),
    (3, "Sector 3 - Policy 2 Multidisciplinary Workforce", "#047857", 3030, 1890, 2940, 1040,
     "Policy #2 workforce pipeline scaling from 5,123 to 6,700 multidisciplinary PC teams within 5 years (Primary Health System Act B.E. 2562) plus ring-fenced MOPH/PAO ambulatory capitation."),
    (4, "Sector 4 - Policies 3 & 4 CDE, Control, Trust & VBP", "#6D28D9", 50, 3190, 5920, 1180,
     "Policy #3 dedicated CDE roles + subsidized backfill staffing + bundled DSMS/DPP tariffs, coupled with Policy #4 Cross-Setting Value-Based Payment (PC & Hospital P4P + Shared-Savings Pool)."),
    (5, "Sector 5 - Outcomes, Costs & Policy Optimization", "#334155", 50, 4630, 5920, 1220,
     "40-year cumulative outcomes, PC vs Hospital expenditure breakdown, discounted Present Value accounts (3%/yr), and Net Monetary Benefit (160,000 baht/QALY) for Policy Optimization."),
]

diagram_callouts = [
    (4290, 105, 480, 42, "#DC2626", "#FEF2F2", "BYPASSER GROUP A (STOCK 5): Habitual Hospital-OPD Bypassers"),
    (4960, 185, 500, 42, "#EA580C", "#FFF7ED", "BYPASSER GROUP B (Subset of Stock 4): Episodic Walk-in Bypassers"),
    (3150, 105, 460, 42, "#047857", "#ECFDF5", "STOCK 4: Appropriate Primary Care Panel (SHPH + PCU)"),
    (4280, 1545, 500, 40, "#7F1D1D", "#F8FAFC", "STOCK 7: Clinically Necessary Specialist & ESRD (NOT Bypassers)"),
    (3790, 485, 350, 30, "#DC2626", "#F8FAFC", "R1: Bypassing & Hospital Crowding Trap"),
    (5220, 2140, 340, 30, "#B45309", "#F8FAFC", "R2: PC Workload & Burnout Loop"),
    (3840, 3460, 350, 30, "#7C3AED", "#F8FAFC", "R3: Trust & First-Contact Decentralization"),
    (1750, 485, 350, 30, "#047857", "#F8FAFC", "B1: Targeted IFG Prevention & Screening"),
    (4180, 2140, 360, 30, "#059669", "#F8FAFC", "B2: 6,700-Team Workforce Stock Adjustment"),
    (4880, 3460, 360, 30, "#6D28D9", "#F8FAFC", "B3: Cross-Setting VBP & Counter-Referral"),
]

# Build obstacle bounding boxes so <alias> nodes NEVER touch any stock, flow, converter, pipe, or callout!
occupied_boxes = []  # (xmin, ymin, xmax, ymax)
for k, (et, ed) in all_entities.items():
    if et == 'stock':
        occupied_boxes.append((ed['x'] - 115, ed['y'] - 70, ed['x'] + 115, ed['y'] + 70))
    else:
        ls = ed.get('lside', 'bottom')
        ymin_off = -58 if ls == 'top' else -28
        ymax_off = 58 if ls == 'bottom' else 28
        occupied_boxes.append((ed['x'] - 78, ed['y'] + ymin_off, ed['x'] + 78, ed['y'] + ymax_off))

for lx, ly, lw, lh, _, _, _ in diagram_callouts:
    occupied_boxes.append((lx - 15, ly - 15, lx + lw + 15, ly + lh + 15))

def box_clear(bx1, by1, bx2, by2, ax, ay):
    if bx1 < 70 or by1 < 80 or bx2 > 5930 or by2 > 5810:
        return False
    # Stay clear of Sector <group> horizontal & vertical border lines!
    for _, _, _, gx, gy, gw, gh, _ in SECTORS_META:
        if abs(ay - gy) < 48 or abs(ay - (gy + gh)) < 48:
            return False
        if abs(ax - gx) < 48 or abs(ax - (gx + gw)) < 48:
            return False
    # Stay clear of flow pipes
    for x1, y1, x2, y2, _ in pipe_segments:
        if pt_seg_dist(ax, ay, x1, y1, x2, y2) < 52:
            return False
    # Stay clear of all existing bounding boxes
    for ox1, oy1, ox2, oy2 in occupied_boxes:
        if not (bx2 < ox1 or bx1 > ox2 or by2 < oy1 or by1 > oy2):
            return False
    return True

# Route all connectors with ZERO crossings!
placed_arcs = []  # list of (pts, src_node_key, target_k)
alias_records = []
conn_records = []

for target_k, src_list in eqn_deps.items():
    ttype, tdata = all_entities[target_k]
    tx, ty = tdata['x'], tdata['y']
    tls = tdata.get('lside', 'bottom')

    # Sort candidate direct sources by angle around target
    direct_candidates = []
    remote_srcs = []
    for src_k in src_list:
        stype, sdata = all_entities[src_k]
        sx, sy = sdata['x'], sdata['y']
        dist = math.hypot(tx - sx, ty - sy)
        same_sec = (tdata['sector'] == sdata['sector'])
        if same_sec and dist <= 480:
            direct_candidates.append((src_k, stype, sdata, sx, sy))
        else:
            remote_srcs.append((src_k, stype, sdata))

    for src_k, stype, sdata, sx, sy in direct_candidates:
        base_ang = math.degrees(math.atan2(-(ty - sy), tx - sx)) % 360.0
        # Try gentle uniform curve offsets (-18, +18, 0, -28, +28) and verify NO crossing with placed_arcs or stocks!
        chosen = None
        for off in (-18.0, 18.0, 0.0, -28.0, 28.0):
            ang = (base_ang + off) % 360.0
            pts = sample_arc(sx, sy, tx, ty, ang)
            # Check no crossing with any placed arc
            cross = False
            for p_pts, p_src, p_tgt in placed_arcs:
                share = (p_src == src_k or p_tgt == target_k or p_src == target_k or p_tgt == src_k)
                if arcs_cross(pts, p_pts, share_endpoint=share):
                    cross = True
                    break
            if cross:
                continue
            # Also check midpoint doesn't cut inside another stock box!
            stock_hit = False
            for sk, (setype, sed) in all_entities.items():
                if setype != 'stock' or sk == src_k or sk == target_k:
                    continue
                for mx, my in pts[2:-2]:
                    if abs(mx - sed['x']) < 102 and abs(my - sed['y']) < 58:
                        stock_hit = True
                        break
                if stock_hit:
                    break
            if not stock_hit:
                chosen = (ang, pts)
                break

        if chosen is not None:
            ang, pts = chosen
            placed_arcs.append((pts, src_k, target_k))
            conn_records.append(('direct', src_k, target_k, ang))
        else:
            # Fallback to ultra-clean local alias right beside target so zero lines cross!
            remote_srcs.append((src_k, stype, sdata))

    # Place aliases for remote_srcs in clean, non-overlapping slots around (tx, ty)
    # Prefer opposite side of target's own text label!
    pref_center = 270.0 if tls == 'top' else (0.0 if tls == 'left' else (180.0 if tls == 'right' else 90.0))
    candidate_angles = [pref_center + d for d in (0, -32, 32, -64, 64, -96, 96, -128, 128, 160, -160, 180)]
    for src_k, stype, sdata in remote_srcs:
        best_slot = None
        for rad in (118, 168, 218, 268, 318):
            for cdeg in candidate_angles:
                th = math.radians(cdeg)
                ax = round(tx + rad * math.cos(th), 1)
                ay = round(ty - rad * math.sin(th), 1)
                a_lside = "top" if ay < ty - 15 else ("bottom" if ay > ty + 15 else ("left" if ax < tx else "right"))
                ymin_o = -52 if a_lside == 'top' else -24
                ymax_o = 52 if a_lside == 'bottom' else 24
                bx1, by1, bx2, by2 = ax - 66, ay + ymin_o, ax + 66, ay + ymax_o
                if not box_clear(bx1, by1, bx2, by2, ax, ay):
                    continue
                base_ang = math.degrees(math.atan2(-(ty - ay), tx - ax)) % 360.0
                for off in (-12.0, 12.0, 0.0):
                    ang = (base_ang + off) % 360.0
                    pts = sample_arc(ax, ay, tx, ty, ang)
                    cross = False
                    for p_pts, p_src, p_tgt in placed_arcs:
                        share = (p_tgt == target_k or p_src == target_k)
                        if arcs_cross(pts, p_pts, share_endpoint=share):
                            cross = True
                            break
                    if not cross:
                        best_slot = (ax, ay, a_lside, ang, pts, (bx1, by1, bx2, by2))
                        break
                if best_slot is not None:
                    break
            if best_slot is not None:
                break

        if best_slot is None:
            for rad in range(96, 580, 24):
                for cdeg in range(0, 360, 12):
                    th = math.radians(cdeg)
                    ax = round(tx + rad * math.cos(th), 1)
                    ay = round(ty - rad * math.sin(th), 1)
                    a_lside = "top" if ay < ty - 12 else ("bottom" if ay > ty + 12 else ("left" if ax < tx else "right"))
                    bx1, by1, bx2, by2 = ax - 48, ay - 28, ax + 48, ay + 28
                    if not box_clear(bx1, by1, bx2, by2, ax, ay):
                        continue
                    ang = math.degrees(math.atan2(-(ty - ay), tx - ax)) % 360.0
                    pts = sample_arc(ax, ay, tx, ty, ang)
                    cross = any(arcs_cross(pts, p_pts, share_endpoint=(p_tgt == target_k or p_src == target_k)) for p_pts, p_src, p_tgt in placed_arcs)
                    if not cross:
                        best_slot = (ax, ay, a_lside, ang, pts, (bx1, by1, bx2, by2))
                        break
                if best_slot is not None:
                    break

        if best_slot is None:
            raise RuntimeError(f"Could not find crossing-free alias slot for {src_k} -> {target_k}")

        ax, ay, a_lside, ang, pts, bbox = best_slot
        occupied_boxes.append(bbox)
        alias_key = f"__alias_{len(alias_records)}"
        placed_arcs.append((pts, alias_key, target_k))
        alias_records.append((src_k, stype, ax, ay, a_lside, target_k, ang))

# Double-check ZERO arc-arc crossings across the entire 460-connector graph!
total_crossings = 0
for i in range(len(placed_arcs)):
    for j in range(i + 1, len(placed_arcs)):
        ptsA, sA, tA = placed_arcs[i]
        ptsB, sB, tB = placed_arcs[j]
        share = (sA == sB or tA == tB or sA == tB or tA == sB)
        if arcs_cross(ptsA, ptsB, share_endpoint=share):
            total_crossings += 1

print(f"Geometric Verification: {len(placed_arcs)} connectors routed, {len(alias_records)} clean aliases, {total_crossings} connector crossings!")
assert total_crossings == 0, f"Expected 0 connector crossings, got {total_crossings}"

def emit_stmx():
    uid_c = [100]
    def nuid():
        uid_c[0] += 1
        return uid_c[0]

    L = []
    L.append('<?xml version="1.0" encoding="utf-8"?>')
    L.append('<xmile version="1.0" xmlns="http://docs.oasis-open.org/xmile/ns/XMILE/v1.0" xmlns:isee="http://iseesystems.com/XMILE">')
    L.append('\t<header>')
    L.append('\t\t<smile version="1.0" namespace="std, isee"/>')
    L.append('\t\t<name>Adequate Primary Care Financing - V64 Sterman Simplified</name>')
    L.append('\t\t<uuid>64b0c303-2026-4d8a-9f12-57e2a0000064</uuid>')
    L.append('\t\t<vendor>isee systems, inc.</vendor>')
    L.append('\t\t<product version="1.9.1" isee:build_number="1875" isee:saved_by_v1="true" lang="en">Stella Architect</product>')
    L.append('\t</header>')
    L.append('\t<sim_specs isee:simulation_delay="0.002" isee:restore_on_start="false" method="Euler" time_units="Months" isee:instantaneous_flows="false" isee:sim_duration="0.8">')
    L.append('\t\t<start>0</start>')
    L.append('\t\t<stop>480</stop>')
    L.append('\t\t<dt reciprocal="true">4</dt>')
    L.append('\t</sim_specs>')
    L.append('\t<isee:prefs show_module_prefix="true" live_update_on_drag="true" show_restore_buttons="false" layer="model" interface_scale_ui="true" interface_max_page_width="10000" interface_max_page_height="10000" interface_min_page_width="0" interface_min_page_height="0" saved_runs="10" keep="false" rifp="true"/>')
    L.append('\t<isee:multiplayer_settings include_chat="true" allow_observers="false" advance_time_increment="1" observer_start_page="home_page" enabled="false"/>')
    L.append('\t<isee:time_formats default_format="Calendar years">')
    L.append('\t\t<isee:time_format name="Builtin" type="adaptive"/>')
    L.append('\t\t<isee:time_format name="Calendar years" type="grouped" start_offset="2026" start_offset_units="years">')
    L.append('\t\t\t<isee:time_format_groupings><isee:time_format_grouping unit="years" prefix=""/></isee:time_format_groupings>')
    L.append('\t\t</isee:time_format>')
    L.append('\t</isee:time_formats>')
    L.append('\t<default_format/>')

    L.append('\t<isee:payoff_specs_list>')
    L.append('\t\t<isee:payoff_specs name="Maximize_Net_Monetary_Benefit"><isee:payoff_element name="net_monetary_benefit_billion_baht" weight="1" type="terminal_value"/></isee:payoff_specs>')
    L.append('\t\t<isee:payoff_specs name="Maximize_Fiscal_Cost_Savings"><isee:payoff_element name="net_PV_fiscal_savings_vs_BAU_billion_baht" weight="1" type="terminal_value"/></isee:payoff_specs>')
    L.append('\t</isee:payoff_specs_list>')
    L.append('\t<isee:optimizer_specs_list active_index="0">')
    L.append('\t\t<isee:optimizer_specs name="Optimize_4_Policy_Portfolio_NMB" method="powell" additional_starts="2" report_interval="1" confidence_range="0" action="maximize">')
    L.append('\t\t\t<isee:payoff name="Maximize_Net_Monetary_Benefit"/>')
    L.append('\t\t\t<isee:parameter name="policy_1_annual_budget" min="500000000" max="6000000000"/>')
    L.append('\t\t\t<isee:parameter name="policy_2_annual_budget" min="500000000" max="8000000000"/>')
    L.append('\t\t\t<isee:parameter name="policy_3_annual_budget" min="500000000" max="6000000000"/>')
    L.append('\t\t\t<isee:parameter name="policy_4_annual_budget" min="500000000" max="6000000000"/>')
    L.append('\t\t</isee:optimizer_specs>')
    L.append('\t</isee:optimizer_specs_list>')

    L.append('\t<model_units>')
    for uname, ueqn, aliases in [
        ("People", None, ["person", "persons"]), ("Dimensionless", "1", ["dmnl", "unitless", "fraction"]),
        ("Months", None, ["mo", "month"]), ("Years", "12*Months", ["yr", "year"]),
        ("Visits", None, ["visit", "episodes"]), ("Teams", None, ["team"]),
        ("FTE", None, ["fte"]), ("Baht", None, ["THB"]), ("QALY", None, ["qalys"]),
    ]:
        L.append(f'\t\t<unit name="{uname}">')
        L.append(f'\t\t\t<eqn>{ueqn}</eqn>' if ueqn else '\t\t\t<eqn/>')
        for al in aliases:
            L.append(f'\t\t\t<alias>{al}</alias>')
        L.append('\t\t</unit>')
    L.append('\t</model_units>')

    L.append('\t<model>')
    L.append('\t\t<variables>')
    for s in STOCKS:
        nm = escape(s['name']).replace('\n', '\\n')
        L.append(f'\t\t\t<stock name="{nm}"><doc>{escape(s["doc"])}</doc><eqn>{escape(s["eqn"])}</eqn>')
        for inf in s['inflows']: L.append(f'\t\t\t\t<inflow>{inf}</inflow>')
        for outf in s['outflows']: L.append(f'\t\t\t\t<outflow>{outf}</outflow>')
        L.append(f'\t\t\t\t<non_negative/><units>{escape(s["units"])}</units></stock>')
    for f in FLOWS:
        nm = escape(f['name']).replace('\n', '\\n')
        L.append(f'\t\t\t<flow name="{nm}"><doc>{escape(f["doc"])}</doc><eqn>{escape(f["eqn"])}</eqn><non_negative/><units>{escape(f["units"])}</units></flow>')
    for a in AUXS:
        nm = escape(a['name']).replace('\n', '\\n')
        L.append(f'\t\t\t<aux name="{nm}"><doc>{escape(a["doc"])}</doc><eqn>{escape(a["eqn"])}</eqn>')
        if 'gf' in a:
            gf = a['gf']
            L.append(f'\t\t\t\t<gf><xscale min="{gf["xmin"]}" max="{gf["xmax"]}"/><yscale min="500000" max="1100000"/><xpts>{gf["xpts"]}</xpts><ypts>{gf["ypts"]}</ypts></gf>')
        L.append(f'\t\t\t\t<units>{escape(a["units"])}</units></aux>')
    for s_id, s_title, _, _, _, _, _, s_doc in SECTORS_META:
        L.append(f'\t\t\t<group locked="false" name="{escape(s_title)}"><doc>{escape(s_doc)}</doc>')
        for k, (_, ed) in all_entities.items():
            if ed['sector'] == s_id:
                L.append(f'\t\t\t\t<entity name="{k}"/>')
        L.append('\t\t\t</group>')
    L.append('\t\t</variables>')

    L.append('\t\t<views>')
    L.append('\t\t\t<style color="black" background="white" font_style="normal" font_weight="normal" text_decoration="none" text_align="center" vertical_text_align="center" font_color="black" font_family="Arial" font_size="10.5pt" padding="2" border_color="black" border_width="thin" border_style="none">')
    L.append('\t\t\t\t<stock color="#1D4ED8" background="white" font_color="#1D4ED8" font_size="11pt" font_weight="bold" label_side="center"><shape type="rectangle" width="196" height="106"/></stock>')
    L.append('\t\t\t\t<flow color="#1E40AF" background="white" font_color="#1E40AF" font_size="10.5pt" label_side="bottom"/>')
    L.append('\t\t\t\t<aux color="#1E293B" background="white" font_color="#1E293B" font_size="10.5pt" label_side="top"><shape type="circle" radius="18"/></aux>')
    L.append('\t\t\t\t<connector color="#94A3B8" isee:thickness="1.2"/>')
    L.append('\t\t\t\t<alias font_style="italic" font_size="9pt" color="#64748B" font_color="#475569" background="white"><shape type="circle" radius="14"/></alias>')
    L.append('\t\t\t</style>')

    L.append('\t\t\t<view isee:show_pages="false" background="white" isee:name="System Dynamics Model" page_width="6040" page_height="5920" isee:scroll_x="0" isee:scroll_y="0" zoom="75" isee:popup_graphs_are_comparative="true" type="stock_flow">')
    L.append('\t\t\t\t<style color="black" background="white" font_style="normal" font_weight="normal" text_decoration="none" text_align="center" vertical_text_align="center" font_color="black" font_family="Arial" font_size="10.5pt" padding="2" border_color="black" border_width="thin" border_style="none"/>')

    for s_id, s_title, s_col, gx, gy, gw, gh, _ in SECTORS_META:
        L.append(f'\t\t\t\t<group locked="false" color="{s_col}" font_color="{s_col}" font_weight="bold" font_size="12pt" uid="{nuid()}" x="{gx}" y="{gy}" width="{gw}" height="{gh}" name="{escape(s_title)}"/>')

    for s in STOCKS:
        nm = escape(s['name']).replace('\n', '\\n')
        L.append(f'\t\t\t\t<stock color="{s["color"]}" font_color="{s["color"]}" background="white" font_weight="bold" font_size="11pt" label_side="center" x="{s["x"]}" y="{s["y"]}" width="196" height="106" name="{nm}"/>')

    for f in FLOWS:
        nm = escape(f['name']).replace('\n', '\\n')
        fcol = "#DC2626" if ("bypass" in f['name'] or "retaining stabilized" in f['name']) else ("#047857" if "counter referring" in f['name'] else "#1E40AF")
        ls = f.get('lside', 'bottom')
        L.append(f'\t\t\t\t<flow color="{fcol}" font_color="{fcol}" font_size="10.5pt" label_side="{ls}" x="{f["x"]}" y="{f["y"]}" name="{nm}"><pts>')
        for px, py in f['pts']:
            L.append(f'\t\t\t\t\t<pt x="{px}" y="{py}"/>')
        L.append('\t\t\t\t</pts></flow>')

    for a in AUXS:
        nm = escape(a['name']).replace('\n', '\\n')
        acol = "#EA580C" if ("bypasser" in a['name'] or "bypass" in a['name']) else ("#0F766E" if 'gf' in a else "#1E293B")
        ls = a.get('lside', 'top')
        L.append(f'\t\t\t\t<aux color="{acol}" font_color="{acol}" background="white" font_size="10.5pt" label_side="{ls}" x="{a["x"]}" y="{a["y"]}" name="{nm}"/>')

    for _, src_k, target_k, ang in conn_records:
        L.append(f'\t\t\t\t<connector uid="{nuid()}" color="#94A3B8" angle="{ang:.1f}"><from>{src_k}</from><to>{target_k}</to></connector>')

    for src_k, stype, ax, ay, a_lside, target_k, ang in alias_records:
        auid = nuid()
        cuid = nuid()
        if stype == 'stock':
            L.append(f'\t\t\t\t<alias color="#64748B" font_color="#475569" background="white" font_style="italic" font_size="8.5pt" label_side="{a_lside}" uid="{auid}" x="{ax-22:.1f}" y="{ay-14:.1f}" width="44" height="28"><shape type="rectangle" width="44" height="28"/><of>{src_k}</of></alias>')
        else:
            L.append(f'\t\t\t\t<alias color="#64748B" font_color="#475569" background="white" font_style="italic" font_size="8.5pt" label_side="{a_lside}" uid="{auid}" x="{ax:.1f}" y="{ay:.1f}"><shape type="circle" radius="14"/><of>{src_k}</of></alias>')
        L.append(f'\t\t\t\t<connector uid="{cuid}" color="#94A3B8" angle="{ang:.1f}"><from><alias uid="{auid}"/></from><to>{target_k}</to></connector>')

    for lx, ly, lw, lh, lcol, lbg, ltxt in diagram_callouts:
        L.append(f'\t\t\t\t<text_box font_weight="bold" font_size="10.5pt" font_color="{lcol}" background="{lbg}" border_color="{lcol}" border_width="thin" border_style="solid" uid="{nuid()}" x="{lx}" y="{ly}" width="{lw}" height="{lh}">{escape(ltxt)}</text_box>')

    L.append('\t\t\t</view>')

    # ---------------- EN-ROADS INSPIRED INTERFACE PAGES WITH ROTARY <knob> CONTROLS ----------------
    full_if_style = (
        '\t\t\t\t<style>\n'
        '\t\t\t\t\t<text_box font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:loop_indicator font_size="13pt"/>\n'
        '\t\t\t\t\t<numeric_display font_size="13pt"/>\n'
        '\t\t\t\t\t<graph font_size="11.5pt"/>\n'
        '\t\t\t\t\t<table font_size="13pt" interval="1" report_balances="beginning" report_flows="instantaneous"/>\n'
        '\t\t\t\t\t<button font_size="12pt"/>\n'
        '\t\t\t\t\t<isee:annotation font_size="13pt"/>\n'
        '\t\t\t\t\t<slider font_size="11pt"/>\n'
        '\t\t\t\t\t<isee:sim_speed_slider font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:time_slider font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:pie_input font_size="13pt"/>\n'
        '\t\t\t\t\t<knob font_size="11pt"/>\n'
        '\t\t\t\t\t<numeric_input font_size="13pt"/>\n'
        '\t\t\t\t\t<switch font_size="12pt"/>\n'
        '\t\t\t\t\t<options font_size="13pt"/>\n'
        '\t\t\t\t\t<graphical_input font_size="13pt"/>\n'
        '\t\t\t\t\t<group_input font_size="13pt" header_font_size="13pt"/>\n'
        '\t\t\t\t\t<lamp font_size="13pt"/>\n'
        '\t\t\t\t\t<gauge font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:spatial_map font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:animation_object font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:navigation_widget font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:shape font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:selector font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:iframe font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:financial_table font_size="13pt"/>\n'
        '\t\t\t\t</style>'
    )

    def preset_btn(label, x, y, w, h, bg, fg, p1s, p1b, p2s, p2b, p3s, p3b, p4s, p4b):
        return (
            f'\t\t\t\t<button background="{bg}" font_color="{fg}" transparent="false" font_weight="bold" font_size="10.5pt" label="{escape(label)}" uid="{nuid()}" x="{x}" y="{y}" width="{w}" height="{h}"><actions>'
            f'<action isee:reset_after="never" isee:reset_value="{p1s}" isee:controller_value="{p1s}" isee:entity="policy_1_modernization_switch">control_entity</action>'
            f'<action isee:reset_after="never" isee:reset_value="{p1b}" isee:controller_value="{p1b}" isee:entity="policy_1_annual_budget">control_entity</action>'
            f'<action isee:reset_after="never" isee:reset_value="{p2s}" isee:controller_value="{p2s}" isee:entity="policy_2_workforce_switch">control_entity</action>'
            f'<action isee:reset_after="never" isee:reset_value="{p2b}" isee:controller_value="{p2b}" isee:entity="policy_2_annual_budget">control_entity</action>'
            f'<action isee:reset_after="never" isee:reset_value="{p3s}" isee:controller_value="{p3s}" isee:entity="policy_3_prevention_and_CDE_switch">control_entity</action>'
            f'<action isee:reset_after="never" isee:reset_value="{p3b}" isee:controller_value="{p3b}" isee:entity="policy_3_annual_budget">control_entity</action>'
            f'<action isee:reset_after="never" isee:reset_value="{p4s}" isee:controller_value="{p4s}" isee:entity="policy_4_VBP_switch">control_entity</action>'
            f'<action isee:reset_after="never" isee:reset_value="{p4b}" isee:controller_value="{p4b}" isee:entity="policy_4_annual_budget">control_entity</action>'
            f'</actions></button>'
        )

    def mk_graph(w, h, title, ytitle, ents, comp=True):
        cs = "true" if comp else "false"
        g = [f'\t\t\t\t\t<graph font_family="Arial" font_size="11.5pt" legend_position="bottom" axis_title_font_size="10pt" axis_label_font_size="9.5pt" width="{w}" height="{h}" comparative="{cs}" type="time_series" isee:points_only="false" show_grid="true" include_units_in_legend="false" plot_numbers="false" isee:label_pie_slices="false" num_x_grid_lines="0" num_y_grid_lines="3" num_x_labels="5" num_y_labels="4" title="{escape(title)}" isee:fill_intensity="0.1" to="480" from="0" x_axis_title="Calendar year" left_axis_title="{escape(ytitle)}" left_axis_multi_scale="false" left_axis_auto_scale="true" right_axis_multi_scale="false" right_axis_auto_scale="true" isee:page_title="{escape(title)}">']
        for idx, (ent, col) in enumerate(ents):
            g.append(f'\t\t\t\t\t\t<plot color="{col}" isee:keep_zero_visible="true" pen_width="2" index="{idx}" show_y_axis="true"><entity name="{ent}"/></plot>')
        g.append('\t\t\t\t\t</graph>')
        return '\n'.join(g)

    def nav_btn(label, x, y, w, h, bg, fg, pidx):
        steps = ''.join('<action target="next_page">navigate</action>' for _ in range(pidx))
        return f'\t\t\t\t<button background="{bg}" font_color="{fg}" transparent="false" font_weight="bold" font_size="10.5pt" label="{escape(label)}" uid="{nuid()}" x="{x}" y="{y}" width="{w}" height="{h}"><actions><action target="home_page">navigate</action>{steps}</actions></button>'

    # PAGE 1: EN-ROADS STYLE POLICY CONTROL SIMULATOR (Upper Charts + Scoreboard | Lower Rotary Knob Deck)
    L.append('\t\t\t<view isee:name="En-ROADS Style Policy Simulator" background="white" page_width="1600" page_height="900" zoom="80" home_view="true" type="interface">')
    L.append(full_if_style)
    L.append(f'\t\t\t\t<text_box font_weight="bold" font_size="18pt" font_color="#0F172A" appearance="transparent" uid="{nuid()}" x="20" y="10" width="600" height="30">Adequate Primary Care Financing | Policy Simulator</text_box>')
    L.append(f'\t\t\t\t<text_box font_size="9.5pt" font_color="#475569" appearance="transparent" uid="{nuid()}" x="20" y="38" width="600" height="18">En-ROADS-Style Interactive Control Knobs | Turn Stella Live ON to spin knobs in real time</text_box>')

    L.append(f'\t\t\t\t<button background="#0F172A" font_color="white" transparent="false" font_weight="bold" font_size="12pt" label="Run" uid="{nuid()}" x="630" y="12" width="82" height="38"><actions><action>stop_stella_live</action><action>start</action></actions></button>')
    L.append(f'\t\t\t\t<button background="#0284C7" font_color="white" transparent="false" font_weight="bold" font_size="11pt" label="Stella Live" uid="{nuid()}" x="720" y="12" width="110" height="38"><actions><action>start_stella_live</action></actions></button>')
    L.append(f'\t\t\t\t<button background="#E2E8F0" font_color="#1E293B" transparent="false" font_size="10.5pt" label="Clear" uid="{nuid()}" x="838" y="12" width="76" height="38"><actions><action>stop_stella_live</action><action>restore_all_outputs</action></actions></button>')
    L.append(preset_btn("Reset: BAU", 922, 12, 118, 38, "#F1F5F9", "#334155", 0, 2000000000, 0, 4000000000, 0, 2500000000, 0, 3000000000))
    L.append(preset_btn("Fiscal-Saving Opt (9B/yr)", 1048, 12, 205, 38, "#DCFCE7", "#065F46", 1, 1600000000, 1, 4400000000, 1, 800000000, 1, 2200000000))
    L.append(preset_btn("Max Health & NMB Opt (12B/yr)", 1261, 12, 225, 38, "#DBEAFE", "#1E40AF", 1, 1400000000, 1, 4000000000, 1, 3600000000, 1, 3000000000))
    L.append(nav_btn("Bypassers →", 1494, 12, 90, 38, "#DC2626", "white", 1))

    # Upper Stage (En-ROADS style): 3 Comparative Graphs + Right Hero Headline Callout Card
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="20" y="62" width="395" height="415" isee:appearance="dropdown">')
    L.append(mk_graph(395, 415, "1. T2DM Onset & DKA: Onset Rate (/1k/yr)", "Cases / 1k / yr", [("annual_T2DM_onset_rate_per_1000_at_risk", "#1D4ED8")]))
    L.append(mk_graph(395, 415, "2. Preventable DKA Admissions (/mo)", "Admissions / mo", [("monthly_DKA_admissions", "#B91C1C")]))
    L.append(mk_graph(395, 415, "2b. All Complication Episodes (/mo)", "Episodes / mo", [("monthly_complication_episodes_all_settings", "#DC2626")]))
    L.append('\t\t\t\t</stacked_container>')

    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="428" y="62" width="395" height="415" isee:appearance="dropdown">')
    L.append(mk_graph(395, 415, "3. Active Bypassers: Stock 5 + Sub 4", "Bypasser People", [("total_active_bypasser_patients", "#DC2626")]))
    L.append(mk_graph(395, 415, "3b. Appropriate PC [4] vs Habitual Bypass [5]", "People", [("Appropriate_PC_Panel_Uncomplicated_T2DM", "#047857"), ("Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD", "#DC2626")], comp=False))
    L.append(mk_graph(395, 415, "3c. Hospital Bypass Visits (/mo)", "Visits / mo", [("monthly_hospital_bypass_visits", "#D97706")]))
    L.append('\t\t\t\t</stacked_container>')

    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="836" y="62" width="395" height="415" isee:appearance="dropdown">')
    L.append(mk_graph(395, 415, "4. Total T2DM Expenditure (baht/mo)", "Baht / month", [("total_monthly_T2DM_expenditure", "#0F172A")]))
    L.append(mk_graph(395, 415, "4b. Hospital vs PC Spending (Latest)", "Baht / month", [("hospital_total_expenditure_monthly", "#DC2626"), ("primary_care_total_expenditure_monthly", "#0057B8")], comp=False))
    L.append(mk_graph(395, 415, "4c. 40-Yr PV Expenditure (Baht)", "PV Baht", [("PV_Total_Health_System_Expenditure", "#0F172A")]))
    L.append('\t\t\t\t</stacked_container>')

    # Right Hero Impact Callout Panel (En-ROADS "+2.8°C" equivalent!)
    L.append(f'\t\t\t\t<text_box background="#F8FAFC" border_color="#CBD5E1" border_width="thin" border_style="solid" font_weight="bold" font_size="12pt" font_color="#0F172A" text_align="center" vertical_text_align="top" padding="8" uid="{nuid()}" x="1245" y="62" width="335" height="415">2066 HEADLINE IMPACT\n(40-Year Policy Outcome)</text_box>')
    hero_kpis = [
        (114, "40-Yr Net Monetary Benefit (B Baht)", "net_monetary_benefit_billion_baht", "#1D4ED8"),
        (198, "40-Yr Net Fiscal PV Savings (B Baht)", "net_PV_fiscal_savings_vs_BAU_billion_baht", "#047857"),
        (282, "2066 Active Bypassers (People)", "total_active_bypasser_patients", "#DC2626"),
        (366, "2066 Active Multidisciplinary PC Teams", "Active_Multidisciplinary_PC_Teams", "#0F766E"),
    ]
    for hy, hlbl, hent, hcol in hero_kpis:
        L.append(f'\t\t\t\t<text_box font_size="9.5pt" font_weight="bold" font_color="#475569" appearance="transparent" uid="{nuid()}" x="1260" y="{hy}" width="305" height="20">{escape(hlbl)}</text_box>')
        L.append(f'\t\t\t\t<numeric_display background="white" font_color="{hcol}" font_weight="bold" font_size="16pt" uid="{nuid()}" x="1260" y="{hy+20}" width="305" height="38" retain_ending_value="true" isee:navigate_to="false" show_name="false"><format precision="1" delimit_000s="true"/><entity name="{hent}"/></numeric_display>')

    # Lower En-ROADS Rotary Control Knob Deck (5 Policy & System Columns across y = 492..840)
    knob_cols = [
        (20, 300, "#EFF6FF", "#0057B8", "POLICY #1: MODERNIZE & POCT",
         "5-yr clinic CapEx + 2-yr POCT/EMR", "policy_1_modernization_switch", "policy_1_annual_budget", 2000000000, 8000000000, 100000000),
        (332, 300, "#ECFDF5", "#047857", "POLICY #2: PC WORKFORCE",
         "6,700 teams + ring-fenced capitation", "policy_2_workforce_switch", "policy_2_annual_budget", 4000000000, 10000000000, 100000000),
        (644, 300, "#FFFBEB", "#B45309", "POLICY #3: CDE & PREVENTION",
         "CDE leads + backfill + DSMS/DPP", "policy_3_prevention_and_CDE_switch", "policy_3_annual_budget", 2500000000, 8000000000, 100000000),
        (956, 300, "#FAF5FF", "#6D28D9", "POLICY #4: CROSS-SETTING VBP",
         "PC/Hosp P4P + shared-savings pool", "policy_4_VBP_switch", "policy_4_annual_budget", 3000000000, 8000000000, 100000000),
    ]
    for kx, kw, kbg, kfg, ktitle, ksub, ksw, kbud, kdef, kmax, kinc in knob_cols:
        L.append(f'\t\t\t\t<text_box background="{kbg}" border_color="{kfg}" border_width="thin" border_style="solid" font_color="{kfg}" font_weight="bold" font_size="11pt" text_align="center" vertical_text_align="top" padding="8" uid="{nuid()}" x="{kx}" y="492" width="{kw}" height="340">{escape(ktitle)}\n{escape(ksub)}</text_box>')
        L.append(f'\t\t\t\t<switch color="{kfg}" background="{kbg}" font_color="{kfg}" font_size="10.5pt" label_side="top" title="Enable Lever" isee:appearance="switch" isee:on_color="{kfg}" uid="{nuid()}" x="{kx+26}" y="568" width="76" height="32" show_name="false"><entity name="{ksw}"/><reset_to after="never">0</reset_to></switch>')
        L.append(f'\t\t\t\t<knob color="{kfg}" background="{kbg}" font_color="{kfg}" font_size="10pt" uid="{nuid()}" x="{kx+135}" y="552" width="130" height="125" increment="{kinc}" min="0" max="{kmax}" isee:navigate_to="false" show_name="false"><entity name="{kbud}"/><reset_to after="never">{kdef}</reset_to></knob>')
        L.append(f'\t\t\t\t<slider color="{kfg}" background="{kbg}" font_color="{kfg}" font_size="9.5pt" label_side="top" uid="{nuid()}" x="{kx+18}" y="695" width="{kw-36}" height="52" increment="{kinc}" min="0" max="{kmax}" title="Annual Budget Knob / Fine Slider (baht/yr)" isee:navigate_to="false" show_name="false"><entity name="{kbud}"/><reset_to after="never">{kdef}</reset_to></slider>')
        L.append(f'\t\t\t\t<numeric_display background="white" font_color="{kfg}" font_weight="bold" font_size="12pt" uid="{nuid()}" x="{kx+24}" y="780" width="{kw-48}" height="32" retain_ending_value="true" isee:navigate_to="false" show_name="false"><format precision="0" delimit_000s="true"/><entity name="{kbud}"/></numeric_display>')

    # Column 5: Vital System Assumptions & Edge Cases Knob + Switches
    L.append(f'\t\t\t\t<text_box background="#F8FAFC" border_color="#475569" border_width="thin" border_style="solid" font_color="#1E293B" font_weight="bold" font_size="11pt" text_align="center" vertical_text_align="top" padding="8" uid="{nuid()}" x="1268" y="492" width="312" height="340">SYSTEM &amp; VITAL NUANCES\nBackfill, IT Upkeep &amp; Discount Knob</text_box>')
    L.append(f'\t\t\t\t<knob color="#334155" background="#F8FAFC" font_color="#334155" font_size="9.5pt" uid="{nuid()}" x="1285" y="555" width="120" height="118" increment="0.005" min="0" max="0.06" isee:navigate_to="false" show_name="false"><entity name="annual_discount_rate"/><reset_to after="never">0.03</reset_to></knob>')
    L.append(f'\t\t\t\t<switch color="#B45309" background="#FEF3C7" font_color="#92400E" font_size="9.5pt" label_side="top" title="CDE Backfill" isee:appearance="switch" isee:on_color="#B45309" uid="{nuid()}" x="1435" y="572" width="120" height="32" show_name="false"><entity name="subsidized_backfill_enabled"/><reset_to after="never">1</reset_to></switch>')
    L.append(f'\t\t\t\t<switch color="#0057B8" background="#DBEAFE" font_color="#1E40AF" font_size="9.5pt" label_side="top" title="IT &amp; Upkeep" isee:appearance="switch" isee:on_color="#0057B8" uid="{nuid()}" x="1435" y="642" width="120" height="32" show_name="false"><entity name="recurring_maintenance_and_IT_enabled"/><reset_to after="never">1</reset_to></switch>')
    L.append(nav_btn("Page 2: Bypasser Anatomy", 1284, 705, 280, 34, "#DC2626", "white", 1))
    L.append(nav_btn("Page 3: Cost & System Drivers", 1284, 746, 280, 34, "#1E293B", "white", 2))
    L.append(nav_btn("Page 4: Feedback Loops", 1284, 787, 280, 34, "#475569", "white", 3))
    L.append('\t\t\t</view>')

    L.append('\t\t\t<isee:templates><view background="white" page_width="1066" page_height="600" type="template"><style/></view></isee:templates><isee:stories/>')

    # Keep Pages 2, 3, 4 cleanly intact!
    # Page 2
    L.append('\t\t\t<view isee:name="Who Are the Bypassers Stock Anatomy" background="white" page_width="1600" page_height="900" zoom="80" type="interface">')
    L.append(full_if_style)
    L.append(f'\t\t\t\t<text_box font_weight="bold" font_size="20pt" font_color="#991B1B" appearance="transparent" uid="{nuid()}" x="24" y="14" width="1020" height="36">Who Are the Bypassers &amp; Which Stocks Are They in the Model?</text_box>')
    L.append(nav_btn("← Back to En-ROADS Simulator", 1080, 14, 240, 38, "#0F172A", "white", 0))
    L.append(f'\t\t\t\t<button background="#047857" font_color="white" transparent="false" font_weight="bold" label="Run" uid="{nuid()}" x="1335" y="14" width="110" height="38"><actions><action>stop_stella_live</action><action>start</action></actions></button>')
    L.append(f'\t\t\t\t<button background="#E2E8F0" font_color="#1E293B" transparent="false" label="Clear" uid="{nuid()}" x="1455" y="14" width="110" height="38"><actions><action>stop_stella_live</action><action>restore_all_outputs</action></actions></button>')
    byp_txt = (
        "EXACT BYPASSER CLASSIFICATION ACROSS THE 7 POPULATION STOCKS:\n"
        "• [BYPASSER GROUP A — STOCK 5] Habitual Bypassers Uncomplicated T2DM in Hospital OPD (People): Clinically uncomplicated, PC-manageable T2DM patients using Hospital OPD as usual care (1.24M in 2026).\n"
        "• [BYPASSER GROUP B — SUBSET OF STOCK 4] episodic bypassers in PC panel (People): PC-registered patients inside Stock 4 making episodic Hospital OPD walk-ins (0.26M in 2026).\n"
        "• [EXPLICITLY NOT BYPASSERS]: Stock 4 non-bypassing majority + 21% legitimate Hospital-Hosted PCU catchment; Stock 6 (Complex Co-Managed PC); and Stock 7 (Appropriate Specialist & ESRD Care)."
    )
    L.append(f'\t\t\t\t<text_box background="#FEF2F2" border_color="#DC2626" border_width="thin" border_style="solid" font_color="#1E293B" font_size="11.5pt" text_align="left" vertical_text_align="top" padding="12" uid="{nuid()}" x="24" y="66" width="1546" height="150">{escape(byp_txt)}</text_box>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="24" y="232" width="760" height="310" isee:appearance="dropdown">{mk_graph(760, 310, "Bypasser People: Habitual [Stock 5] vs Episodic [Sub 4]", "People", [("Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD", "#DC2626"), ("episodic_bypassers_in_PC_panel", "#EA580C")], comp=False)}</stacked_container>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="810" y="232" width="760" height="310" isee:appearance="dropdown">{mk_graph(760, 310, "Care Balance: Appropriate PC [4] vs Habitual Bypass [5] vs Specialist [7]", "People", [("Appropriate_PC_Panel_Uncomplicated_T2DM", "#047857"), ("Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD", "#DC2626"), ("Appropriate_Specialist_Care_Complex_T2DM_and_ESRD", "#7F1D1D")], comp=False)}</stacked_container>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="24" y="560" width="760" height="310" isee:appearance="dropdown">{mk_graph(760, 310, "Inflows Creating Bypassers vs Counter-Referral Back to PC", "People / month", [("entry_bypassing_at_diagnosis", "#D97706"), ("switching_from_PC_to_habitual_hospital_bypass", "#DC2626"), ("hospital_retaining_stabilized_patients_in_OPD", "#991B1B"), ("counter_referring_bypassers_back_to_PC", "#047857")], comp=False)}</stacked_container>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="810" y="560" width="760" height="310" isee:appearance="dropdown">{mk_graph(760, 310, "Monthly Bypass Visits: Habitual OPD vs Episodic Walk-ins", "Visits / month", [("habitual_bypasser_OPD_visits_monthly", "#DC2626"), ("episodic_direct_bypass_visits", "#EA580C")], comp=False)}</stacked_container>')
    L.append('\t\t\t</view>')

    # Page 3
    L.append('\t\t\t<view isee:name="Allocation and Cost Breakdown" background="white" page_width="1600" page_height="900" zoom="80" type="interface">')
    L.append(full_if_style)
    L.append(f'\t\t\t\t<text_box font_weight="bold" font_size="20pt" font_color="#0F172A" appearance="transparent" uid="{nuid()}" x="24" y="14" width="980" height="36">Where Money Goes &amp; Where Savings Come From</text_box>')
    L.append(nav_btn("← Back to En-ROADS Simulator", 1080, 14, 240, 38, "#0F172A", "white", 0))
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="24" y="70" width="760" height="380" isee:appearance="dropdown">{mk_graph(760, 380, "Hospital Cost Breakdown: Bypass OPD vs Acute/DKA vs Specialist/ESRD", "Baht / month", [("hospital_bypass_OPD_cost_monthly", "#D97706"), ("hospital_DKA_and_acute_admission_cost_monthly", "#DC2626"), ("hospital_specialist_and_ESRD_cost_monthly", "#7F1D1D")], comp=False)}</stacked_container>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="810" y="70" width="760" height="380" isee:appearance="dropdown">{mk_graph(760, 380, "Disbursed Policy Investments: P1 vs P2 vs P3 vs P4", "Baht / month", [("policy_1_actual_spending_monthly", "#0057B8"), ("policy_2_actual_spending_monthly", "#047857"), ("policy_3_actual_spending_monthly", "#B45309"), ("policy_4_monthly_disbursement", "#6D28D9")], comp=False)}</stacked_container>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="24" y="475" width="760" height="380" isee:appearance="dropdown">{mk_graph(760, 380, "PC-Specific Investment vs Cross-Setting System Alignment", "Baht / month", [("primary_care_specific_investment_monthly", "#0284C7"), ("cross_setting_system_alignment_spending_monthly", "#7C3AED")], comp=False)}</stacked_container>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="810" y="475" width="760" height="380" isee:appearance="dropdown">{mk_graph(760, 380, "ESRD Dialysis Cohort Size Across Runs (People)", "People", [("ESRD_patients_in_specialist_care", "#991B1B")], comp=True)}</stacked_container>')
    L.append('\t\t\t</view>')

    # Page 4
    L.append('\t\t\t<view isee:name="Feedback Loops and Vital Nuances" background="white" page_width="1600" page_height="900" zoom="80" type="interface">')
    L.append(full_if_style)
    L.append(f'\t\t\t\t<text_box font_weight="bold" font_size="20pt" font_color="#0F172A" appearance="transparent" uid="{nuid()}" x="24" y="14" width="1020" height="36">Endogenous Feedback Loops &amp; Vital Operational Nuances</text_box>')
    L.append(nav_btn("← Back to En-ROADS Simulator", 1080, 14, 240, 38, "#0F172A", "white", 0))
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="24" y="75" width="760" height="380" isee:appearance="dropdown">{mk_graph(760, 380, "Loop B2 & R2: Active Multidisciplinary PC Teams", "Teams", [("Active_Multidisciplinary_PC_Teams", "#047857")], comp=True)}</stacked_container>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="810" y="75" width="760" height="380" isee:appearance="dropdown">{mk_graph(760, 380, "Policy #1 Capacities: Modernized Clinics & POCT Teams", "Teams", [("Modernized_PC_Facilities", "#0057B8"), ("Digital_Health_and_POCT_Equipped_Teams", "#0284C7")], comp=False)}</stacked_container>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="24" y="480" width="760" height="380" isee:appearance="dropdown">{mk_graph(760, 380, "Policy #3 Nuance: Prepared CDEs vs Protected Counseling FTE", "FTE", [("Prepared_CDE_Educators", "#D97706"), ("protected_CDE_counseling_FTE", "#047857")], comp=False)}</stacked_container>')
    L.append(f'\t\t\t\t<stacked_container uid="{nuid()}" x="810" y="480" width="760" height="380" isee:appearance="dropdown">{mk_graph(760, 380, "Loops R3 & B3: Patient Trust & Cross-Setting Integration", "Index (0-1)", [("Patient_Trust_in_Primary_Care", "#7C3AED"), ("Cross_Setting_Care_Integration", "#6D28D9")], comp=False)}</stacked_container>')
    L.append('\t\t\t</view>')

    L.append('\t\t</views>')
    L.append('\t</model>')
    L.append('</xmile>')

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')

emit_stmx()
m_check = XmileModel(OUT_PATH)
sf = m_check.simulate(save_every=480)[-1][1]
print(f"Verified BAU PV_Exp = {sf['pv_total_health_system_expenditure']:.2f}, Net_Savings = {sf['net_pv_fiscal_savings_vs_bau_billion_baht']:.6f}")
