"""Three ways to count an open call, and the length of the answers, on the shelf. python3 -B calls.py FOLDER_OF_STARTS

kept     as the page says: 1, and 1 for each thing that a waiting call keeps
written  the design's proposal (A-g of the first page): from its Commit to its return, 1 + parameters + the most that any path of its text could hold
one      1 for each open call and nothing more"""
import glob, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from alive import Run
from against import text


class Calls(Run):
    def __init__(self, doc, rule):
        super().__init__(doc)
        self.rule, self.memo, self.names = rule, {}, []

    def room(self, d, site):
        """The most places on any path of the text."""
        if (d, site) not in self.memo:
            n, f = self.defs[d]["sites"][site], lambda s: self.room(d, s)
            if n[0] in ("local", "literal"): r = 1
            elif n[0] == "let": r = max(f(n[1]), 1 + f(n[2]))
            elif n[0] == "case_of": r = max([1, f(n[1])] + [1 + f(b) for _, b in n[3]] + ([f(n[4])] if n[4] else []))
            else:
                c = n[1] if n[0] == "tuple" else n[2] if n[0] in ("call", "prim") else [n[3]] if n[0] == "case" else n[1:]
                r = max([1] + [i + f(s) for i, s in enumerate(c)])
            self.memo[d, site] = r
        return self.memo[d, site]

    def frame(self, d):
        e = self.defs[d]
        def variables(p): return 1 if p[0] == "var" else sum(map(variables, p[3]))
        inner = max(sum(map(variables, r["patterns"])) + self.room(d, r["body"]) for r in e["rules"]) if "rules" in e else self.room(d, e["root"])
        return 1 + len(e["parameters"]) + inner

    def alive(self):
        values, calls = super().alive()
        return values, len(self.names) if self.rule == "one" else sum(map(self.frame, self.names)) if self.rule == "written" else calls

    def event(self, d, site, kind, w, c, g=None, both=False):
        if g and self.rule != "kept":
            target = d if kind == "entry" else self.defs[d]["sites"][site][1]
            g = 1 if self.rule == "one" else self.frame(target)
        super().event(d, site, kind, w, c, g, both)

    def enter(self, name, args):
        self.names.append(name)
        v = super().enter(name, args)
        self.names.pop()
        return v


def row(f):
    doc = json.load(open(f, encoding="utf-8"))
    r = {k: Calls(doc, k).run() for k in ("kept", "written", "one")}
    a = r["kept"]
    assert a.largest == Run(doc).run().largest
    if "result" in a.end:
        long = len(json.dumps(text(a.end["blocks"], a.end["result"]), ensure_ascii=False)), len(json.dumps(a.end["blocks"], separators=(",", ":")))
    else: long = "-", "-"
    top = max((e for e in a.events if e["check"]), key=lambda e: e["values"] + e["calls"] + e["growth"])
    return f"{os.path.basename(f)[:-11]:36}{a.largest:6}{r['written'].largest:9}{r['one'].largest:6}{len(a.events):8}   {long[0]:>6} {long[1]:>6}"


if __name__ == "__main__":
    print(f"{'largest_alive':36}{'kept':>6}{'written':>9}{'one':>6}  events   answer: signs as text, as a list")
    with ProcessPoolExecutor(3) as pool:
        for r in pool.map(row, sorted(glob.glob(sys.argv[1] + "/*.start.json"))): print(r)
