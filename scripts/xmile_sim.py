import xml.etree.ElementTree as ET
import re
import math
import bisect

def strip_ns(t):
    return t.split('}', 1)[-1] if '}' in t else t

def canon(name):
    s = (name or '').strip().strip('"').replace('\\n', '_').replace('\n', '_')
    s = re.sub(r'[^A-Za-z0-9_]+', '_', s)
    return re.sub(r'_+', '_', s).strip('_').lower()

class GF:
    def __init__(self, xpts, ypts, xmin=None, xmax=None, gf_type='continuous'):
        self.ypts = [float(y) for y in ypts]
        self.type = gf_type
        if xpts is not None:
            self.xpts = [float(x) for x in xpts]
        else:
            n = len(self.ypts)
            if n == 1:
                self.xpts = [float(xmin or 0.0)]
            else:
                lo = float(xmin or 0.0)
                hi = float(xmax if xmax is not None else 1.0)
                self.xpts = [lo + i * (hi - lo) / (n - 1) for i in range(n)]

    def __call__(self, x):
        if x <= self.xpts[0]:
            return self.ypts[0]
        if x >= self.xpts[-1]:
            return self.ypts[-1]
        i = bisect.bisect_right(self.xpts, x) - 1
        if self.type == 'discrete':
            return self.ypts[i]
        x0, x1 = self.xpts[i], self.xpts[i+1]
        y0, y1 = self.ypts[i], self.ypts[i+1]
        if x1 == x0:
            return y0
        return y0 + (x - x0) * (y1 - y0) / (x1 - x0)

def safediv(a, b, c=0.0):
    return c if b == 0.0 else a / b

