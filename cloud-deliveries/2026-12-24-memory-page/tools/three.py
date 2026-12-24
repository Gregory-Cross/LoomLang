"""Three counts on the same ten programs, and what the evaluator's process really took.

page    the page's A+g
digits  only the binary digits of formed numbers
all     everything a person would call held: values of the start too, and the places of the running call"""
import json, os, sys, resource, subprocess, tempfile
import alive
from write import program

def shallow(v): return alive.bits(v.n) if v.kind == "nat" else 1 + len(v.slots) if v.kind == "tuple" else 2

class Three(alive.Run):
    digits = whole = 0
    def alive(self):
        for start, name in ((False, "digits"), (True, "whole")):
            seen, todo, n = set(), [v for p in self.calls for v in p], 0
            if self.held is not None: todo.append(self.held)
            while todo:
                v = todo.pop()
                if id(v) in seen: continue
                seen.add(id(v)); todo.extend(v.slots)
                if start: n += shallow(v)
                elif v.kind == "nat": n += v.cells
            if start: n += len(self.calls) + sum(map(len, self.calls))
            self.now = {**getattr(self, "now", {}), name: n}
        return super().alive()
    def event(self, d, site, kind, w, c, g=None, both=False):
        super().event(d, site, kind, w, c, g, both)
        made = self.defs[d]["sites"][site] if kind != "entry" else ["entry"]
        num = 0 if made[0] in ("tuple", "case") or made[:2] == ["prim", "compare"] else max(0, c - 3) if made[:2] == ["prim", "divmod"] else c
        self.digits = max(self.digits, self.now["digits"] + num); self.whole = max(self.whole, self.now["whole"] + c + (kind in ("call", "entry")))

def rss(doc):
    b = json.dumps(doc, separators=(",", ":")).encode(); f = tempfile.TemporaryFile(); f.write(b); f.seek(0); out = tempfile.TemporaryFile()
    p = subprocess.Popen([os.environ["LIVE_EXE"], doc["batch"] + "/" + doc["start"], "ordinary", "program-stdin", str(len(b))], stdin=f, stdout=out, stderr=subprocess.DEVNULL)
    _, st, ru = os.wait4(p.pid, 0); return ru.ru_maxrss, os.waitstatus_to_exitcode(st), out.tell() or os.fstat(out.fileno()).st_size

if __name__ == "__main__":
    k = lambda e: e
    down = lambda more: (("n", "a"), ("of", ("compare", "n", 0), "order", {2: ("_", ("call", "f", ("sub", "n", 1), more))}, "a"))
    twice = "x"
    names = ("x")
    for i in range(40): names = ("let", "n%d" % i, "x", names)
    dbl = "x"
    P = [("answers its input, 1 digit", {"main": (("x",), "x")}, 1),
         ("answers its input, 100,000 digits", {"main": (("x",), "x")}, 2 ** 100000 - 1),
         ("a loop that keeps nothing, 300 turns", {"main": (("x",), ("call", "f", "x", 0)), "f": down("n")}, 300),
         ("a list of 300 numbers, built and kept", {"main": (("x",), ("call", "f", "x", 0)), "f": down(("t", "n", "a"))}, 300),
         ("a pair of itself, 300 times over", {"main": (("x",), ("call", "f", "x", 0)), "f": down(("t", "a", "a"))}, 300),
         ("one number of 5,000 digits", {"main": (("x",), ("shl", 1, "x"))}, 4999),
         ("40 names for the input", {"main": (("x",), names)}, 2 ** 1000),
         ("200 calls that wait", {"main": (("x",), ("call", "s", "x")), "s": (("n",), ("of", ("compare", "n", 0), "order", {2: ("_", ("add", 1, ("call", "s", ("sub", "n", 1))))}, 0))}, 200),
         ("5,000 digits divided by themselves", {"main": (("x",), ("divmod", "x", "x"))}, 2 ** 5000 - 1),
         ("two definitions call each other in last place, 300", {"main": (("x",), ("call", "a", "x")),
            "a": (("n",), ("of", ("compare", "n", 0), "order", {2: ("_", ("call", "b", ("sub", "n", 1)))}, "n")),
            "b": (("n",), ("of", ("compare", "n", 0), "order", {2: ("_", ("call", "a", ("sub", "n", 1)))}, "n"))}, 300)]
    print(f"{'':52}{'page':>8}{'digits':>8}{'all':>8}{'work':>12}{'constr.':>9}{'process KiB':>12}{'record':>10}")
    for name, prog, x in P:
        if name.startswith("a pair of itself"): x = 14            # the record's list is small, the text form would be 2^14
        doc = program(prog, x); doc["grant"] = dict(W=10 ** 12, C=10 ** 12, L=10 ** 12); doc["context"]["descriptors"]["profile"] = "a4-live"
        r = Three(doc).run(); m, code, n = rss(doc)
        print(f"{name:52}{r.largest:8}{r.digits:8}{r.whole:8}{r.paid[0]:12}{r.paid[1]:9}{m:12}{n:10}" + ("" if code == 0 else "  exit %d" % code))
