"""text.py OLD NEW : the C text of every start of a program in OLD, written by the compiler of OLD and by that of NEW.
A program without a call in last place between two definitions, other than from the entry as the run's root, must have the same bytes, and the same
manifest. The others must differ. Such calls are found here from the documents, by this file's own walk. One JSON line; exit 1 if a rule is broken."""
import collections, glob, json, os, subprocess, sys
from pathlib import Path

WRITE = """import sys, json, hashlib
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1] + "/compiler/m2/machine")
import a1_emit
for line in sys.stdin:
    raw = open(line.strip(), "rb").read()
    try:
        text, meta = a1_emit.emit(raw, "production")
        meta.pop("generated")
        print(json.dumps([hashlib.sha256(text).hexdigest(), hashlib.sha256(json.dumps(meta, sort_keys=True, default=str).encode()).hexdigest(), len(text)]))
    except Exception as e:
        print(json.dumps(["refused", str(e), 0]))
"""


def last(d, i):
    """The sites whose value is that of site i, down to calls."""
    s = d["sites"][i]
    if s[0] == "let":
        return last(d, s[2])
    if s[0] == "case_of":
        return [x for b in [b for _, b in s[3]] + [s[4]] * (s[4] is not None) for x in last(d, b)]
    return [s] if s[0] == "call" else []


def hands(p):
    """Does a definition, printed as an ordinary one, end with a call of another?"""
    ds, entry = p["definitions"], p["entry"]
    roots = lambda d: [d["root"]] if "root" in d else [r["body"] for r in d["rules"]]
    ends = {f: [s for r in roots(d) for s in last(d, r)] for f, d in ds.items()}
    called = any(s[0] == "call" and s[1] == entry and not (f == entry and any(s is x for x in ends[f])) for f, d in ds.items() for s in d["sites"].values())
    return any(s[1] != f for f, e in ends.items() if f != entry or called for s in e)


def starts(repo):
    seen = {}
    for name in sorted(glob.glob(repo + "/**/*.json", recursive=True)):
        try:
            d = json.loads(Path(name).read_bytes())
            if isinstance(d, dict) and {"program", "context", "grant"} <= d.keys() and isinstance(d["program"].get("definitions"), dict):
                seen.setdefault(Path(name).read_bytes(), name)
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            pass
    return list(seen.values())


def main(old, new):
    names = starts(old)
    both = [subprocess.Popen([sys.executable, "-c", WRITE, t], stdin=-1, stdout=-1, text=True) for t in (old, new)]
    import threading
    out = [None, None]
    work = [threading.Thread(target=lambda k: out.__setitem__(k, both[k].communicate("\n".join(names))[0].splitlines()), args=(k,)) for k in (0, 1)]
    for w in work: w.start()
    for w in work: w.join()
    count, wrong, size = collections.Counter(), [], [0, 0]
    for name, a, b in zip(names, *out, strict=True):
        a, b = json.loads(a), json.loads(b)
        d = json.loads(Path(name).read_bytes())
        try:
            profile = d["context"]["descriptors"]["profile"]
            due = profile in ("a3a-pair", "a3b-pair", "a4-pair") and hands(d["program"])
        except Exception:
            due = False
        if a[0] == "refused" or b[0] == "refused":
            kind, good = "refused alike", a == b
        elif due:
            kind, good = "with such a call, another text", a[0] != b[0]
            size[0] += a[2]; size[1] += b[2]
        else:
            kind, good = "without one, the same text and manifest", a == b
        count[kind if good else "WRONG"] += 1
        if not good: wrong.append(os.path.relpath(name, old))
    print(json.dumps(dict(starts=len(names), **count, bytes_with_such_calls=size, wrong=wrong[:20])))
    return bool(wrong)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
