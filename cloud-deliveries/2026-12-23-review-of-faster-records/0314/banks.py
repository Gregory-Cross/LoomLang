"""The banks of documents, and healthy or planted runs of them. S = folder with the fetched parts (see REVIEW.md, commands)."""
import collections, hashlib, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]; S = Path(sys.argv[1]); REF = sys.argv[2]
sys.path[:0] = [str(HERE.parent / "shared"), str(HERE)]
import build, ref
from own_faults import OWN
OBS = ("ordinary", "linked-exact")
def folder(p): return {f.stem: f.read_bytes() for f in sorted(Path(p).glob("*.json"))}
def author():
    d = next((S / "dot-deliveries").iterdir()); return d, {x["id"]: x for x in json.loads((d / "FAULTS.json").read_text())}, json.loads((d / "CHOSEN.json").read_text())["selected"]
def banks():
    e3 = REPO / "compiler/m2/editions/E3"; b = {"T1": {}}
    for part in ("mixed", "derived", "gaps", "prices"): b["T1"].update({part + "/" + n: t for n, t in folder(e3 / part).items()})
    b["T3a"] = folder(S / "d304/chosen-starts"); b["T3b"] = folder(S / "d132/set"); b["T3c"] = folder(S / "d132/more")
    d, _, chosen = author(); k = folder(d / "selected-starts"); b["A17"] = {n: k[n] for n in chosen}
    return b
def planted(unit, line, old, new):
    """One edit for Shop.units. line: number in the repository's file, or None if old occurs once there."""
    t = (REPO / "compiler/m2/runtime" / unit).read_text(encoding="utf-8")
    if line is None: assert t.count(old) == 1, (unit, old, t.count(old)); u = t.replace(old, new)
    else:
        l = t.split("\n"); assert old in l[line - 1], (unit, line, old); u = None
        l[line - 1] = new; u = "\n".join(l)
    assert u != t; return unit, t, u
UNITS = {}
class Bench:
    """One planted writer. Documents whose images are equal (they differ in the grant, the schedule or the selection) share one program."""
    def __init__(self, name): self.shop, self.made = build.Shop(S / "b" / name), {}
    def program(self, raw, edit=None, tag="h"):
        """The program of a document; None if the emitter refuses it, False if this image doesn't hold the edited text."""
        if raw not in UNITS:
            try: UNITS[raw] = self.shop.units(raw)
            except (ValueError, KeyError, TypeError): UNITS[raw] = None
        u = UNITS[raw]
        if u is None: return None
        if edit:
            n = "m1_records.c" if edit[0] == "a1_records.c" else edit[0]
            if n not in u or edit[1].encode() not in u[n]: return False
            u = dict(u); u[n] = u[n].replace(edit[1].encode(), edit[2].encode())
        k = tag + "-" + hashlib.sha256(b"".join(n.encode() + b for n, b in sorted(u.items()))).hexdigest()[:20]
        if k not in self.made: self.made[k] = self.shop.link(u, k)
        return self.made[k]
    def clear(self): [p.unlink() for p in self.made.values()]; self.made = {}
def run(p, raw, o): return build.child(p, build.wire(raw, o))[:3]
def unique(b):
    """One entry for equal bytes: bank -> {sha: (first name, bytes)}"""
    out = {}
    for n, t in b.items(): out.setdefault(hashlib.sha256(t).hexdigest(), (n, t))
    return out
