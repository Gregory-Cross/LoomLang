"""The repository's own planted controls (frozen/A1 CONTROLS.json) with and without the check: which rows end differently?

usage: python3 -B controls.py REPOSITORY TOOLS SHIM SCRATCH [repaired]     repaired: the check is off under the five plants
Each row with a plant is built in its mode and run with its observer. Where the row expects a mismatch, the repository's own
difference() and detector() of a1_compare.py judge the stream. A row whose detector raises no longer does its work."""
import collections, json, pathlib, sys
import widths as K
repo, tools, shim, scratch, *kind = sys.argv[1:]; ADDED = K.REPAIRED if kind else K.CHECK
T = K.tools(tools); C = T.Compiler(repo, shim, pathlib.Path(scratch) / "controls")
import a1_compare as A, a1_emit as E
frozen = pathlib.Path(repo) / "compiler/m2/frozen/A1"
rows = [(f.parent, r) for f in sorted(frozen.rglob("CONTROLS.json")) for r in json.loads(f.read_bytes())["rows"]]
def judge(row, folder, raw, out):
    if not row["comparison"].startswith("required mismatch"): return "-"
    ref = (folder / row["stream"]["path"]).read_bytes()
    try: A.detector(E.arm(row), out, ref, A.difference(row, ref, raw)); return "detected as planned"
    except Exception as e: return "NOT as planned: " + (str(e) or type(e).__name__)
count, failed = collections.Counter(), collections.Counter()
for folder, row in rows:
    plant = E.arm(row)
    if plant is None: continue
    raw = (folder / row["source"]["path"]).read_bytes(); mode = row.get("build_mode") or "development"
    key = "%s %s %s %s" % (row["control"], row["start"], row["observer"], mode)
    got = []
    for edits in ((), (ADDED,)):
        try: got.append(T.run(K.build(C, raw, mode, edits, plant), C.wire(raw, row["observer"])))
        except Exception as e: failed[str(e).strip().splitlines()[-1][:90]] += 1; break
    if len(got) < 2: continue
    a, b = got; ja, jb = judge(row, folder, raw, a[1]), judge(row, folder, raw, b[1])
    count["changed" if a != b else "same", ja, jb] += 1
    if a != b: print("CHANGED", key, "| exit %s -> %s | records %d -> %d | stderr %r | %s -> %s | live %s -> %s, held at close %s" % (
        a[0], b[0], a[1].count(b"\n"), b[1].count(b"\n"), b[2].strip(), ja, jb, a[3].get("status"), b[3].get("status"), b[3].get("held_before_close")))
for k, n in count.items(): print(n, k)
print("not run:", dict(failed))
