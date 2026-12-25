"""same_text.py once|note OLD_TREE NEW_TREE NEW_FOLDER [--gcc PATH] [-I FOLDER]     hold the build slot; under a minute
older.py of last-form with a4-pair added. Which compiled programs change? For each profile the first start that OLD_TREE keeps and can compile (for a4-pair the first of edition 4's
set), its image's units from each of the two trees in both build modes, as the compiler's assembly text, held against each other.
once: exit 0 if just the profiles of editions 3 and 4 differ. note: exit 0 if none differs.
Behind the list: it refuses two trees that don't stand before and after the change (the same tree twice was "as expected"), and names each profile that no start could be made for."""
import argparse, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
CHANGED = {"once": {"a3a-pair", "a3b-pair", "a4-pair"}, "note": set()}

def walk(x):
    if isinstance(x, dict):
        if "program" in x and isinstance(x.get("context"), dict): yield x
        else:
            for y in x.values(): yield from walk(y)
    elif isinstance(x, list):
        for y in x: yield from walk(y)

def units(tree, starts, out):      # in a process of its own, so each tree has its own modules
    sys.set_int_max_str_digits(0); m2 = Path(tree) / "compiler/m2"; sys.dont_write_bytecode = True; sys.path[:0] = [str(m2 / "machine"), str(m2)]
    import a1_bundle
    found = json.loads(Path(starts).read_text(encoding="utf-8")) if Path(starts).exists() else {}; made = {}
    def bundle(d): return {m: {n: b.decode("utf-8") for n, b in a1_bundle.bundle((json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n").encode(), m, None, 160 if m == "development" else 0)[0].items()} for m in ("production", "development")}
    first = [(m2 / "editions/E4/tests/starts.jsonl").read_bytes().split(b"\n")[0]]
    seen = set()
    if found: made = {p: bundle(d) for p, d in found.items()}
    else:
        for f in sorted((m2 / "frozen").rglob("*.json")) + sorted((m2 / "editions").rglob("*.json")):
            if f.stat().st_size > 200000: continue
            try: docs = list(walk(json.loads(f.read_text(encoding="utf-8"))))
            except (ValueError, RecursionError): continue
            for d in docs:
                p = d["context"].get("descriptors", {}).get("profile") if isinstance(d["context"].get("descriptors"), dict) else None
                if not p or p in made: continue
                seen.add(str(p))
                try: made[p] = bundle(d); found[p] = d
                except Exception: pass
        for line in first: found["a4-pair"] = json.loads(line); made["a4-pair"] = bundle(found["a4-pair"])
        if seen - made.keys(): print("no start that compiles, so nothing is said about:", ", ".join(sorted(seen - made.keys())), flush=True)
        Path(starts).write_text(json.dumps(found), encoding="utf-8")
    Path(out).write_text(json.dumps(made), encoding="utf-8")

def main():
    if sys.argv[1:2] == ["units"]: return units(*sys.argv[2:])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("what", choices=sorted(CHANGED)); p.add_argument("old"); p.add_argument("new"); p.add_argument("folder", type=Path); p.add_argument("--gcc"); p.add_argument("-I", dest="more", action="append", default=[]); a = p.parse_args()
    runtime = [Path(t) / "compiler/m2/runtime" for t in (a.old, a.new)]; has = [(t / "a1_note.h").exists() if a.what == "note" else "define ONCE" in (t / "a1_records.c").read_text(encoding="utf-8") for t in runtime]
    if has != [False, True]: sys.exit("NOT COMPARED: OLD_TREE must stand before the change and NEW_TREE behind it")
    a.folder.mkdir()
    gcc = a.gcc or re.search(r"Path\(r'([^']*gcc\.exe)'\)", (Path(a.new) / "compiler/m2/development/c_forms.py").read_text(encoding="utf-8"))[1]
    for k, t in (("old", a.old), ("new", a.new)): subprocess.run([sys.executable, "-B", __file__, "units", t, str(a.folder / "starts.json"), str(a.folder / (k + ".json"))], check=True)
    old, new = (json.loads((a.folder / (k + ".json")).read_text(encoding="utf-8")) for k in ("old", "new")); jobs = [(p, m, k, s) for p in old for m in old[p] for k, s in (("old", old), ("new", new))]
    def one(j):
        p, m, k, s = j; at = a.folder / f"{p}-{m}-{k}"; at.mkdir(); out = {}
        for n, text in s[p][m].items(): (at / n).write_text(text, encoding="utf-8", newline="")
        for n in s[p][m]:
            if n.endswith(".c"):
                q = subprocess.run([gcc, "-std=c11", "-O0", *(x for i in a.more for x in ("-I", str(Path(i).resolve()))), "-S", n, "-o", n + ".s"], cwd=at, capture_output=True, text=True)
                if q.returncode: sys.exit(f"{p} {m} {k} {n}: {q.stderr[:500]}")
                out[n] = (at / (n + ".s")).read_text(encoding="utf-8")
        return (p, m, k), out
    with ThreadPoolExecutor(3) as ex: made = dict(ex.map(one, jobs))
    bad = 0
    for p in sorted(old):
        d = sorted({n for m in old[p] for n in {*made[p, m, "old"], *made[p, m, "new"]} if made[p, m, "old"].get(n) != made[p, m, "new"].get(n)}); three = p in CHANGED[a.what]; bad += bool(d) != three
        print(p, "the same" if not d else "differs in " + ", ".join(d), "" if bool(d) == three else "  <-- NOT AS EXPECTED")
    whole = not bad and CHANGED["once"] <= set(old); print("as expected" if whole else "NOT AS EXPECTED", f"{len(old)} profiles, both modes"); return int(not whole)
if __name__ == "__main__": sys.exit(main())
