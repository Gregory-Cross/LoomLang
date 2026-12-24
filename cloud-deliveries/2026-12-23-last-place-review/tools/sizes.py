"""sizes.py OLD NEW: the frame of every generated function under mingw's GCC at -O0, for every start document that the repository holds and that both trees
build (examples, both test sets if there, the development tables), before and after the patch. Not the pinned compiler."""
import collections, concurrent.futures as cf, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path
LIMIT = 4000


def documents(tree):
    seen = {}
    for p in sorted(tree.rglob("*.json*")):
        if ".git/" in str(p) or p.suffix not in (".json", ".jsonl"):
            continue
        try:
            text = p.read_text()
            rows = [json.loads(text)] if p.suffix == ".json" else [json.loads(x) for x in text.splitlines()]
        except (ValueError, UnicodeDecodeError, RecursionError):
            continue
        left = [(x, 0) for x in rows]
        while left:
            x, n = left.pop()
            if type(x) is dict:
                if {"program", "context", "pool", "grant"} <= x.keys():
                    key = json.dumps([x["program"], x["pool"], x.get("declarations")], sort_keys=True)
                    seen.setdefault(hashlib.sha256(key.encode()).hexdigest(), (str(p.relative_to(tree)), x))
                elif n < 6:
                    left += [(y, n + 1) for y in x.values()]
            elif type(x) is list and n < 6:
                left += [(y, n + 1) for y in x]
            elif type(x) is str and x.startswith("{") and '"program"' in x[:200000] and n < 6:
                try:
                    left.append((json.loads(x), n + 1))
                except ValueError:
                    pass
    return seen


def worker(tree):
    """Reads documents on standard input, one a line, and answers with the frames."""
    sys.path[:0] = [str(Path(tree) / "compiler/m2/machine")]
    import a1_bundle, a1_emit
    for line in sys.stdin:
        d = json.loads(line)
        try:
            units, _ = a1_bundle.bundle(a1_emit.encode(d), "production", None, 0)
            with tempfile.TemporaryDirectory(dir=os.environ["WORK"]) as t:
                for n, b in units.items():
                    if n.endswith(".h") or n == "program.c":
                        Path(t, n).write_bytes(b)
                subprocess.run(["x86_64-w64-mingw32-gcc", "-std=c11", "-O0", "-fno-inline", "-fno-lto", "-fstack-usage", "-S", "program.c"], cwd=t, check=True, capture_output=True)
                rows = [x.split("\t") for x in Path(t, "program.su").read_text().splitlines()]
            out = {r[0].split(":")[-1]: int(r[1]) for r in rows if re.fullmatch(r"root|definition_\d+|group_\d+", r[0].split(":")[-1])}
        except (Exception, SystemExit) as e:
            out = "%s: %s" % (type(e).__name__, str(e)[:100])
        print(json.dumps(out), flush=True)


def answers(tree, docs, jobs=4):
    parts = [docs[i::jobs] for i in range(jobs)]
    def part(p):
        r = subprocess.run([sys.executable, "-B", __file__, "--worker", tree], input="".join(json.dumps(d) + "\n" for d in p), capture_output=True, text=True)
        return [json.loads(x) for x in r.stdout.splitlines()]
    with cf.ThreadPoolExecutor(jobs) as pool:
        got = list(pool.map(part, parts))
    out = [None] * len(docs)
    for i, g in enumerate(got):
        out[i::jobs] = g
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        worker(sys.argv[2]); sys.exit()
    old, new = sys.argv[1:3]
    found = documents(Path(old))
    found = {k: v for k, v in found.items() if type(v[1]["context"]) is dict and type(v[1]["context"].get("descriptors")) is dict and v[1]["context"]["descriptors"].get("profile") in ("a3a-pair", "a3b-pair", "a4-pair")}
    names, docs = [v[0] for v in found.values()], [v[1] for v in found.values()]
    a, b = answers(old, docs), answers(new, docs)
    ok = [i for i in range(len(docs)) if type(a[i]) is dict and type(b[i]) is dict]
    most = sorted(max(a[i].values()) for i in ok)
    groups = [i for i in ok if any(f.startswith("group_") for f in b[i])]
    changed = [i for i in ok if {f: x for f, x in b[i].items() if not f.startswith("group_")} != a[i]]
    q = lambda p: most[min(len(most) - 1, int(p * len(most)))]
    top = sorted(((max(a[i].values()), names[i], docs[i]["start"]) for i in ok), reverse=True)[:8]
    print(json.dumps(dict(documents=len(docs), built_by_both=len(ok), not_built=dict(collections.Counter(x for x in a if type(x) is str).most_common(6)), largest_frame_of_a_program=dict(half=q(.5), nine_of_ten=q(.9), ninety_nine=q(.99), most=most[-1]), over_3000=sum(x >= 3000 for x in most), over_limit=sum(x >= LIMIT for x in most),
          with_a_group=len(groups), other_frames_differ=[[names[i], docs[i]["start"], a[i], b[i]] for i in changed][:8], widest=top, lost=[docs[i]["start"] for i in ok if max(a[i].values()) < LIMIT <= max(b[i].values())]), indent=1))
