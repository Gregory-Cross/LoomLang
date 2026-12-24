"""What is alive at the peak of shelf programs, by dot's model alive.py (unchanged) under the draft's rules.

usage: python3 shelf.py MODELS SHELF      SHELF is the folder examples/ of the base with the eight patches
"""
import copy, json, pathlib, runpy, sys
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import alive
shelf = pathlib.Path(sys.argv[2]); tool = runpy.run_path(str(shelf / "run.py"))
cat = json.loads((shelf / "catalogue.json").read_text(encoding="utf-8"))

class Look(alive.Run):
    def event(self, d, site, kind, w, c, g=None, both=False):
        before = self.largest
        try: super().event(d, site, kind, w, c, g, both)
        finally:
            if self.largest > before:
                e = self.events[-1]
                seen, todo = {}, [v for p in self.calls for v in p]
                while todo:
                    v = todo.pop()
                    if v.cells and id(v) not in seen: seen[id(v)] = v; todo.extend(v.slots)
                kinds = {}
                for v in seen.values(): kinds.setdefault(v.kind, []).append(v.cells)
                self.peak = dict(at=e["site"], visit=e["visit"], event=kind, sum=[e["values"], e["calls"], e["growth"]],
                    open_calls=len(self.calls), places=[len(p) for p in self.calls[:-1]][:12], values={k: (len(x), sum(x)) for k, x in kinds.items()})
def start(folder, data):
    row = next(r for r in cat["programs"] if r.get("folder", r.get("id")) == folder) if "programs" in cat else None
    return row
def look(folder, data):
    t = json.loads((shelf / folder / "program.json").read_text(encoding="utf-8"))
    kind = KIND[folder]; prof = "a4-pair" if folder[:2] == "15" else "a3b-pair"
    doc = tool["make_start"](t, kind, dict(data=data, grant=dict(W=9_999_999, C=9_999_999)), prof)[0]
    r = Look(doc, None, 10**12, 10**12).run()
    return r
KIND = {}
def kinds(o):
    if isinstance(o, dict):
        if "kind" in o or "adapter" in o:
            KIND[o.get("path") or o.get("folder") or o.get("id") or o.get("name")] = o.get("kind") or o.get("adapter")
        for k, v in o.items():
            if isinstance(v, dict) and ("kind" in v or "adapter" in v): KIND[k] = v.get("kind") or v.get("adapter")
            kinds(v)
    elif isinstance(o, list):
        for v in o: kinds(v)
kinds(cat)
if __name__ == "__main__":
    def show(folder, name, data):
        r = look(folder, data)
        print(f"{folder:<27}{name:<18} largest {r.largest:>6}  construction {r.paid[1]:>7}  {json.dumps(r.peak)}")
    for f in sorted(p.name for p in shelf.iterdir() if (p / "program.json").exists()):
        for i in (1, 2):
            show(f, f"input-{i}", json.loads((shelf / f / f"input-{i}.json").read_text(encoding="utf-8"))["data"])
    print()
    for n in (3, 6, 12): show("03-recursive-sum", f"n={n}", n)
    for xs in ([3, 3, 3], [3] * 6, [3] * 12): show("04-tuple-sum", f"{len(xs)} threes", xs)
    for n in (3, 6, 12, 96): show("15-divisible-by-three", f"{n} digits", [1, 0, 1] * (n // 3))
