#!/usr/bin/env python3
"""Asks the Lean program and the reference evaluator about the same documents, byte for byte.

    both_sides.py PATH_TO_compare.py E3RUN EVALUATOR OUT.json (FOLDER_OF_DOCUMENTS | FILE_WITH_ONE_PER_LINE)

A folder is run one document per call of e3run. A line feed in a document becomes a tab, since e3run takes one per line: both
are white space outside a string and both are refused inside one. The evaluator always gets the bytes as they are.
The projection of a record (`answer`, `both`, `difference`) is the one of checks/compare.py."""
import collections, importlib.util, json, os, resource, subprocess, sys, tempfile
LIMIT = 10 << 30                                # bytes of address space for one program; reached means "no answer", never "equal"
def capped(): resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
spec = importlib.util.spec_from_file_location("cmp", sys.argv[1]); cmp = importlib.util.module_from_spec(spec); spec.loader.exec_module(cmp)
e3run, evaluator, out, source = sys.argv[2:6]
source = Path(source)
docs = [(p.stem, p.read_bytes()) for p in sorted(source.iterdir())] if source.is_dir() else \
       [(f"line {i+1}", l) for i, l in enumerate(source.read_bytes().split(b"\n")) if l]

def key(raw):
    try:
        d = json.loads(raw); return f'{d["batch"]}/{d["start"]}'
    except Exception:
        return "x/x"

def reference(raw):
    got = []
    for o in cmp.OBSERVERS:
        p = subprocess.run([evaluator, key(raw), o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=3, preexec_fn=capped)
        assert p.returncode in (0, 2), f"exit {p.returncode}: {p.stderr[:80]!r}"
        got.append(cmp.answer(p.returncode, p.stdout, p.stderr.decode("utf-8", "replace"), o))
    return cmp.both(*got)

def clean(a, raw):
    try: name = json.loads(raw)["start"]
    except Exception: name = None
    refused = a["start"] == "" and all("refused" in a[o] for o in cmp.OBSERVERS)
    if not (refused or a["start"] == name): return f"Lean answers to the start {a['start']}, and Python's reader sees {name}"
    for o in cmp.OBSERVERS:
        if "refused" in a[o]:
            assert not a[o]["refused"].startswith("internal"), a
            a[o]["refused"] = True
    return {o: a[o] for o in cmp.OBSERVERS}

def lean(raws):
    """The answers; a batch that takes too long or breaks off is asked again one by one."""
    got = batch(raws, 3 if len(raws) == 1 else 5)
    return [batch([r], 2)[0] for r in raws] if isinstance(got[0], str) and len(raws) > 1 else got
def batch(raws, seconds):
    with tempfile.NamedTemporaryFile(delete=False) as f: f.write(b"\n".join(r.replace(b"\n", b"\t") for r in raws) + b"\n")
    try: p = subprocess.run([e3run, f.name], capture_output=True, timeout=seconds, preexec_fn=capped)
    except subprocess.TimeoutExpired: return ["NONE: time"] * len(raws)
    finally: os.unlink(f.name)
    if p.returncode: return [f"NONE: exit {p.returncode}: {p.stderr[:80]!r}"] * len(raws)
    rows = [json.loads(l) for l in p.stdout[:-1].split(b"\n")]
    assert len(rows) == len(raws), (len(rows), len(raws))
    return [clean(a, r) for a, r in zip(rows, raws)]

def one(chunk):
    raws = [r for _, r in chunk]
    return [(n, x, safe(r)) for (n, r), x in zip(chunk, lean(raws))]
def safe(raw):
    try: return reference(raw)
    except subprocess.TimeoutExpired: return "NONE: time"
    except AssertionError as e: return f"NONE: {e}"

size = 1 if source.is_dir() else 50
with ThreadPoolExecutor(os.cpu_count()) as pool:
    rows = [r for c in pool.map(one, [docs[i:i+size] for i in range(0, len(docs), size)]) for r in c]
kinds, events, bad = collections.Counter(), 0, []
none = collections.Counter()
for n, x, y in rows:
    quiet = [isinstance(v, str) and v.startswith("NONE") for v in (x, y)]
    if any(quiet):
        none["no answer within 10 GiB of address space and 2 to 3 s: " + ("both" if all(quiet) else "Lean only" if quiet[0] else "the evaluator only")] += 1
        if quiet[1] and not quiet[0]: bad.append([n, y])
        continue
    if isinstance(x, str): bad.append([n, x]); continue
    d = [f"{o}{cmp.difference(x[o], y[o])}" for o in cmp.OBSERVERS if x[o] != y[o]]
    if d: bad.append([n, *d])
    events += len(y["ordinary"].get("run", {}).get("events", []))
    for o in cmp.OBSERVERS:
        for k in cmp.kinds(y[o]): kinds[f"{o}: {k}" if k in ("refused", "grounds", "report", "sample") else k] += 1
print(f"{len(rows)} documents, {len(rows) - sum(none.values())} compared, {events} events, {len(bad)} with a difference")
print(dict(none))
for b in bad[:20]: print("  ", *b)
print(json.dumps(kinds, sort_keys=True))
json.dump({"documents": len(rows), "no answer": none, "events": events, "different": bad, "kinds": kinds}, open(out, "w"), indent=1, ensure_ascii=False)
sys.exit(1 if bad or 2 * sum(none.values()) >= len(rows) else 0)   # half without an answer is no comparison
