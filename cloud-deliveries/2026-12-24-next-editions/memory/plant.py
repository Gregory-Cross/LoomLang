"""Plant sixteen changes of the rules in dot's model alive.py and see which documents notice.

usage: python3 plant.py ALIVE.py DOT0633_FOLDER
A document notices a change if one of its forecast answers (the asked amounts in order, the ending, the largest
amount passed) comes out otherwise at one of its limits: peak, peak-1, peak+1 or ample; for the ten documents
"which limit" and those with a grant of their own only at that grant. "short view": the ending and largest alone.
"""
import copy, json, pathlib, sys
src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"); dot = pathlib.Path(sys.argv[2])
here = pathlib.Path(__file__).resolve().parent
WC = '''        if w is None or w > self.W - self.paid[0]: raise End({"stop": {"axis": "work"}})
        if c > self.C - self.paid[1]: raise End({"stop": {"axis": "construction"}})
'''
HOLD = '        if stop == "hold": raise End({"stop": {"cause": self.stop[2]}})\n'
MAX = '            self.largest = max(self.largest, asked)\n'
READ = '\ndef is_read(defs, d, binder): return any(r == ["local", binder] for r in defs[d]["sites"].values())\n\nclass Run:'
P = [   # name, what is changed, [(old text, new text)]; each old text stands exactly once, else the plant is refused
 ("late", "what dies is still counted at the next event", [("if self.held is not None: todo.append(self.held)\n",
    "if self.held is not None: todo.append(self.held)\n        now = list(todo); todo += getattr(self, 'before', []); self.before = now\n")]),
 ("frame", "a called frame isn't counted, its kept places are", [("sum(1 + len(places) for places in self.calls[:-1])", "sum(len(places) for places in self.calls[:-1])"),
    ("g=0 if jump else 1 + depth", "g=0 if jump else depth")]),
 ("shared", "a shared value counts at each place", [("if v.cells and id(v) not in seen:", "if v.cells:")]),
 ("unread", "a name that nobody reads keeps nothing (the draft: it keeps)", [("\nclass Run:", READ),
    ("            places.append(first)\n", "            if is_read(self.defs, d, f'{d}.{site}'): places.append(first)\n"),
    ("                    places.append(payload) ", "                    if is_read(self.defs, d, f'{d}.{site}.b{k}'): places.append(payload) "),
    ("                        for x, v in found:\n                            places.append(v); ", "                        del places[:]\n                        for x, v in found:\n                            if is_read(self.defs, name, f'{name}.r{r}.{x}'): places.append(v)\n                            "),
    ("body, env = definition[\"root\"], None\n", "body, env = definition[\"root\"], None\n                places[:] = [v for p, v in zip(definition['parameters'], args) if is_read(self.defs, name, f'{name}.{p}')]\n")]),
 ("scope", "a let or branch keeps its value to the return of the call", [
    ("            if out is not JUMP: del places[depth:]\n            return out\n        if kind == \"case_of\"", "            return out\n        if kind == \"case_of\""),
    ("                    if out is not JUMP: del places[depth:]\n", ""),
    ("        for child in children: places.append(self.eval(d, child, env, False))\n        got = places[depth:]\n", "        got = []\n        for child in children: got.append(self.eval(d, child, env, False)); places.append(got[-1])\n"),
    ("g=0 if jump else 1 + depth", "g=0 if jump else 1 + len(places) - len(got)"),
    ("            del places[depth:]\n            return self.enter(", "            for v in got: places.remove(v)\n            return self.enter("),
    ("        del places[depth:]\n        self.held = None", "        for v in got: places.remove(v)\n        self.held = None")]),
 ("strict", "the peak itself as the limit is refused", [("asked <= self.L", "asked < self.L")]),
 ("jump", "a jump opens a frame", [("jump = last and node[1] == d", "jump = False")]),
 ("order", "the new limit is named before work and construction", [(WC, ""), (HOLD, WC + HOLD)]),
 ("hold", "a check followed by a stop under the hold isn't in largest", [(MAX, ""), (HOLD, HOLD + "        if g > 0: self.largest = max(self.largest, asked)\n")]),
 ("rule", "a variable of a rule is no place of its own", [("places.append(v); env = (f\"{name}.r{r}.{x}\"", "env = (f\"{name}.r{r}.{x}\"")]),
 ("nofit", "a call that no rule fits asks for nothing", [("g=0 if jump else 1 + depth", "g=0 if jump or self.hopeless(node[1], got) else 1 + depth"),
    ("    def match(self, p, v, found):\n", "    def hopeless(self, name, args):\n        q = self.defs[name]\n        return 'rules' in q and not any(all(self.match(p, a, []) for p, a in zip(r['patterns'], args)) for r in q['rules'])\n\n    def match(self, p, v, found):\n")]),
 ("division", "a division makes one value: its two numbers die with the pair", [("V(\"nat\", n=q, cells=bits(q)), V(\"nat\", n=r, cells=bits(r))), cells=3)", "V(\"nat\", n=q), V(\"nat\", n=r)), cells=3 + bits(q) + bits(r))")]),
 ("other*", "a last call of another definition is counted like a jump, but from the entry", [("jump = last and node[1] == d", "jump = last and (node[1] == d or len(self.calls) > 1)"),
    ("                self.args = got\n", "                self.args = got; self.target = node[1]\n"), ("            args = self.args\n", "            args = self.args; name = self.target\n")]),
 ("equal*", "equal values count once", [("            if v.cells and id(v) not in seen:", "            if v.cells and content(v) not in seen:"), ("seen.add(id(v)); cells", "seen.add(content(v)); cells"),
    ("\nclass Run:", "\ndef content(v): return (v.kind, v.n, v.tag, tuple(map(content, v.slots)))\n\nclass Run:")]),
 ("start*", "values of the start count too", [("v = V(\"nat\", n=e)\n", "v = V(\"nat\", n=e, cells=bits(e))\n"), ("V(\"tuple\", slots=tuple(map(self.start, e[1])))", "V(\"tuple\", slots=tuple(map(self.start, e[1])), cells=1 + len(e[1]))"),
    ("tag=(e[1], e[2], e[3]))", "tag=(e[1], e[2], e[3]), cells=2)")]),
 ("early*", "the fields of a tuple go before its check", [("        values, calls = self.alive()\n", "        cut = len(self.defs[d]['sites'][site][1]) if kind == 'tuple' else 0\n        spare = self.calls[-1][-cut:] if cut else []\n        if cut: del self.calls[-1][-cut:]\n        values, calls = self.alive()\n        if cut: self.calls[-1].extend(spare)\n")]),
 ("late2*", "what dies is still counted at the next check, not only at the next event", [("        values, calls = self.alive()\n",
    "        values, calls = self.alive()\n        if g > 0:\n            now = [v for places in self.calls for v in places]; keep = self.calls; self.calls = [now + getattr(self, 'before', [])]\n            values = self.alive()[0]; self.calls = keep; self.before = now\n")]),
]
def model(changes):
    text = src
    for old, new in changes:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    space = {"__name__": "planted"}; exec(compile(text, "alive.py", "exec"), space); return space["Run"]
