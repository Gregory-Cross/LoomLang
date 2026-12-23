"""Reads one run of the evaluator beside the written programme. Each record must be the next one the programme calls for.
The records decide only which arm and which rule. replay(document, records) -> dict: events (rows in the author's form), stop, cuts, projection, faults."""
import json, os, sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import ref

class End(Exception): pass
class Fault(Exception): pass
def need(ok, what):
    if not ok: raise Fault(what)

def row_of(node, r):
    """The row of a committed event, from its own headers."""
    k = node[0] if node else "entry"
    if k in ("local", "literal"): return k + ".read"
    if k == "entry": return "top.entry"
    if k == "call": return "call.ordinary"
    if k in ("tuple", "case"): return k + ".form"
    f = r["fragments"]
    h = f[0]["operand_headers"]
    kinds = [x["kind"] for x in h]
    if k == "prim":
        op = node[1]
        if kinds != ["natural"] * 2: return op + ".wrong-kind"
        return op + ".natural" if op != "compare" else "compare.same-width" if h[0]["width"] == h[1]["width"] else "compare.different-width"
    if k == "length": return "length.tuple" if kinds == ["tuple"] else "length.wrong-kind"
    if kinds != ["tuple", "natural"]: return "get.wrong-kind"
    return "get.inside" if [x for x in f if x["phase"] == "PositionCheck"][0]["in_range"] else "get.outside"