class XmileModel:
    def __init__(self, path):
        tree = ET.parse(path)
        root = tree.getroot()
        sim_specs = next(c for c in root if strip_ns(c.tag) == 'sim_specs')
        self.start = float(next(c.text for c in sim_specs if strip_ns(c.tag) == 'start'))
        self.stop = float(next(c.text for c in sim_specs if strip_ns(c.tag) == 'stop'))
        dt_el = next(c for c in sim_specs if strip_ns(c.tag) == 'dt')
        dt_val = float(dt_el.text)
        self.dt = 1.0 / dt_val if dt_el.attrib.get('reciprocal') == 'true' else dt_val

        model = next(c for c in root if strip_ns(c.tag) == 'model')
        vars_el = next(c for c in model if strip_ns(c.tag) == 'variables')

        self.vars = {}
        for v in vars_el:
            vt = strip_ns(v.tag)
            if vt == 'group':
                continue
            nm = v.attrib.get('name', '').replace('\\n', ' ').replace('\n', ' ')
            cid = canon(nm)
            eqn_el = next((x for x in v if strip_ns(x.tag) == 'eqn'), None)
            eqn = (eqn_el.text or '0').strip() if eqn_el is not None else '0'
            gf_el = next((x for x in v if strip_ns(x.tag) == 'gf'), None)
            gf_obj = None
            if gf_el is not None:
                gtype = gf_el.attrib.get('type', 'continuous')
                xpts_el = next((x for x in gf_el if strip_ns(x.tag) == 'xpts'), None)
                ypts_el = next((x for x in gf_el if strip_ns(x.tag) == 'ypts'), None)
                xscale_el = next((x for x in gf_el if strip_ns(x.tag) == 'xscale'), None)
                xpts = [s for s in xpts_el.text.split(',') if s.strip()] if (xpts_el is not None and xpts_el.text) else None
                ypts = [s for s in ypts_el.text.split(',') if s.strip()] if (ypts_el is not None and ypts_el.text) else ['0']
                xmin = xscale_el.attrib.get('min') if xscale_el is not None else None
                xmax = xscale_el.attrib.get('max') if xscale_el is not None else None
                gf_obj = GF(xpts, ypts, xmin, xmax, gtype)
            inflows = [canon(x.text) for x in v if strip_ns(x.tag) == 'inflow' and x.text]
            outflows = [canon(x.text) for x in v if strip_ns(x.tag) == 'outflow' and x.text]
            non_neg = any(strip_ns(x.tag) == 'non_negative' for x in v)
            self.vars[cid] = {
                'type': vt, 'name': nm, 'eqn': eqn, 'gf': gf_obj,
                'inflows': inflows, 'outflows': outflows, 'non_neg': non_neg
            }

        self._compile()

    def _compile(self):
        # Expand SMTH1(input, delay [, init]) into internal synthetic stocks!
        # First find SMTH1 calls via balanced-paren parser
        smth_stocks = {}
        smth_counter = [0]

        def replace_smth1(expr):
            while True:
                m = re.search(r'\bSMTH1\s*\(', expr, flags=re.IGNORECASE)
                if not m:
                    break
                start_idx = m.start()
                p_open = m.end() - 1
                depth = 0
                args = []
                cur = []
                i = p_open + 1
                while i < len(expr):
                    ch = expr[i]
                    if ch == '(':
                        depth += 1
                        cur.append(ch)
                    elif ch == ')':
                        if depth == 0:
                            args.append(''.join(cur).strip())
                            break
                        depth -= 1
                        cur.append(ch)
                    elif ch == ',' and depth == 0:
                        args.append(''.join(cur).strip())
                        cur = []
                    else:
                        cur.append(ch)
                    i += 1
                end_idx = i + 1
                smth_counter[0] += 1
                sname = f"__smth1_{smth_counter[0]}"
                inp_e = replace_smth1(args[0])
                del_e = replace_smth1(args[1])
                ini_e = replace_smth1(args[2]) if len(args) >= 3 else inp_e
                fname = f"__smth1_flow_{smth_counter[0]}"
                smth_stocks[sname] = {
                    'type': 'stock', 'name': sname, 'eqn': ini_e, 'gf': None,
                    'inflows': [fname], 'outflows': [], 'non_neg': False
                }
                smth_stocks[fname] = {
                    'type': 'flow', 'name': fname,
                    'eqn': f"SAFEDIV(({inp_e}) - {sname}, {del_e})",
                    'gf': None, 'inflows': [], 'outflows': [], 'non_neg': False
                }
                expr = expr[:start_idx] + sname + expr[end_idx:]
            return expr

        init_expr_vars = {}
        init_counter = [0]

        def expand_init(expr):
            while True:
                mi = re.search(r'\bINIT\s*\(', expr, flags=re.IGNORECASE)
                if not mi:
                    break
                p0 = mi.end() - 1
                dep = 0
                j = p0 + 1
                while j < len(expr):
                    if expr[j] == '(':
                        dep += 1
                    elif expr[j] == ')':
                        if dep == 0:
                            break
                        dep -= 1
                    j += 1
                inner = expand_init(expr[p0+1:j].strip())
                ic = canon(inner)
                if ic in self.vars:
                    rep = f"__INITVAR__{ic}"
                else:
                    init_counter[0] += 1
                    iname = f"__initexpr_{init_counter[0]}"
                    init_expr_vars[iname] = {
                        'type': 'aux', 'name': iname, 'eqn': inner, 'eqn_expanded': inner,
                        'gf': None, 'inflows': [], 'outflows': [], 'non_neg': False
                    }
                    rep = f"__INITVAR__{iname}"
                expr = expr[:mi.start()] + rep + expr[j+1:]
            return expr

        hist_expr_vars = {}
        hist_counter = [0]

        def expand_hist(expr):
            while True:
                mh = re.search(r'\bHISTORY\s*\(', expr, flags=re.IGNORECASE)
                if not mh:
                    break
                p0 = mh.end() - 1
                dep = 0
                args = []
                cur = []
                j = p0 + 1
                while j < len(expr):
                    ch = expr[j]
                    if ch == '(':
                        dep += 1; cur.append(ch)
                    elif ch == ')':
                        if dep == 0:
                            args.append(''.join(cur).strip()); break
                        dep -= 1; cur.append(ch)
                    elif ch == ',' and dep == 0:
                        args.append(''.join(cur).strip()); cur = []
                    else:
                        cur.append(ch)
                    j += 1
                arg0 = expand_hist(args[0])
                arg1 = expand_hist(args[1])
                vc = canon(arg0)
                if vc not in self.vars:
                    hist_counter[0] += 1
                    hname = f"__histexpr_{hist_counter[0]}"
                    hist_expr_vars[hname] = {
                        'type': 'aux', 'name': hname, 'eqn': arg0, 'eqn_expanded': arg0,
                        'gf': None, 'inflows': [], 'outflows': [], 'non_neg': False
                    }
                    vc = hname
                expr = expr[:mh.start()] + f"__HISTCALL__({vc}, {arg1})" + expr[j+1:]
            return expr

        for cid, d in list(self.vars.items()):
            d['eqn_expanded'] = expand_hist(expand_init(replace_smth1(d['eqn'])))
        for scid, sd in smth_stocks.items():
            sd['eqn_expanded'] = expand_hist(expand_init(sd['eqn']))
            self.vars[scid] = sd
        for icid, idata in init_expr_vars.items():
            idata['eqn_expanded'] = expand_hist(idata['eqn_expanded'])
            self.vars[icid] = idata
        for hcid, hdata in hist_expr_vars.items():
            self.vars[hcid] = hdata

        def smile_to_py(expr, wrap_gf_id=None):
            # Strip comments { ... }
            s = re.sub(r'\{[^}]*\}', ' ', expr)
            # Replace quoted names with canonical identifiers
            s = re.sub(r'"([^"]+)"', lambda m: canon(m.group(1)), s)
            # Normalize newlines/whitespace
            s = s.replace('\r', ' ').replace('\n', ' ')
            # Replace __INITVAR__<cid>
            s = re.sub(r'__INITVAR__([a-z0-9_]+)', r"I['\1']", s)
            # Replace __HISTCALL__(vc, texpr)
            while True:
                mh = re.search(r'__HISTCALL__\(([a-z0-9_]+),\s*', s)
                if not mh:
                    break
                vc = mh.group(1)
                dep = 0
                j = mh.end()
                while j < len(s):
                    if s[j] == '(': dep += 1
                    elif s[j] == ')':
                        if dep == 0: break
                        dep -= 1
                    j += 1
                texpr = smile_to_py(s[mh.end():j])
                s = s[:mh.start()] + f"_hist('{vc}', {texpr})" + s[j+1:]

            # Convert IF a THEN b ELSE c (possibly nested! Parse from innermost IF)
            # Tokenize to convert IF/THEN/ELSE, AND/OR/NOT, =, <>, ^, identifiers
            tok_spec = [
                ('STR', r"'[^']*'"),
                ('NUM', r'\d+(?:\.\d+)?(?:[eE][-+]?\d+)?|\.\d+(?:[eE][-+]?\d+)?'),
                ('OP2', r'<=|>=|<>'),
                ('OP1', r'[+\-*/^=<>(),\[\]]'),
                ('ID',  r'[A-Za-z_][A-Za-z0-9_]*'),
                ('WS',  r'\s+'),
            ]
            tok_regex = '|'.join(f'(?P<{n}>{p})' for n, p in tok_spec)
            tokens = [(m.lastgroup, m.group(0)) for m in re.finditer(tok_regex, s) if m.lastgroup != 'WS']

            def parse_if(toks):
                # Find rightmost IF to handle nested IFs cleanly
                for idx in range(len(toks)-1, -1, -1):
                    if toks[idx][0] == 'ID' and toks[idx][1].upper() == 'IF':
                        # Find matching THEN and ELSE at same paren depth
                        dep = 0
                        then_i = None
                        else_i = None
                        end_i = len(toks)
                        for k in range(idx+1, len(toks)):
                            tk, tv = toks[k]
                            if tv == '(': dep += 1
                            elif tv == ')':
                                if dep == 0:
                                    end_i = k
                                    break
                                dep -= 1
                            elif dep == 0 and tk == 'ID':
                                u = tv.upper()
                                if u == 'THEN' and then_i is None:
                                    then_i = k
                                elif u == 'ELSE' and then_i is not None and else_i is None:
                                    else_i = k
                                    # where does ELSE branch end? At end_i (closing paren or another outer THEN/ELSE)
                                    for m2 in range(k+1, len(toks)):
                                        tk2, tv2 = toks[m2]
                                        if tv2 == '(': dep += 1
                                        elif tv2 == ')':
                                            if dep == 0: end_i = m2; break
                                            dep -= 1
                                        elif dep == 0 and tk2 == 'ID' and tv2.upper() in ('THEN', 'ELSE'):
                                            end_i = m2; break
                                    break
                        if then_i is not None and else_i is not None:
                            cond = toks[idx+1:then_i]
                            t_br = toks[then_i+1:else_i]
                            e_br = toks[else_i+1:end_i]
                            new_seg = [('OP1','(')] + t_br + [('ID','__PY_IF__'), ('OP1','(')] + cond + [('OP1',')'), ('ID','__PY_ELSE__'), ('OP1','(')] + e_br + [('OP1',')'), ('OP1',')')]
                            toks = toks[:idx] + new_seg + toks[end_i:]
                            return parse_if(toks)
                return toks

            tokens = parse_if(tokens)
            out = []
            for i, (tk, tv) in enumerate(tokens):
                nxt = tokens[i+1][1] if i+1 < len(tokens) else ''
                prev = tokens[i-1][1] if i > 0 else ''
                if tk == 'OP2':
                    out.append('!=' if tv == '<>' else tv)
                elif tk == 'OP1':
                    if tv == '=': out.append('==')
                    elif tv == '^': out.append('**')
                    else: out.append(tv)
                elif tk == 'ID':
                    u = tv.upper()
                    c = tv.lower()
                    if tv == '__PY_IF__': out.append(' if ')
                    elif tv == '__PY_ELSE__': out.append(' else ')
                    elif tv in ('I', '_hist'): out.append(tv)
                    elif u == 'AND': out.append(' and ')
                    elif u == 'OR': out.append(' or ')
                    elif u == 'NOT': out.append(' not ')
                    elif u == 'TIME': out.append("S['time']")
                    elif u == 'DT': out.append("S['dt']")
                    elif u == 'STARTTIME': out.append(str(self.start))
                    elif u == 'STOPTIME': out.append(str(self.stop))
                    elif nxt == '(' and c in ('min', 'max', 'safediv', 'exp', 'abs', 'int', 'sqrt', 'step', 'pulse', 'ramp'):
                        out.append(f"fn_{c}")
                    elif c in self.vars:
                        out.append(f"S['{c}']")
                    else:
                        out.append(tv)
                else:
                    out.append(tv)
            py = ''.join(out)
            if wrap_gf_id is not None:
                py = f"GFS['{wrap_gf_id}']({py})"
            return py

        self.py_exprs = {}
        self.deps = {}
        self.gfs = {}
        s_ref_re = re.compile(r"S\['([^']+)'\]")
        i_ref_re = re.compile(r"I\['([^']+)'\]")

        for cid, d in self.vars.items():
            if d['gf'] is not None:
                self.gfs[cid] = d['gf']
            py = smile_to_py(d['eqn_expanded'], cid if d['gf'] is not None else None)
            self.py_exprs[cid] = py
            self.deps[cid] = (set(s_ref_re.findall(py)) | set(i_ref_re.findall(py))) - {'time', 'dt', cid}

        # Topological sort for non-stocks (aux + flow), and topological sort for initial values (including stocks!)
        self.stocks = [cid for cid, d in self.vars.items() if d['type'] == 'stock']
        non_stocks = [cid for cid, d in self.vars.items() if d['type'] != 'stock']

        # Sort non_stocks ignoring stock dependencies (since stocks are already known at step t)
        non_stock_set = set(non_stocks)
        visited = set()
        self.eval_order = []
        def visit_ns(u, stack=set()):
            if u in visited: return
            if u in stack: return
            stack.add(u)
            for v in self.deps.get(u, ()):
                if v in non_stock_set:
                    visit_ns(v, stack)
            stack.remove(u)
            visited.add(u)
            self.eval_order.append(u)
        for u in non_stocks:
            visit_ns(u)

        # Sort ALL vars for t=0 initialization (stocks depend on initial auxs, auxs may depend on stocks!)
        visited_init = set()
        self.init_order = []
        def visit_all(u, stack=set()):
            if u in visited_init: return
            if u in stack: return
            stack.add(u)
            for v in self.deps.get(u, ()):
                if v in self.vars:
                    visit_all(v, stack)
            stack.remove(u)
            visited_init.add(u)
            self.init_order.append(u)
        for u in self.vars:
            visit_all(u)

        # Compile step function and init function as fast Python bytecode!
        init_lines = ["def run_init(S, I, GFS, _hist):"]
        for u in self.init_order:
            init_lines.append(f"    val = float({self.py_exprs[u]})")
            init_lines.append(f"    S['{u}'] = val; I['{u}'] = val")
        step_lines = ["def run_eval(S, I, GFS, _hist):"]
        for u in self.eval_order:
            step_lines.append(f"    S['{u}'] = float({self.py_exprs[u]})")

        ns = {
            'fn_min': min, 'fn_max': max, 'fn_safediv': safediv,
            'fn_exp': math.exp, 'fn_abs': abs, 'fn_int': int, 'fn_sqrt': math.sqrt,
            'fn_step': lambda h, st: (h if ns_S['time'] >= st else 0.0),
        }
        exec('\n'.join(init_lines), ns)
        exec('\n'.join(step_lines), ns)
        self._run_init = ns['run_init']
        self._run_eval = ns['run_eval']

    def simulate(self, overrides=None, save_every=12):
        S = {'time': self.start, 'dt': self.dt}
        I = {}
        hist_store = {} # step_idx -> snapshot dict of needed history vars
        # Find which vars are referenced in _hist('var', ...)
        hist_vars = set()
        for py in self.py_exprs.values():
            for m in re.finditer(r"_hist\('([^']+)'", py):
                hist_vars.add(m.group(1))

        # Apply constant overrides temporarily to init/eval? Better: override py_exprs or set after!
        # Wait: if we override an input constant (aux with no deps), we can re-bind or set before init/eval if we skip overwriting overridden keys!
        ovr = {canon(k): float(v) for k, v in (overrides or {}).items()}

        cur_step = [0]
        def _hist(vc, t_req):
            if t_req < self.start or not hist_store:
                return 0.0
            k = int(round((t_req - self.start) / self.dt))
            if k < 0:
                k = 0
            elif k >= cur_step[0]:
                k = max(0, cur_step[0] - 1)
            snap = hist_store.get(k)
            return snap.get(vc, 0.0) if snap is not None else 0.0

        # Initialize all vars in topological order, respecting overrides
        for u in self.init_order:
            if u in ovr:
                val = ovr[u]
            else:
                val = float(eval(self.py_exprs[u], {'fn_min': min, 'fn_max': max, 'fn_safediv': safediv, 'fn_exp': math.exp, 'fn_abs': abs, 'fn_int': int, 'fn_sqrt': math.sqrt}, {'S': S, 'I': I, 'GFS': self.gfs, '_hist': _hist}))
            S[u] = val
            I[u] = val

        # Build fast compiled eval that skips overridden keys
        if ovr:
            step_lines = ["def _ev(S, I, GFS, _hist):"]
            for u in self.eval_order:
                if u not in ovr:
                    step_lines.append(f"    S['{u}'] = float({self.py_exprs[u]})")
            lns = {'fn_min': min, 'fn_max': max, 'fn_safediv': safediv, 'fn_exp': math.exp, 'fn_abs': abs, 'fn_int': int, 'fn_sqrt': math.sqrt}
            exec('\n'.join(step_lines), lns)
            ev_fn = lns['_ev']
        else:
            ev_fn = self._run_eval

        ev_fn(S, I, self.gfs, _hist)
        n_steps = int(round((self.stop - self.start) / self.dt))
        series = []
        stock_info = [(sc, self.vars[sc]['inflows'], self.vars[sc]['outflows'], self.vars[sc]['non_neg']) for sc in self.stocks]

        for step in range(n_steps + 1):
            cur_step[0] = step
            t = self.start + step * self.dt
            S['time'] = t
            ev_fn(S, I, self.gfs, _hist)
            if hist_vars:
                hist_store[step] = {hv: S[hv] for hv in hist_vars}
            # Record every `save_every` months (i.e. when t is an integer multiple of save_every)
            if abs(t - round(t)) < 1e-9 and int(round(t)) % save_every == 0:
                series.append((int(round(t)), dict(S)))
            if step < n_steps:
                dt = self.dt
                deltas = {}
                for sc, infs, outs, nneg in stock_info:
                    net = sum(S[f] for f in infs) - sum(S[f] for f in outs)
                    nv = S[sc] + net * dt
                    if nneg and nv < 0.0:
                        nv = 0.0
                    deltas[sc] = nv
                S.update(deltas)
        return series

