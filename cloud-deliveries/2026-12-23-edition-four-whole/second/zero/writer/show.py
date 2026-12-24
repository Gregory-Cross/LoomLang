"""Which keys of list/LIST.md does a start show? show(document, choices) -> set of keys. It reads the writer's records only.
A key with several members in LIST.md is written out here, as in P.mul.w.at. LATER.md names the keys that came later."""
import json, sys

class Shown(dict):
    """key -> the line of the ordinary record at which it was shown first, or None"""
    def add(s, k):
        z = sys._getframe(1).f_locals; f = z.get("f"); s.setdefault(k, f.get("line") if isinstance(f, dict) else None)
    def __ior__(s, ks):
        for k in ks: s.setdefault(k, None)
        return s
from writer import variant, write, Run, TOP, Refused, bits, SEVEN, shift_ends, Silent
FAM = {"mul.natural": "mul", "divmod.zero": "div0", "divmod.short": "short", "divmod.funded": "funded", "shl.zero": "shl0", "shl.natural": "shl",
       "and.natural": "and", "or.natural": "or", "xor.natural": "xor", "add.natural": "add", "sub.natural": "sub"}
def span(e): return 2 ** e["power"] + e["plus"] - e["minus"] if isinstance(e, dict) else e
def power_of_two(n): return n & (n - 1) == 0

