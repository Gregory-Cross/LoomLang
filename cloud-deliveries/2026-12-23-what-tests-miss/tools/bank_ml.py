"""Plants the drawn faults in the evaluator and asks the two sets.   python3 bank_ml.py FIRST LAST PART PARTS [CLASS ...] >> rows.jsonl
FIRST..LAST: places in the draw of each class. Edition 3's documents are also asked as they are, and again under the profile a4-pair."""
import json, sys
from pathlib import Path
import draw, lab
FILES = ["program.ml", "json_in.ml", "json.ml", "nat.ml", "core.ml", "arithmetic.ml", "driver.ml"]


def edition3(as4):
    """edition 3's documents, as they are or under the profile a4-pair, with what the evaluator without a fault says. Its own set holds the same answers (FREEZE.md, step 4)"""
    T = lab.TREE / "compiler/m2/editions/E3/tests/documents"
    turn = lambda b: b.replace(b'"a3a-pair"', b'"a4-pair"').replace(b'"a3b-pair"', b'"a4-pair"') if as4 else b
    return lab.laid("e3as4" if as4 else "e3", [(p.name, turn(p.read_bytes()), None) for p in sorted(T.iterdir())] if not (lab.WORK / ("laid-e3as4" if as4 else "laid-e3")).exists() else [])


def hit(at, r):
    """is the place reached by any run? A name or number beside it is wrapped so that it speaks. None if no such place compiles"""
    t = (lab.EV / r["file"]).read_text(encoding="utf-8"); m = draw.mask(t, "ocaml")
    import re
    near = sorted((q for q in re.finditer(r"(?<![\w.'~?])(?:[a-z_][\w']*|[0-9]+)(?![\w'.]| *(?:=|:))", m[max(0, r["start"] - 120):r["end"] + 120])), key=lambda q: abs(q.start() + max(0, r["start"] - 120) - r["start"]))
    for q in near[:10]:
        a = q.start() + max(0, r["start"] - 120); b = a + len(q.group())
        if q.group() in draw.KEY["ocaml"]: continue
        ev, _ = lab.build(at, [(r["file"], a, b, f'(prerr_string "\\001"; {q.group()})')])
        if ev: return ev, q.group()
    return None, None


def main():
    first, last, part, parts = map(int, sys.argv[1:5]); rows = []
    for c, r in draw.draw({f: (lab.EV / f).read_text(encoding="utf-8") for f in FILES}, "ocaml").items(): rows += [] if sys.argv[5:] and c not in sys.argv[5:] else [dict(x, n=i) for i, x in enumerate(r[first:last], first)]
    rows.sort(key=lambda r: (r["n"], r["cls"])); at = lab.WORK / f"ml{part}"
    for k, r in enumerate(rows):
        if k % parts != part: continue
        ev, why = lab.build(at, [(r["file"], r["start"], r["end"], r["new"])])
        if not ev: print(json.dumps(dict(r, out="doesn't compile")), flush=True); continue
        for tag, listed in (("e4", lab.e4()), ("e3", edition3(False)), ("e3as4", edition3(True))):
            n = lab.seen_by(ev, listed, enough=30 if tag == "e4" else 5); r[tag] = sorted(n); r[tag + "n"] = len(n)
        if not r["e4n"] and not r["e3as4n"]:
            sp, w = hit(at, r); r["probe"] = w; r["reached"] = None
            if sp: r["reached"] = {tag: sorted(lab.seen_by(sp, listed, enough=0)) for tag, listed in (("e4", lab.e4()), ("e3as4", edition3(True)))}
        print(json.dumps(r), flush=True)


if __name__ == "__main__": main()
