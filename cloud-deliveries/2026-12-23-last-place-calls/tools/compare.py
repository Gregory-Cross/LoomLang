"""python3 compare.py FIRST LAST [--jobs N] [--observers both|ordinary|linked-exact] [--allow-64]: programs of draw.py, compiled and by the evaluator.

Environment as for lab.py (LOOM_REPO, LOOM_WORK, LOOM_EVALUATOR) and LOOM_CHECKS, the folder of lab.py. Prints one JSON line: `verdicts` counts
runs (a program has one per observer), `programs` the document's features as [programs that have it, sum], `runs` what the evaluator's records
show, `other` the runs with another verdict than equal. Exit 1 if there are any (--allow-64 accepts those that stop at 64 frames)."""
import argparse, collections, contextlib, json, os, shutil, sys, tempfile, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["LOOM_CHECKS"])
import draw, lab                                                                             # noqa: E402


@contextlib.contextmanager
def private():
    """A work folder of this run alone (removed at the end): no other run can delete or reuse its images. Workers are forked, so they see it."""
    old, lab.WORK = lab.WORK, None
    with tempfile.TemporaryDirectory(prefix="run-", dir=old) as at:
        lab.WORK = lab.Path(at)
        yield
    lab.WORK = old


def own():
    """One folder for each worker: two programs can have one text."""
    if lab.WORK.name != str(os.getpid()):
        lab.WORK = lab.WORK / str(os.getpid())
        lab.WORK.mkdir()


def refused(ref):
    return ref[0] == 2 or ref[1].startswith(b"{") and b'"kind":"pre-entry"' in ref[1]


def last_analyses(start):
    """The analyses in last place: (definition, site)."""
    out = set()
    for f, d in start["program"]["definitions"].items():
        work = [d["root"]] if "root" in d else [x["body"] for x in d["rules"]]
        while work:
            n = work.pop()
            s = d["sites"][n]
            if s[0] == "let":
                work.append(s[2])
            elif s[0] == "case_of":
                out.add((f, n))
                work += [b for _, b in s[3]] + [s[4]] * bool(s[4])
    return out


def moves(start, ref):
    """What ran, by the record: calls in last place inside the group, the longest row of them, waiting calls into the group, and where a bare
    none arrived that such a row handed back (the place of the first call that waits, or the result of the run)."""
    g, written, ends = draw.group(start), {(c["caller"], c["site"]): c for c in draw.calls(start)}, last_analyses(start)
    came, row, out = {}, {}, set()
    for x in map(json.loads, ref[1].splitlines()):
        at = (x.get("definition"), x.get("occurrence"))
        if x["kind"] == "private-event" and x["event"] == "call" and x["committed_prefix_after"] > x["committed_prefix_before"]:
            c, new = written[at], next(f["activation"] for f in x["fragments"] if f["phase"] == "Stage")
            passed = c["last"] and c["caller"] in g and c["target"] in g and c["caller"] != c["target"]
            came[new], row[new] = (x["activation"], c, passed), row.get(x["activation"], 0) + passed if c["last"] else 0
            out |= {"ran in last place"} if passed else {"ran waiting"} if c["target"] in g and not c["last"] else set()
        elif x.get("transition") == "analysis-select" and x["selection"]["kind"] == "Q-CaseNone" and at in ends:
            a, n = x["activation"], 0
            while a in came and came[a][1]["last"]:
                n += came[a][2]
                a = came[a][0]
            if n:
                out.add("bare none by last calls to " + (came[a][1]["path"][0] if a in came else "result"))
    most = max(row.values(), default=0)
    return sorted(out) + ["longest row " + next(k for k, v in (("0", 0), ("1-3", 3), ("4-12", 12), ("13-61", 61), ("62+", 10**9)) if most <= v)]


def note(start, ref):
    """How the run ended, by the last line, and `moves`."""
    d = json.loads(ref[1].rstrip(b"\n").rsplit(b"\n", 1)[-1])["projection"]
    end = "returned" if "result" in d else "scheduled stop" if "cause" in d.get("stop", {}) else "cut" if "stop" in d else "+".join(sorted(d))
    return [end] + ["bare none"] * (b'"Q-CaseNone"' in ref[1]) + moves(start, ref)