def show(text, choices, detail=False):
    K = Shown(); signed, kept = variant(choices); doc = json.loads(text); prof = doc.get("context", {}).get("descriptors", {}).get("profile")
    sites = [x for f in doc["program"]["definitions"].values() for x in f["sites"].values()]
    code, rec, facts = write(text, "ordinary", choices); code2, rec2, _ = write(text, "linked-exact", choices)
    ops = [x[1] for x in sites if x[0] == "prim"]
    if code == 2:
        if prof == "a4-pair" and set(doc) == TOP and all(o in SEVEN + ("add", "sub", "compare") for o in ops):
            r = Run(json.loads(text), "ordinary", choices)
            try: r.pool(); r.document(); n = len(r.written())
            except Refused: n = 0
            if n > 1: K.add("B.two-grounds"); return K
        if prof != "a4-pair": K |= {f"B.old-profile.{prof}.{o}" for o in ops if o in SEVEN}
        elif "divmod" in doc: K.add("B.member")
        elif any(o not in SEVEN + ("add", "sub", "compare") for o in ops): K.add("B.unknown.div" if "div" in ops else "B.unknown")
        elif sum(x[0] == "case_of" for x in sites) == 1:      # the screen: one analysis, one operand
            for f in doc["program"]["definitions"].values():
                S = f["sites"]
                for x in S.values():
                    if x[0] == "prim":
                        for side, q in zip(("left", "right"), x[2]):
                            chain = 0
                            while S[q][0] == "let": q = S[q][2]; chain += 1
                            if S[q][0] == "case_of":
                                if x[1] in SEVEN: K.add(f"B.screen.{x[1]}.{side}")
                                if chain: K.add("B.screen.let")
        return K
    L = [json.loads(l) for l in rec.splitlines()]; L2 = [json.loads(l) for l in rec2.splitlines()]
    if L[0]["kind"] == "pre-entry" or L2[0]["kind"] == "pre-entry":
        K |= {"B.report." + q[0]["report"]["cause"] for q in (L, L2) if q[0]["kind"] == "pre-entry"}
        if L[0]["kind"] == "pre-entry": return K
    zero_in_pool = "canonical_zero" in L[0]["start_context"]
    K.add("B.manifest")
    if any(x[0] == "case_of" for x in sites) and any(o in SEVEN for o in ops): K.add("E.analysis-beside")
    names = 0; seen = {}; stop_at = None
    for i, f in enumerate(facts):
        l = L[f["line"]]; op = f["event"]; row = f["row"]; frs = {q["phase"]: q for q in l["fragments"]}
        phases = ">".join(q["phase"] for q in l["fragments"])
        W, C, w, c = f["W"], f["C"], f["w"], f["c"]
        pend = l.get("pending_primitives", [])
        if len({p["site"] for p in pend}) > 1 and (op in SEVEN or op == "compare"): K.add("E.pending.two." + op)
        for p in pend:
            if p["event"] in SEVEN: K.add(f"E.pending.{p['event']}.{p['position']}")
        if f["hook"] and not f["paid"] and f["phase"] != "HostStop": K.add("I.refused-first")
        if f["hook"] and f["visit"] > 1: K.add("I.second-visit")
        new = op in SEVEN
        if f["hook"] and op in ("add", "sub") and f["hook"] == "hold" and f["phase"] == "HostStop": K.add("I.hold.route." + op)
        if not new and op not in ("add", "sub", "compare"): continue
        X, Y = f["x"]; num = isinstance(X, int) and isinstance(Y, int); ref = f["names"]
        if new:
            if not num: fam = "wrong"
            elif op == "shr": fam = "far" if bits(Y) > bits(bits(X)) else "near"
            else: fam = FAM[row]
        else: fam = op + ("" if num else "-wrong")
        a, b = (bits(X), bits(Y)) if num else (0, 0); m = max(a, b)
        shape = "sized" if num and fam not in ("div0", "short", "shl0", "compare") else "paired" if num else "workonly"
        if f["hook"] in ("before-quote", "hold", "commit") and (f["phase"] == "HostStop" or f["hook"] == "commit" and f["paid"]):
            if new: K.add(f"I.{f['hook'].split('-')[0]}.{fam if fam in ('far','wrong') else shape}"); K.add(f"I.{f['hook'].split('-')[0]}.op.{op}")
            if fam == "shl0": K.add(f"I.{f['hook'].split('-')[0]}.shl0")
            if f["hook"] == "hold" and new: K.add("I.hold.route")
            if f["hook"] == "commit" and fam in ("short", "funded"): K.add("I.commit.names")
            if any(q.get("transition") == "analysis-subject-cut" for q in L[f["line"]:]): K.add(f"I.cuts.{sum(q.get('transition') == 'analysis-subject-cut' for q in L)}")
        if not num and not new: continue
        if f["phase"] == "HostStop" and f["hook"] == "before-quote": continue
        # -- wrong kinds
        if not num:
            k = [not isinstance(v, int) for v in (X, Y)]
            if f["paid"]:
                for s, z in zip(("left", "right"), k):
                    if z and not all(k): K.add(f"K.{op}.{s}")
                if all(k): K.add("K.both")
                H = frs["Quote"]["operand_headers"]
                for v, q in zip((X, Y), H):
                    if q["kind"] == "tuple" and len(v) > 4: K.add("K.h-tuple")
                    if q["kind"] == "case": K.add("K.h-case")
                    if q["kind"] == "natural" and q["contribution"] > 1: K.add("K.h-number")
                none = frs["Stage"]["reference"]; K.add("K.none.installed" if none == ["builtin", "none"] else "K.none.pool")
                if op == "divmod" and k[0] and Y == 0: K.add("K.zero-divisor")
                if W == w: K.add(f"P.wrong.{op}.w.at")
                if any(q["paid"] and q["event"] in SEVEN + ("add", "sub") and isinstance(q["x"][0], int) and isinstance(q["x"][1], int) for q in facts[i + 1:]): K.add("N.wrong")
                K.add(f"H.workonly.commit")
            elif f["phase"] == "WorkCheck":
                K.add(f"H.wrong.{op}.work"); K.add("H.wrong-deficit")
                if W == w - 1: K.add(f"P.wrong.{op}.w.under")
            continue
        paid = f["paid"]; q = frs["Quote"]; price = q.get("e4_price", {})
        # -- values
        if paid and new:
            if op == "mul":
                if X > 1 and Y > 1: K.add("O.mul"); K.add("P.mul.c." + ("high" if c == a + b else "low"))
                if X == 0 and Y > 1: K.add("O.mul0.left")
                if Y == 0 and X > 1: K.add("O.mul0.right")
                if min(X, Y) == 1 and m > 1: K.add("O.mul1")
            if op == "divmod":
                if Y == 0: K.add("O.div00" if X == 0 else "O.div0")
                else:
                    quo, r = divmod(X, Y)
                    if fam == "short": K.add("O.div-short"); K.add("Q.x0-short" if X == 0 else "Q.x-short")
                    else:
                        if quo and r: K.add("O.div")
                        if quo & 1 and bin(quo)[2:] != bin(quo)[:1:-1]: K.add("O.div-odd")
                        if quo > 1 and r == 0 and Y > 1: K.add("O.div-exact")
                        if quo == 0:
                            K.add("O.div-q0")
                            if b > 1: K.add("R.funded.q0.divisor" if signed else "R.funded.q0")
                        else: K.add("R.funded")
                        if kept and frs["Stage"]["digit_ranges"] == []: K.add("R.funded.kept")
                        if signed: K.add("O.div-last-sign." + str(1 - (quo & 1)))      # 1: d is added back in the remainder sweep
                        if Y == 1: K.add("O.div-by1"); K.add("P.funded.b1")
                        if X == 0: K.add("Q.x0-funded")
                        if bits(r) < b: K.add("O.div-short-remainder")
                        if quo and bits(quo) < a - b + 1: K.add("O.div-q-below-K")
                        K.add("P.funded.K1" if a == b else "P.funded.K2")
                if b == 1: K.add(f"Q.zero-mark.{Y}")
                else: K.add("Q.width")
                if a == b: K.add("Q.a-is-b")
                if a == b - 1: K.add("Q.a-below-b")
                if Y == 0 and ref[1][0] == "formed": K.add("Q.computed-zero")
                if Y == 0: K.add("N.div0" if zero_in_pool else "N.div0-nopool")
                if Y and any(z["paid"] and z["row"].endswith(("natural", "form")) for z in facts[i + 1:]): K.add("N.next." + fam)
                if Y: K.add("N.div3." + fam)
                if Y and not zero_in_pool: K.add("B.nopool")
            if op == "shl":
                if X and Y: K.add("O.shl")
                if a == 1: K.add(f"Q.shl.zero-mark.{X}")
                if fam == "shl0":                              # the row shl.zero: nothing is read, whatever the amount and W are
                    K.add("O.shl-x0" if Y else "O.shl-00")
                    if "SizePass" not in frs and frs["Stage"]["digit_ranges"] == []: K.add("R.shl0")
                    if ref[0][0] == "formed": K.add("Q.shl0.computed")
                    if ref[1][0] == "formed": K.add("Q.shl0.computed-amount")
                else:
                    if Y == 0: K.add("O.shl-y0")
                    if Y < shift_ends(b)[1]: K.add("P.shl.U")
                    K.add("R.shl.a1" if a == 1 else "R.shl.a2"); K.add("R.shl.copy")
            if op == "shr":
                if fam == "far": K.add("O.shr-far"); K.add("R.far"); K.add("H.far.commit")
                else:
                    if 0 < Y < a: K.add("O.shr"); K.add("R.near")
                    if Y == 0: K.add("O.shr-y0")
                    if Y >= a: K.add("O.shr-near0"); K.add("R.near.none"); K.add("P.near.c1")
                    if Y == a: K.add("O.shr-y-is-a")
                    if Y == a - 1: K.add("O.shr-last-digit")
                    K.add("P.near.b1" if b == 1 else "P.near.L")
                    if a <= shift_ends(b)[0]: K.add("P.near.R1")
                if b == bits(a): K.add("P.near-far.near")
                if b == bits(a) + 1: K.add("P.near-far.far")
            if op in ("and", "or", "xor"):
                if min(a, b) > 3 and all(any((X >> i & 1, Y >> i & 1) == t for i in range(min(a, b))) for t in ((0, 0), (0, 1), (1, 0), (1, 1))): K.add(f"O.{op}")
                if a > b > 1: K.add(f"O.{op}-uneven.left")
                if b > a > 1: K.add(f"O.{op}-uneven.right")
                R = min(a, b) if op == "and" else m
                if c < R: K.add(f"O.{op}-cut"); K.add(f"R.bits.cut.{op}")
                if op != "and" and a != b and min(a, b) < c: K.add(f"R.bits.none.{op}.{'left' if a < b else 'right'}")
                if op == "and" and a != b: K.add("R.bits.and-t." + ("left" if a > b else "right"))
                if op == "xor" and X == Y and X: K.add("O.xor-same")
                K.add(f"R.bits.size.{op}"); K.add(f"R.bits.emit.{op}")
            if X == Y and a > 1: K.add("O.again"); K.add("R.names") if ref[0] == ref[1] else 0
            if op in ("divmod", "shl", "shr") and X != Y and X > 1 and Y > 1: K.add(f"O.order.{op}")
            for z, s in ((X, "left"), (Y, "right")):
                if z < 2: K.add(f"G.01.{op}.{s}.{z}")
                if z > 3:
                    for d, t in ((0, "0"), (1, "+1"), (-1, "-1")):
                        if power_of_two(z - d): K.add(f"G.power.{s}.{t}")
                if bits(z) in (31, 32, 33, 62, 63, 64, 65) and not (op in ("shl", "shr") and s == "right"): K.add(f"G.word.{op}.{s}.{bits(z)}")
            if min(a, b) > 128: K.add(f"G.wide.{op}")
            if op == "mul" and power_of_two(X + 1) and power_of_two(Y + 1) and min(a, b) > 64: K.add("G.wide.carry")
            if op == "mul" and power_of_two(X + 1) and power_of_two(Y + 1) and min(a, b) > 256: K.add("G.wide.carry.256")
            if op in ("shl", "shr") and a > 64 and Y > 64 and Y % 64 and fam != "far": K.add(f"G.wide.{op}")
            if op in ("shl", "shr") and Y in (31, 32, 33, 63, 64, 65) and fam != "shl0": K.add(f"G.amount.{op}.{Y}")
            if op == "shr" and b > 64: K.add("G.amount.far-64")
            if op == "mul": K.add("R.mul.size"); K.add("R.mul.kept" if kept else "R.mul.emit"); K.add(("R.mul.size.zero." if kept else "R.mul.zero.") + ("left" if X == 0 else "right")) if min(X, Y) == 0 and m > 1 else 0
            if fam in ("short", "div0"): K.add("R." + fam)
            if (X, Y) != tuple(sorted((X, Y))) and X * Y == 0: pass
            stage = frs["Stage"]
            res = stage.get("natural"); K.add(f"N.zero.{op}") if res == 0 and zero_in_pool else 0
            K.add("E.kinds." + l["primitive"]["result_source"]["kind"])
        if paid and not new:
            K.add(f"R.{op}" if op != "compare" else "R.compare." + ("width" if a != b else "equal" if X == Y else "first"))
            if op == "compare" and a == b > 1 and X != Y and (X ^ Y).bit_length() < a: K.add("R.compare.below-top")
        if op == "compare": continue
        # -- prices
        if new:
            if a != b and price.get("R") is not None: K.add(f"P.{fam}.uneven.{'left' if a > b else 'right'}")
            if price.get("p") and fam != "shl0":             # p of shl.zero is always 3
                inner = 2 * ((price["R"] if fam == "shl" else a if fam in ("near", "far") else a + b) + 2)
                if power_of_two(inner + 2): K.add(f"P.{fam}.p-edge.below")
                if power_of_two(inner): K.add(f"P.{fam}.p-edge.at")
        if paid and new:
            if W == w: K.add(f"P.{fam}.w.at")
            if C == c: K.add(f"P.{fam}.c.at")
            if C == 0: K.add("P.c0")
            K.add(f"H.{shape}.commit"); K.add(f"H.{fam}.commit")
        if fam == "shl0" and b >= bits(W) + 2:               # a natural shift would be certified here
            if paid: K.add("Z.shl0.paid")
            if f["phase"] == "PairCheck" and W < w: K.add("Z.shl0.refused")
            if b > 64: K.add("G.amount.shl0-64")
        if f["phase"] == "WorkCheck" and not f["cert"] and W == w - 1 and new: K.add(f"P.{fam}.w.under")
        if f["phase"] == "PairCheck":
            if W == w - 1 and C >= c: K.add(f"P.{fam}.w.under"); K.add(f"H.{fam}.work")
            if C == c - 1 and W >= w: K.add(f"P.{fam}.c.under"); K.add(f"H.{fam}.constr")
            if W < w and C < c: K.add("H.both"); K.add("H.shl0.both") if fam == "shl0" else 0
        if f["phase"] == "ConstructionCheck":
            if c - C == 1 and new: K.add(f"P.{fam}.c.under")
            if new: K.add(f"H.{fam}.constr")
            if C == 0 and new: K.add("H.C0"); K.add("H.C0." + fam)
            if new and fam == "far": K.add("H.far.constr0")
        if f["phase"] == "WorkCheck":
            z = frs["WorkCheck"]["width_evidence"]; S, D, cls = z["possible_widths"], z["deficit_image"], z["classification"]
            K.add(f"H.{fam}.work"); K.add("H.sized-both") if c is not None and c > C and new else 0
            if new: K.add("D.expression." + op)
            if new and ref[0] != ref[1]: K.add("D.expression.operands." + op)
            if new and C != doc["grant"]["C"]: K.add("D.expression.C-spent." + op)
            if new and f["visit"] > 1: K.add("D.expression.visit." + op)
            if z["exact_deficit"] is None and l["deficits"][1] is None and new and not f["cert"]: K.add("D.deficits.null." + op)
            kind = S["kind"]
            if not f["cert"]:
                sub = {"mul": "one" if a == b == 1 else "min1" if min(a, b) == 1 else "set", "funded": "b1" if b == 1 else "wide",
                       "shl": "wide" if a >= 2 else "11" if b == 1 else "a1", "near": "b1" if b == 1 else "R1" if a <= shift_ends(b)[0] else "b2", "far": "far",
                       "and": "set" if a == b else "interval", "or": "set", "xor": "set" if a != b else "one" if a == 1 else "interval",
                       "add": "one" if a == b >= 2 else "a1" if a == b else "two", "sub": "less" if a < b else "equal" if a == b else "next" if a == b + 1 else "two"}[fam]
                K.add(f"S.{fam}.{sub}")          # the sharp ones: where the next best rule would give another set
                if fam == "funded" and (b == 1 < a or b > 1 and a - b > 1): K.add(f"S.sharp.funded.{'b1' if b == 1 else 'K3'}")
                if fam == "far" and a > 1: K.add("S.sharp.far")
                if fam == "near" and S["lower"] > 1: K.add("S.sharp.near")
                if fam == "sub" and 1 < a < b: K.add("S.sharp.sub")
                K.add(f"D.{cls}.{kind}")
                K.add("D.kind." + kind) if C else 0
                if kind == "set" and len(D["members"]) < len(S["members"]): K.add("D.once")
                if kind == "interval" and S["lower"] != S["upper"] and D["lower"] == D["upper"] == 0: K.add("D.exact.fell-together")
                if kind == "interval" and S["lower"] == S["upper"]: K.add("D.exact.interval")
                if kind == "set" and z["exact_deficit"]: K.add("D.exact.set")
                K.add("D.requested." + ("null" if l["requested"][1] is None else "number")); K.add("D.deficits." + ("null" if l["deficits"][1] is None else "number"))
                if W and w > 2 ** 31: K.add("G.price.31")
                if w > 2 ** 63: K.add("G.price.63")
                if fam == "shl" and b == bits(W) + 1: K.add("Z.edge.below")
            else:
                K.add("Z.requested"); K.add("Z.a1" if a == 1 else "Z.a2"); K.add("Z.class." + cls); K.add("Z.a1.short") if a == 1 and cls == "short" else 0
                if b == bits(W) + 2: K.add("Z.edge.at")
                for side in ("lower", "upper"):
                    e = S[side]; gap = 2 ** min(e["power"], 4000) + e["plus"] - e["minus"] - C
                    if D[side] == 0: K.add("Z.image0." + side)
                    if gap == 0: K.add("Z.image0.exact")
                    if gap == 1: K.add("Z.image0.one-more")
                K.add("Z.C0" if C == 0 else "Z.C")
                K.add("Z.minimum." + ("expression" if isinstance(z["minimum"], dict) else "zero"))
                K.add("Z.deficits." + ("null" if l["deficits"][1] is None else "number"))
                if W < 2: K.add(f"Z.small.{W}")
                if b > 64: K.add("G.amount.cert-64")
    # -- surroundings
    prim = [f for f in facts if f["event"] in SEVEN]
    if any(prim[i]["site"] == g["site"] and g["visit"] > 1 for i in range(len(prim)) for g in prim[i + 1:]): K.add("E.site-again")
    names = [json.dumps(n) for f in prim if f["paid"] for n in f["names"]]
    for f in prim:
        if f["paid"] and f["names"][0] == f["names"][1]:
            site = doc["program"]["definitions"][f["site"].split(".")[0]]["sites"][f["site"].split(".")[1]]
            if site[2][0] == site[2][1]: K.add("E.shared"); K.add("N.twice-read")
        if f["paid"]:
            d, o = f["site"].split(".", 1); site = doc["program"]["definitions"][d]["sites"][o]
            if site[2][0] == site[2][1] and f["names"][0] != f["names"][1]: K.add("E.shared"); K.add("N.twice-formed")
            for k in site[2]:
                z = doc["program"]["definitions"][d]["sites"][k]
                if z[0] == "prim" and z[1] in SEVEN: K.add(f"E.nested.{z[1]}-in-{'seven'}"); K.add(f"E.left-first")
                if z[0] in ("call", "let"): K.add("E.nested." + z[0])
            if d != doc["program"]["entry"]: K.add("E.in-rule" if "rules" in doc["program"]["definitions"][d] else "E.in-call")
    lets = {f"{d}.{o}.b" for d, f in doc["program"]["definitions"].items() for o, x in f["sites"].items() if x[0] == "case_of"}
    if lets and any(L[f["line"]]["fragments"] and f["paid"] and any(q.get("transition") == "analysis-select" for q in L[:f["line"]]) for f in prim): K.add("E.in-branch")
    for f in facts:                                   # a value taken out of a formed pair
        if f["event"] == "get" and f["paid"]:
            l = L[f["line"]]; st = next(q for q in l["fragments"] if q["phase"] == "Stage")
            if st["route"] == "in-range" and any(L[g["line"]]["fragments"][-1].get("publication", {}).get("reference") == f["names"][0] for g in prim if g["row"] == "divmod.zero" and g["paid"]): K.add("N.div0-then")
            if st["route"] == "in-range" and any(L[g["line"]]["fragments"][-1].get("publication", {}).get("reference") == f["names"][0] for g in prim if g["row"] in ("divmod.short", "divmod.funded") and g["paid"]): K.add("N.div3.taken")
    last = L[-1]["projection"]; lf = facts[-1]; ll = L[lf["line"]]
    if "stop" in last:
        for p in ll.get("pending_primitives", []):
            if p["event"] in SEVEN: K.add("E.left-stops" if p["position"] == 1 else "E.right-stops")
    if "failure" in last and any(o in SEVEN for o in ops):
        if L[-2].get("transition") == "rule-selection" and any(p["event"] in SEVEN for p in ll.get("pending_primitives", [])): K.add("E.unmatched")
    sched = doc["context"]["schedule"]
    if isinstance(sched, dict) and "result" in last and not any(f["hook"] for f in facts): K.add("I.unreached")
    if "result" in last and facts[-1]["row"] in ("divmod.funded", "divmod.short"): K.add("E.result.pair")
    if "result" in last and facts[-1]["row"] == "divmod.zero": K.add("E.result.div0")
    if L2[0]["kind"] != "pre-entry":
        s = doc["selection"]; hit = [f for f in prim if f["site"] == f"{s[0]}.{s[1]}" and f["visit"] == s[2]]
        if hit: K.add("E.observer." + ("paid" if hit[0]["paid"] else "refused"))
        elif any(o in SEVEN for o in ops): K.add("E.observer.elsewhere")
    if max(doc["grant"].get("W", 0), doc["grant"].get("C", 0)) >= 2 ** 64: K.add("G.grant")
    if not zero_in_pool and any(f["paid"] and f["event"] in SEVEN for f in facts): K.add("B.nopool-zero")
    # an analysis as operand at a site that is not live
    ent = doc["program"]["entry"]; reach = set(); todo = [ent]
    while todo:
        n = todo.pop()
        if n in reach: continue
        reach.add(n); todo += [x[1] for x in doc["program"]["definitions"][n]["sites"].values() if x[0] == "call"]
    for n, f in doc["program"]["definitions"].items():
        for x in f["sites"].values():
            if x[0] == "prim" and x[1] in SEVEN and any(f["sites"][k][0] == "case_of" for k in x[2]) and n not in reach: K.add("B.screen.dead")
            if x[0] == "prim" and x[1] in SEVEN and any(f["sites"][k][0] == "let" and f["sites"][f["sites"][k][1]][0] == "case_of" for k in x[2]): K.add("B.screen.initializer")
    return K