def word(e): return "return" if "result" in e else "failure" if "failure" in e else e["stop"].get("axis") or "planned"

docs = []       # (id, family, document, [(L, asked, end, largest)])
for i in range(1, 6):
    for d, h in zip(json.loads((dot / f"DOCS-0{i}.json").read_text()), json.loads((dot / f"HAND-0{i}.json").read_text())):
        m = h["largest"]; q = h["requests"]
        docs.append((h["id"], f"F{h['family']:02}", d, [(10**4, q, h["at_limit_end"], m), (m, q, h["at_limit_end"], m), (m + 1, q, h["at_limit_end"], m), (m - 1, q[:h["first_max_check"]], "live", h["one_less_largest"])]))
for r in json.loads((here / "docs30.json").read_text(encoding="utf-8")):
    h, L = r["hand"], r["start"]["grant"]["L"]; q = h["requests"]; t = [(L, q, h["end"], h["largest"])]
    if "below" in h: t += [(10**4, q, h["end"], L), (L + 1, q, h["end"], L), (L - 1, q[:q.index(L) + 1], "live", h["below"])]
    docs.append((r["id"], r["id"], r["start"], t))

def answers(R, d, tries):
    for L, asked, end, largest in tries:
        c = copy.deepcopy(d); c["grant"]["L"] = L; z = R(c).run()
        yield ([e["values"] + e["calls"] + e["growth"] for e in z.events if e["check"]] == asked, (word(z.end), z.largest) == (end, largest))
def notices(R):
    full, short = set(), set()
    for name, fam, d, tries in docs:
        got = list(answers(R, d, tries))
        if not all(a and b for a, b in got): full.add(name)
        if not all(b for a, b in got): short.add(name)
    return full, short
clean = notices(model([])); assert clean == (set(), set()), clean
print("unchanged model:", len(docs), "documents,", sum(len(t) for *_, t in docs), "runs, no difference\n")
fam = {n: f for n, f, *_ in docs}; mine = [n for n, f, *_ in docs if f[0] != "F"]
vec = {n: [] for n in fam}
print(f"{'change':<10}{'of 150':>7}{'short':>6} {'families (sizes that notice)':<62}{'of 30':>6}  which")
for name, what, ch in P:
    full, short = notices(model(ch))
    for n in full: vec[n].append(name)
    per = {}
    for n in full:
        if n not in mine: per.setdefault(fam[n], []).append(int(n[-2:]))
    a = " ".join(f if len(v) == 10 else f"{f}({len(v)})" for f, v in sorted(per.items())) or "none"
    b = [n for n in mine if n in full]
    print(f"{name:<10}{sum(map(len, per.values())):>7}{len(short - set(mine)):>6} {a:<62}{len(b):>6}  {' '.join(b) or 'none'}")
print("\n* more than the twelve asked for")
old = [n for n in fam if n not in mine]
print("150 documents: different patterns of what they notice:", len({tuple(vec[n]) for n in old}), "; families with one pattern over all ten sizes:",
      sum(len({tuple(vec[n]) for n in old if fam[n] == f}) == 1 for f in {fam[n] for n in old}), "of 15")
print("30 documents: different patterns:", len({tuple(vec[n]) for n in mine}), "; that notice nothing:", [n for n in mine if not vec[n]])
def cover(names):
    left, out = {p[0] for p in P if any(p[0] in vec[n] for n in names)}, []
    while left:
        n = max(names, key=lambda n: len(left & set(vec[n]))); out.append(n); left -= set(vec[n])
    return out
print("a small set that notices whatever its list notices: from the 150", cover(old), "; from the 30", cover(mine), "; from all", cover(old + mine))