def difference(ref, got):
    a, b = ref[1].split(b"\n"), got[1].split(b"\n")
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    x, y = (a[i:] or [b""])[0], (b[i:] or [b""])[0]
    j = next((j for j, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
    cut = lambda s: s[max(0, j - 60):j + 60].decode(errors="replace")
    return dict(exits=[ref[0], got[0]], line=i, byte=j, evaluator=cut(x), compiled=cut(y), words=got[2][-200:].decode(errors="replace"), live=got[3])


def one(job):
    seed, observers = job
    own()
    d = draw.make(seed)
    data, saved = lab.raw(d), {}

    def keep(name):
        f = getattr(lab, "_" + name, None) or getattr(lab, name)
        setattr(lab, "_" + name, f)

        def g(*a, **k):
            saved.setdefault(name, []).append(f(*a, **k))
            return saved[name][-1]
        setattr(lab, name, g)
    for name in ("build", "run", "reference"):
        keep(name)
    try:
        verdicts = lab.judge(data, lab.text(data), observers)
    except Exception as e:                                               # the writer refuses the program
        verdicts = {o: "writer: %s: %s" % (type(e).__name__, str(e)[:200]) for o in observers}
        saved["reference"] = [lab._reference(data, o) if hasattr(lab, "_reference") else lab.reference(data, o) for o in observers]
    if saved.get("build") and saved["build"][0][0]:
        shutil.rmtree(saved["build"][0][0].parent, ignore_errors=True)
    refs = saved.get("reference", [])
    rows = []
    for i, (o, v) in enumerate(verdicts.items()):
        if i < len(refs) and refused(refs[i]):
            v = "refused" if v == "equal" or v.startswith("writer") else v
        rows.append((o, v, None if v in ("equal", "refused", "64 frames") or i >= len(saved.get("run", [])) else difference(refs[i], saved["run"][i])))
    return seed, draw.features(d), note(d, refs[0]) if refs and refs[0][0] == 0 and not refused(refs[0]) else ["none"], rows, len(refs[0][1]) if refs else 0


def main():
    a = argparse.ArgumentParser()
    a.add_argument("first", type=int); a.add_argument("last", type=int); a.add_argument("--jobs", type=int, default=2)
    a.add_argument("--observers", default="both", choices=("both",) + lab.OBSERVERS); a.add_argument("--allow-64", action="store_true")
    a = a.parse_args()
    observers = lab.OBSERVERS if a.observers == "both" else (a.observers,)
    t, verdicts, has, runs, other, size = time.monotonic(), collections.Counter(), {}, collections.Counter(), {}, 0
    with private(), lab.pool(a.jobs) as pool:
        for seed, features, how, rows, n in pool.map(one, [(s, observers) for s in range(a.first, a.last + 1)], chunksize=4):
            size += n
            runs.update(how)
            for k, v in features.items():
                h = has.setdefault(k, [0, 0]); h[0] += v > 0; h[1] += v
            for g in ("group", "arities"):
                runs["%s %d" % (g, features[g])] += 1
            for o, v, diff in rows:
                verdicts[v] += 1
                if v != "equal":
                    other.setdefault(v, []).append([seed, o] + ([diff] if diff else []))
    n, seconds = a.last - a.first + 1, time.monotonic() - t
    frames = other.get("64 frames", [])
    other["64 frames"] = sorted({x[0] for x in frames})
    print(json.dumps(dict(programs=n, seconds=round(seconds, 1), per_second=round(n / seconds, 2), megabytes=round(size / 1e6), verdicts=verdicts, features=has, runs=dict(sorted(runs.items())), other=other)))
    fine = {"equal"} | ({"64 frames"} if a.allow_64 else set())
    few = verdicts["refused"] < .02 * sum(verdicts.values())
    return int(n < 1 or not set(verdicts) <= fine | ({"refused"} if few else set()) or not verdicts["equal"])


if __name__ == "__main__":
    sys.exit(main())
