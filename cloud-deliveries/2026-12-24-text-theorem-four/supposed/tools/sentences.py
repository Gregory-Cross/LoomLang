"""The sentences of Assumed.lean for a run of a text, as a machine for at.py: what each call does to `Memory`. A sentence whose hypotheses don't hold
raises Gap: then Assumed says nothing of a call that the text makes. Written from Assumed.lean alone, but for the price of one event
(model.py) and for what is expected at a limit of nested calls, where Assumed says less: "strict" below."""
import copy
from model import pay, NONE
import next as N
class Memory: pass
class Gap(Exception): pass
class Sentences:
    def __init__(self, text, offer, frame, depth):
        self.t, self.offer, self.depth = N.Text(text), offer, depth; self.rows = self.t.rows
        self.script, self.states, self.used, self.formed, self.operands = [], [], [], [], None
        m = self.m = Memory(); m.cells = {}; m.below = []; m.result = None; m.bal = tuple(offer["grant"]); m.trace = []; m.stop = m.record = None; m.fault = m.short = m.limit = m.guard = False; m.passed = {}
        self.size = frame; self.keep("r_begin", None, None)
    def keep(self, name, call, answer, loose=False):
        m = self.m; full = lambda c: [c.get(i) for i in range(self.size)]
        self.states.append(dict(name=name, answer=answer, loose=loose, cells=[full(c) for _, c in reversed(m.below)] + [full(m.cells)], result=m.result, bal=m.bal, trace=m.trace, stop=m.stop, record=m.record, limit=m.limit, operands=self.operands))
        self.operands = None
        self.used.append(name)
        if call: self.script.append(call)
    fault = lambda M, s: M.m.fault
    short = lambda M, s: M.m.short
    ready = property(lambda M: M.m.stop is None and M.m.record is None and not (M.m.fault or M.m.short or M.m.limit or M.m.guard))
    def need(self, holds, what):
        if not holds: raise Gap(what)
    def call(self, c, s):
        name, answer = self.does(*c); m = self.m
        self.keep(name, c, int(answer), loose=m.stop is not None); return s, answer
    def values(self, i): return [self.m.cells.get(self.rows[a]["dest"]) for a in self.rows[i]["args"] or []]
    def pays(self, i, tail):
        m = self.m; r = self.rows[i]; d = N.event(self.t, self.view(), i, self.offer); self.need(self.ready, "ready"); self.need(d, "due"); isCall = d[1] == "CALL"
        self.need(isCall or not tail, "a tail call's row"); self.need(isCall or m.cells.get(d[3]) is None, "empty cell"); self.need(not isCall or None not in self.values(i), "arguments")
        self.operands = self.values(i) if isCall else None
        p = pay(self.offer["schedule"], d, m.bal, m.trace); base = "r_call" if isCall else "r_step"; kind = " tail" if tail else ""
        if isCall and not tail and len(m.below) + 1 == self.depth and (p[0] == "go" or p[1][:2] == ("interrupted", "commit")):  # strict: the stop line of the build
            m.stop = ("interrupted", "hold", "stack guard", d[0], sum(e[0] == d[0] for e in m.trace) + 1, (1, 0)); m.limit = m.guard = True; return base + " at the depth", False
        at = " at the depth" if isCall and not tail and len(m.below) + 1 == self.depth else " in the last frame" if tail and len(m.below) + 1 == self.depth else ""
        if p[0] == "go":
            m.bal, m.trace = p[1], p[2]
            if d[2][1]: self.formed.append(d[2][4])
            if not isCall: m.cells[d[3]] = d[2][4]
            return base + kind + at + ", paid", True
        if p[1][:2] == ("interrupted", "commit") and not isCall: m.cells[d[3]] = d[2][4]        # `Stopped` leaves the cells open; the value is there
        m.stop, m.bal, m.trace = p[1:]; return base + kind + at + ", " + (p[1][0] + " " + p[1][3] if p[1][0] == "cut" else "planned " + p[1][1]), False
    def view(self): v = Memory(); v.frames = [dict(cells=[self.m.cells.get(i) and (self.m.cells[i], None) for i in range(self.size)])]; return v
    def does(self, k, i):
        m = self.m; c = m.cells; full = lambda j: c.get(j) is not None
        if k == "step": return self.pays(i, False)
        if k == "tail": return self.pays(i, True)
        if k == "clean": self.need(not m.fault, "fault"); c.pop(i, None); return "r_clean", True
        if k == "tidy": raise Gap("short")
        if k == "project":
            if m.stop is None: self.need(self.ready and m.result is not None, "project"); m.record = (("returned", m.result), m.bal, m.trace); return "r_project", True
            self.need(m.record is None and not m.fault, "projectStop"); m.record = (m.stop, m.bal, m.trace); return "r_projectStop" + (" after the depth" if m.guard else ""), True
        if k == "give": self.need(m.result is not None and not m.fault, "result"); m.result = None; return "r_releaseResult", True
        if k == "release": self.need(full(i) and not m.fault, "full cell"); del c[i]; return "r_release", True
        if k == "move": self.need(full(i) and m.result is None and not m.fault, "move"); m.result = c.pop(i); return "r_move", True
        self.need(self.ready, "ready")
        if k == "open": return "r_open", True
        if k == "bind":
            r = self.rows[i]; self.need(r["op"] == "LET", "let"); a = self.rows[r["args"][0]]["dest"]; self.need(full(a) and not full(r["binding"]), "bind"); c[r["binding"]] = c.pop(a); return "r_bind", True
        if k == "enter": self.need(self.rows[i]["op"] == "ANALYSIS", "analysis"); return "r_enter", True
        if k == "receive": self.need(m.passed.get(i) is not None and not full(i), "receive"); c[i] = m.passed[i]; return "r_receive", True
        if k == "return":
            self.need(full(i) and m.below, "return"); row, up = m.below[0]; d = self.rows[row]["dest"]; self.need(up.get(d) is None, "caller's cell"); up[d] = c.pop(i); return "r_return", True
        if k == "jump":
            cs = [self.rows[a]["dest"] for a in self.rows[i]["args"]]; n = len(cs)
            self.need(all(x >= n and full(x) for x in cs), "the arguments of a jump"); self.need(not any(full(j) for j in range(n)), "the parameters of a jump")
            old = dict(c)
            for x in cs: c.pop(x, None)
            for j in range(n): c[j] = old[cs[j]]
            return "r_jump", True
        raise Gap(k)
    def select(self, i, s):
        m = self.m; c = m.cells; r = self.rows[i]; self.need(self.ready and r["op"] == "ANALYSIS", "ready"); a = self.rows[r["args"][0]]["dest"]; v = c.get(a); self.need(v is not None, "subject")
        into = None
        if v[0] == "c" and v[1] == r["choice"]:
            k = next((k for k, (tag, _) in enumerate(r["arms"]) if tag == v[2]), None)
            if k is not None: into = (r["arms"][k][1], v[3])
            else: self.need(len(r["arms"]) + 1 < r["arity"], "no path"); k = len(r["arms"])
        else: k = r["arity"] - 1; into = (r["dest"], NONE)
        self.need(not into or c.get(into[0]) is None, "a cell to fill")
        del c[a]
        if into: c[into[0]] = into[1]
        self.keep("r_select", ("select", i), k); return s, k
    def abandon(self, s): self.keep("r_abandon", ("abandon", 0), -1, self.m.stop is not None); return s
    def close(self, s): self.keep("r_close", ("close", 0), -1); return s
    def enter(self, i, cs, s, F):
        m = self.m; self.need(self.rows[i]["callee"] and [self.rows[a]["dest"] for a in self.rows[i]["args"]] == list(cs), "the block's cells are the row's")
        m.passed = {j: m.cells.get(c) for j, c in enumerate(cs)}; m.below.insert(0, (i, {j: v for j, v in m.cells.items() if j not in cs})); m.cells = {}; self.keep("c_enter", ("push", i), -1); return s
    def leave(self, s): m = self.m; m.cells = m.below.pop(0)[1]; self.keep("c_leave", ("pop", 0), -1, m.stop is not None); return s