if __name__ == '__main__':
    import time
    t0 = time.time()
    m = XmileModel("/home/antigravity/primary_care_financing/Adequate Primary Care Financing - V63 Four Second Run.stmx")
    t1 = time.time()
    print(f"Compiled {len(m.vars)} vars ({len(m.stocks)} stocks) in {t1-t0:.2f}s")
    res = m.simulate(save_every=60)
    t2 = time.time()
    print(f"Simulated 480 months (dt={m.dt}) in {t2-t1:.2f}s")
    for mo, snap in res:
        yr = 2026 + mo // 12
        onset = snap['diabetes_onset_rate_per_1000_adults_without_diabetes_per_year']
        comp = snap['total_new_medical_complication_events']
        dka = snap['developing_diabetic_ketoacidosis_requiring_admission']
        byp_vis = snap['potentially_primary_care_manageable_hospital_visits']
        hosp_m = snap['adults_with_primary_care_manageable_diabetes_receiving_hospital_led_care']
        pc_m = snap['adults_with_primary_care_manageable_diabetes_registered_in_primary_care']
        exp_tot = snap['health_resource_expenditure_including_capital_purchases']
        print(f"Year {yr}: Onset/1k={onset:.3f} | Comp/mo={comp:,.0f} | DKA/mo={dka:,.0f} | HospRoutinePop={hosp_m:,.0f} | PCRoutinePop={pc_m:,.0f} | BypassVis/mo={byp_vis:,.0f} | Exp/mo={exp_tot/1e9:.3f}B")