def replay(d, recs):
    defs = d["program"]["definitions"]; it = iter(recs); visits = Counter(); rows = []; got = {}; grant = [d["grant"]["W"], d["grant"]["C"]]; paid = [0, 0]
    pend = {"operand": "pending_primitives", "argument": "pending_arguments", "field": "pending_construction", "payload": "pending_construction"}
    def structure(kind, f, o, a, v=None):
        r = next(it, None)
        need(r and r["kind"] == "private-structure" and r["transition"] == kind and [r["definition"], r["occurrence"]] == [f, o] and r["activation"] == a and (v is None or r["visit"] == v), "structure %s %s.%s" % (kind, f, o))
        return r
    def event(f, o, a, node, frames, subs, jump=False):
        nonlocal paid
        r = next(it, None); visits[f, o] += 1; v = visits[f, o]
        need(r and r["kind"] == "private-event" and [r["definition"], r["occurrence"], r["visit"]] == [f, o, v], "event %s.%s %s" % (f, o, v))
        need(r["activation"] == (None if node is None else a), "activation")
        need(r["balances_before"] == [grant[i] - paid[i] for i in (0, 1)] and r["committed_prefix_before"] == sum(x["phase"] == "commit" for x in rows), "balance before")
        # The frames the record keeps: the open sums, calls and formations of the whole run, outermost first.
        for member in set(pend.values()):
            want = [[x[0], x[1], x[3] + 1, x[4]] for x in frames if pend.get(x[2]) == member]
            have = [[x["definition"], x["occurrence"], x["position"], x["activation"]] for x in r.get(member, [])]
            need(have == want, "%s at %s.%s: %s for %s" % (member, f, o, have, want))
        t = r["terminal"]; stop = t.get("stop"); done = "commit" in t; phases = [x["phase"] for x in r["fragments"]]
        phase = "commit" if done else stop["after"] if stop and stop["phase"] == "HostStop" else "cut"
        hold = r["holds_reached"]; q = r["requested"]
        if done:
            c = t["commit"]
            need(r["event_debit"] == q == r["attempted_debit"] and [c["definition"], c["occurrence"], c["visit"], c["activation"]] == [f, o, v, a] and hold[-1] == q and r["holds_consumed"] == [q] and phases[-1] == "Commit" and phases.count("FullHold") == 1 and not r["holds_released"], "commit parts")
            paid = [paid[i] + q[i] for i in (0, 1)]
        else: need(r["event_debit"] == [0, 0] and r["attempted_debit"] is None and not r["holds_consumed"] and "Commit" not in phases, "a debit without commit")
        if phase == "before-quote": need(q is None and r["fragments"] == [] and hold == [] and r["request_prefix"] == [] and r["debit_attempted"] is False and "scheduled_stage" not in stop, "before-quote parts")
        if phase == "hold": need(phases[-2:] == ["HostStop", "Release"] and phases.count("Release") == 1 and phases.count("HostStop") == 1 and r["fragments"][-1]["pair"] == q == stop["outstanding_at_stop"] and r["holds_released"] == [q] and "Stage" not in phases, "hold parts")
        need(r["outstanding"] == [0, 0] and r["settled"] == [grant[i] - paid[i] for i in (0, 1)] and r["committed_pair"] == paid, "settlement")
        rows.append(dict(site=[f, o, v], activation=a, planned_row=row_of(node, r) if done else None, price=q if done else None, context=frames, subjects=subs, jump_candidate=jump, phase=phase, requested=q, event_debit=r["event_debit"], outstanding_at_stop=q if phase == "hold" else [0, 0], available_after_settlement=r["settled"]))
        if stop:
            got["stop"] = stop; got["open"] = subs; got["frames"] = frames; got["last"] = r
            if phase == "cut" and node and node[0] == "call" and "rules" in defs[node[1]]:
                r = next(it, None); need(r and r.get("transition") == "rule-selection" and r["selection"] == "unreached", "unreached rule line"); got["unreached"] = 1
            raise End
        return r
    def call(f, a, frames, subs, rule):
        """The body of f in activation a. rule: the rule line, or None."""
        while True:
            x = defs[f]
            if "root" in x: o = x["root"]
            else:
                need(rule, "no rule line")
                if "selected" not in rule: got["unmatched"] = f; raise End
                o = x["rules"][rule["selected"]["rule"]]["body"]
            j = run(f, o, a, frames, subs, True)
            if j is None: return
            a, rule = j
    def run(f, o, a, frames, subs, tail=False):
        n = defs[f]["sites"][o]; k = n[0]
        def child(x, what, i, t=False, s=subs): return run(f, x, a, frames + [[f, o, what, i, a]], s, t)
        if k == "let":
            child(n[1], "let-init", 0); structure("let-extension", f, o, a); return child(n[2], "let-body", 0, tail)
        if k == "case_of":
            visits[f, o] += 1; v = visits[f, o]
            structure("analysis-enter", f, o, a, v); child(n[1], "subject", 0, s=subs + [[f, o, v, a]])
            s = structure("analysis-select", f, o, a, v)["selection"]
            if s["kind"] == "branch": return child(n[3][s["position"]][1], "arm", s["position"], tail)
            if s["kind"] == "else": return child(n[4], "else", 0, tail)
            return
        what, kids = {"prim": ("operand", n[2] if k == "prim" else 0), "length": ("operand", n[1:]), "get": ("operand", n[1:]), "tuple": ("field", n[1]), "case": ("payload", n[3:]), "call": ("argument", n[2] if k == "call" else 0)}.get(k, ("", []))
        for i, x in enumerate(kids): child(x, what, i)
        jump = k == "call" and tail and n[1] == f
        r = event(f, o, a, n, frames, subs, jump)
        if k != "call": return
        to = [x for x in r["fragments"] if x["phase"] == "Commit"][0]["publication"]["activation"]
        rule = structure("rule-selection", f, o, a) if "rules" in defs[n[1]] else None
        if jump: return to, rule
        call(n[1], to, frames + [[f, o, "callee", 0, a]], subs, rule)
    entry = d["program"]["entry"]
    try: event(entry, "entry", 1, None, [], []); call(entry, 1, [], [], None)
    except End: pass
    rest = list(it); p = rest.pop() if rest else None
    need(p and p["kind"] == "public-projection", "no projection last")
    need(all(x.get("transition") == "analysis-subject-cut" for x in rest), "a line that is no cut: %s" % [x.get("transition", x["kind"]) for x in rest])
    cuts = [[x["definition"], x["occurrence"], x["visit"], x["activation"]] for x in rest]
    need(cuts == (got["open"][::-1] if "stop" in got else []), "cuts %s, open %s" % (cuts, got.get("open")))
    need(all(x["stop"] == got["stop"] for x in rest), "the stop in a cut")
    pr = p["projection"]
    need(("stop" in pr) == ("stop" in got) and ("failure" in pr) == ("unmatched" in got) and ("result" in pr) == (not got.get("stop") and "unmatched" not in got), "ending")
    if "stop" in got and got["stop"]["phase"] == "HostStop": need(pr["stop"] == {"cause": got["stop"]["cause"]} and p["private_projection_accesses"] == [], "public stop")
    return dict(events=rows, stop=got.get("stop"), cuts=cuts, projection=pr, paid=paid, prefix=sum(x["phase"] == "commit" for x in rows), frames=got.get("frames"), unreached=got.get("unreached", 0), unmatched=got.get("unmatched"))

def plain(recs):
    """The records without what names the observer."""
    out = []
    for r in recs:
        r = {k: v for k, v in r.items() if k not in ("observer", "private_projection_accesses")}
        if "projection" in r: r["projection"] = {k: v for k, v in r["projection"].items() if k not in ("selected_debit", "available")}
        out.append(r)
    return out
