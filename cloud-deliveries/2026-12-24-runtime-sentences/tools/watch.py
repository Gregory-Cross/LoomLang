"""From the states and the lines of a run to what the theorem looks at, and the comparison with the sentences."""
import json, collections
from model import *
SEEN = set()
LIMITS = {"ticket table", "commit ordinal", "activation", "site visit", "account capacity", "quote capacity", "stage size", "retain overflow", "formed"}
def content(v): # the digits are hexadecimal
    if v is None or v == "dead": return v
    if v[0] == "n": return nat(int(v[1], 16))
    return ("t", *map(content, v[1:])) if v[0] == "t" else ("c", v[1], v[2], content(v[3]))
def spell(v, choices):
    if v[0] == "n": return str(v[1])
    if v[0] == "t": return "\u27e8" + ",".join(spell(x, choices) for x in v[1:]) + "\u27e9"
    return "%s.%d(%s)" % (choices[v[1]], v[2], spell(v[3], choices))
def widths(q, w):
    """lo and hi of the line of a work cut."""
    for f in q["fragments"]:
        e = f.get("width_evidence")
        if e:
            d = e["possible_widths"]
            return (d["lower"], d["upper"]) if d["kind"] == "interval" else (d["members"][0], d["members"][-1])
    return (w["requested"][1],) * 2

class View:
    """The memory after each call, one after another."""
    def __init__(self, offer, choices):
        self.offer, self.choices, self.trace, self.bal, self.stop, self.record, self.limit, self.at, self.lines = offer, choices, [], offer["grant"], None, None, False, 0, []
    def next(self, s, out):
        new = out[self.at:s["bytes"]]; self.at = s["bytes"]
        self.lines, self.whole = [], new == b"" or new.endswith(b"\n")
        for line in new.splitlines() if self.whole else []:
            q = json.loads(line); self.lines.append(q)
            if q["kind"] == "private-event":
                site, visit = (q["definition"], q["occurrence"]), q["visit"]
                self.bal = tuple(q["settled"])
                if "commit" in q["terminal"]:
                    self.trace = [(site, visit, q["event"], *q["event_debit"])] + self.trace
                if "stop" in q["terminal"]:
                    z = q["terminal"]["stop"]
                    assert (z["definition"], z["occurrence"], z["visit"]) == (*site, visit)
                    if "axis" in z:
                        lo, hi = widths(q, q)
                        self.stop = ("cut", site, visit, z["axis"], q["requested"][0], lo, hi, tuple(q["balances_before"]))
                    else: self.stop = ("interrupted", z["after"], z["cause"], site, visit, tuple(z["outstanding_at_stop"]))
            elif q["kind"] == "public-projection":
                p = q["projection"]
                self.record = ("returned", p["result"]) if "result" in p else ("stopped", p["stop"])
        self.limit |= bool(s["resource"] or s["unsent"] or s["fault"] in LIMITS or (s["stop"] == 3 and not s["planned"]))
        record = self.record
        if record and record[0] == "returned":
            v = content(s["result"])                       # the value is in the result until it is given back
            said = v is not None and str(record[1]) == spell(v, self.choices)
            record = getattr(self, "kept", None) or (("returned", v if said else record[1]), self.bal, list(self.trace))
            self.kept = record
        elif record:
            e = self.stop
            want = e and (dict(axis=e[3]) if e[0] == "cut" else dict(cause=e[2]))
            record = (e if record[1] == want else record, self.bal, list(self.trace))
        return Memory([content(v) for v in s["cells"][0]], content(s["result"]), self.bal, self.trace, self.stop, record, s["fault"] is not None,
                      bool(s["resource"] or s["unsent"]), self.limit)

def judge(rows, offer, choices, script, out, states, once, tally, wrong, excused=False):
    """Compare every call of a run with its sentence. `excused`: something was planted that may bring a limit."""
    view = View(offer, choices)
    before = view.next(states[0], out)
    allowance = Memory([None] * len(before.cells), None, offer["grant"])
    tally["r_begin", "start"] += 1
    if before.all() != allowance.all(): wrong.append(("r_begin", script, before.all()))
    for k, (call, s) in enumerate(zip(script, states[1:])):
        now = view.next(s, out)
        want = supposed(rows, offer, before, *call, once=once)
        if want and "dead" not in before.cells:
            name, answer, members, escape = want
            state = hash((str(rows), str(offer), str(before.all()), call))   # the same state may come again
            if state not in SEEN: SEEN.add(state); tally["(different states)", name] += 1
            got = now.all()
            bad = [x for x in members if got[x] != members[x]]
            lines = {"r_step": 1, "r_project": 1, "r_projectStop": 1}.get(name, 0)
            if s["answer"] != answer: bad.append("answer")
            if len(view.lines) != lines: bad.append("lines")
            if escape and now.limit and (escape == "any" or s["answer"] == 0) and excused: tally[name, "a limit"] += 1
            elif bad: wrong.append((name, script[:k + 1], bad, s["answer"], s["fault"], {x: (members.get(x), got.get(x)) for x in bad}))
            else: tally[name, kind(name, before, now, call, rows)] += 1
            # beyond the sentences: nothing is lost, every full cell has its ticket, and `spent` agrees with the lines
            if not now.limit and not now.fault:
                left = tuple(g - x for g, x in zip(offer["grant"], s["spent"]))
                if s["full"] != s["tickets"] or not s["owned"] or left != now.bal: wrong.append(("(account)", script[:k + 1], s["full"], s["tickets"], s["owned"], left, now.bal))
        elif not want: tally["(no sentence)", call[0]] += 1
        if before.limit and not now.limit: wrong.append(("r_limit", script[:k + 1]))
        elif before.limit: tally["r_limit", call[0]] += 1
        before = now
    return before, view

def kind(name, before, now, call, rows):
    if name == "r_step":
        op = rows[call[1]]["op"].lower()
        if now.stop is None: return "paid " + op + (", balance used up" if now.bal[0] == 0 else ", construction used up" if now.trace[0][4] and now.bal[1] == 0 else "")
        if now.stop[0] == "cut": return "cut %s, %s" % (now.stop[3], "one too little" if now.stop[4 if now.stop[3] == "work" else 6] - now.bal[now.stop[3] != "work"] == 1 else "more")
        return "planned " + now.stop[1]
    if name == "r_clean": return "full" if call[1] < len(before.cells) and before.cells[call[1]] is not None else "empty"
    if name in ("r_release", "r_move", "r_releaseResult", "r_abandon"):
        return "after a limit" if before.limit else "after a refusal" if before.stop else "after the record" if before.record else "running"
    if name == "r_projectStop": return before.stop[0] + " " + str(before.stop[3] if before.stop[0] == "cut" else before.stop[1]) + (", result full" if before.result else "")
    return {"n": "natural", "t": "tuple", "c": "case"}[before.result[0]]
