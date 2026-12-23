"""Plants each fault alone, builds, and runs the author's set (names: decided).
  python3 -B plant40.py FAULTS.jsonl RESULTS.jsonl SCRATCH SETFOLDER EVALUATOR_SOURCES COMPILER_TREE OWNBUILD.sh [ID...]
EVALUATOR_SOURCES has the decided edits applied. The controls (nothing planted) run first and must give exit 0 and exit 3 with 0 failed."""
import collections, json, os, re, shutil, subprocess, sys
from pathlib import Path
faults, results, scratch, suite, sources, tree, ownbuild, *ids = sys.argv[1:]
scratch, order = Path(scratch), [json.loads(l)["name"] for l in open(Path(suite) / "expected.jsonl", encoding="utf-8")]

def run(kind, program):
    digest = subprocess.run([sys.executable, "-B", suite + "/run.py", "digest", str(program)], capture_output=True, text=True).stdout.strip()
    p = subprocess.run([sys.executable, "-B", suite + "/run.py", kind, str(program), digest, "decided"], capture_output=True, text=True, timeout=900)
    failed = collections.OrderedDict()
    lines = p.stdout.split("\n")
    for i, l in enumerate(lines):
        m = re.match(r"FAILED (.+), (\S+)$", l)
        if m:
            failed.setdefault(m[1], []).append(m[2] + ": " + lines[i + 1].strip()[:240])
    tail = [l for l in lines if " documents in the set, " in l]
    return p.returncode, failed, tail[0] if tail else (p.stdout + p.stderr)[-600:]

def edited(path, old, new):
    text = path.read_text(encoding="utf-8", newline="")
    assert text.count(old) == 1, (path, text.count(old))
    path.write_text(text.replace(old, new), encoding="utf-8", newline="")

def plant(x):
    folder = scratch / (x["id"] if x else "control")
    shutil.rmtree(folder, ignore_errors=True)
    if x["side"] == "evaluator":
        shutil.copytree(sources, folder)
        if x.get("old"): edited(folder / x["file"], x["old"], x["new"])
        (folder / "ref").unlink(missing_ok=True)
        b = subprocess.run(["bash", ownbuild, str(folder)], capture_output=True, text=True)
        return folder / "ref", None if (folder / "ref").exists() else (b.stdout + b.stderr)[-500:]
    shutil.copytree(tree, folder)
    if x.get("old"): edited(folder / "compiler/m2" / x["file"], x["old"], x["new"])
    return folder, None

if __name__ == "__main__":
    out = open(results, "a", encoding="utf-8", newline="\n")
    todo = [dict(id="control-evaluator", side="evaluator"), dict(id="control-compiled", side="compiled")] + [json.loads(l) for l in open(faults, encoding="utf-8")]
    for x in todo:
        if ids and x["id"] not in ids: continue
        program, broken = plant(x)
        if broken:
            row = dict(id=x["id"], built=False, why=broken)
        else:
            code, failed, tail = run(x["side"], program)
            first = next(iter(failed), None)
            row = dict(id=x["id"], built=True, exit=code, seen=code == 1, documents=len(failed), not_compiled=sum("compile" in w[0] for w in failed.values()),
                       first=first, how=failed[first][0] if first else None, names=list(failed)[:12], tail=tail)
        out.write(json.dumps(row, ensure_ascii=False) + "\n"); out.flush()
        print(row["id"], row.get("exit"), row.get("documents"), row.get("first"), (row.get("how") or row.get("why") or "")[:150], flush=True)
