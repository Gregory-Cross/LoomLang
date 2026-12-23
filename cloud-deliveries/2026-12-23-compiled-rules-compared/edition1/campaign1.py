"""Edition 1: do compiled programs refuse exactly the documents that the evaluator refuses?
  python3 campaign1.py OUT.jsonl [faults=1000] [healthy=100]     every document, one line of result each; it goes on where OUT stops
  python3 campaign1.py --table OUT.jsonl                          one line per fault kind
Needs LOOM_WORK (see ../tools/rig.py); LOOM_M2 may name another copy of compiler/m2. Two processes.

Ways of one faulty document (evaluator: on the whole document, both observers):
  emitter   the compiler's own way: image(document) and prepare(document). ValueError = refused, another exception = "crash" (also no image).
  image     past prepare(): the offer is written by hand from the changed tree and goes to the image of the healthy document. If the fault is in the
            program and the emitter makes an image of it all the same, it goes to that image. Not done if only the profile label changed: an image
            has its profile in it."""
import collections, copy, hashlib, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import rig
import documents as D
EMIT, OBS = rig.a1_emit, rig.OBSERVERS


def faulty(name, k, tries):
    """The document of this kind made from healthy document k: (healthy, tree, bytes before, bytes after, cut)."""
    d = D.healthy(k); t = D.tree(d); needs, change = D.KINDS[name]
    more = change(t, d, random.Random("%s %d %d" % (name, k, tries)))
    before = after = b""; short = 0
    if type(more) is bytes:
        after = more
    elif more:
        before, short = (more[1], 0) if more[0] == "before" else (b"", more[1])
    return d, t, before, after, short


def frame(t, before, after, short):
    b = D.ser(t)
    return before + (b[:-short] if short else b) + after + b"\n"


def plan(faults, first=100):
    """(kind, healthy number, try) until there are enough. All documents differ from one another and from their healthy one."""
    names, out, seen = list(D.KINDS), [], set()
    fit = {n: [k for k in range(first) if D.fits(D.KINDS[n][0], D.healthy(k))] for n in names}
    for n in names:
        if len(fit[n]) < 8:
            fit[n] = [k for k in range(700) if D.fits(D.KINDS[n][0], D.healthy(k))]
    r, turn = random.Random("plan"), 0
    for n in names:
        r.shuffle(fit[n])
    while len(out) < faults:
        for n in names:
            if len(out) == faults:
                break
            k = fit[n][turn % len(fit[n])]
            b = frame(*faulty(n, k, turn)[1:])
            if b not in seen and b != rig.raw(D.healthy(k)):
                seen.add(b); out.append((n, k, turn))
        turn += 1
    return out


def key_of(t, d):
    """The purchase key that belongs to the document as it now is; a caller has no other."""
    def leaf(name):
        v = next((v for k, v in t if k == name), None)
        return v if type(v) is str else None
    key = leaf("fixture_key")
    if key is None:
        key = "%s/%s" % (leaf("batch"), leaf("start"))
    return key + ("/" + leaf("reading") if leaf("reading") is not None else "")


def evaluator(data, key, o):
    p = rig.subprocess.run([rig.EVALUATOR, key, o, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=60)
    return p.returncode, p.stdout, p.stderr


def attempt(f, *a):
    try:
        return f(*a), None
    except ValueError as why:
        return None, "refused: " + str(why)[:90]
    except Exception as why:
        return None, "crash: %s %s" % (type(why).__name__, str(why)[:80])


def one(item, edits=()):
    name, k, tries, modes = item
    d, t, before, after, short = faulty(name, k, tries) if name else (D.healthy(k), D.tree(D.healthy(k)), b"", b"", 0)
    data = frame(t, before, after, short)
    refs = {o: evaluator(data, key_of(t, d), o) for o in OBS}
    row = dict(kind=name, healthy=k, turn=tries, profile=d["context"]["descriptors"]["profile"], sha256=hashlib.sha256(data).hexdigest(), modes=list(modes),
               evaluator={o: [c, "report" if c == 0 and out.startswith(b'{"') and b'"pre-entry"' in out and out.count(b"\n") == 1 else "run" if c == 0 else err.decode(errors="replace")[:140]]
                          for o, (c, out, err) in refs.items()}, emitter=[], image=[], faults=[])
    same_program = D.at(t, ("program",)) == D.at(D.tree(d), ("program",)) if any(m[0] == "program" for m in t) else False
    profile = [v for m, c in t if m == "context" and isinstance(c, D.O) for n, x in c if n == "descriptors" and isinstance(x, D.O) for m2, v in x if m2 == "profile"]
    for mode in modes:
        made, no = attempt(rig.image, data, mode, edits)
        offers, nope = attempt(lambda: {o: EMIT.prepare(data, o)[1] for o in OBS})
        row["emitter"].append(no or nope or "made")
        if made and offers:
            for o in OBS:
                got = rig.run(made, offers[o])
                fault = rig.judge(refs[o], got)
                if fault:
                    row["faults"].append([mode, o, "emitter", fault])
        elif all(refs[o][0] == 0 for o in OBS):
            row["faults"].append([mode, "both", "emitter", "the evaluator gives an answer, the compiler: " + (no or nope)])
        elif any(refs[o][0] == 0 for o in OBS):  # an emitter cannot tell the observers apart
            row["faults"].append([mode, "one", "emitter", "the evaluator gives an answer for one observer, the compiler: " + (no or nope)])
        # past prepare()
        if same_program and profile == [d["context"]["descriptors"]["profile"]] * len(profile):
            program, whose = rig.image(rig.raw(d), mode, edits), d["program"]
        elif made and not offers:
            program, whose = made, json.loads(data)["program"]
        else:
            continue
        subject = EMIT.digest(EMIT.encode(whose))
        for o in OBS:
            got = rig.run(program, frame(D.offer_tree(t, subject, o), before, after, short))
            row["image"].append("refused" if got[0] == 2 and not got[1] else "exit %s, %d bytes" % (got[0], len(got[1])))
            fault = rig.judge(refs[o], got)
            if fault:
                row["faults"].append([mode, o, "image", fault])
    return row


def work(faults, healthy):
    dev = random.Random("development")
    items = [(None, k, 0, rig.MODES) for k in range(healthy)]
    todo = plan(faults)
    chosen = set(dev.sample(range(len(todo)), min(150, len(todo))))
    return items + [(n, k, i, rig.MODES if j in chosen else ("production",)) for j, (n, k, i) in enumerate(todo)]


def table(path):
    rows = [json.loads(x) for x in open(path)]
    groups = collections.defaultdict(list)
    for r in rows:
        groups[r["kind"] or "(healthy documents)"].append(r)
    print("kind | documents | evaluator refuses (either observer) | evaluator reports | evaluator runs for both | emitter refuses | emitter crashes | tried past prepare() | the image refuses there (either observer) | documents with a difference: compiler's own way / past prepare()")
    total = [0] * 10
    for n, g in groups.items():
        code = lambda r: [v[0] for v in r["evaluator"].values()]; said = lambda r: [v[1] for v in r["evaluator"].values()]
        c = [len(g), sum(2 in code(r) for r in g), sum(2 not in code(r) and "report" in said(r) for r in g), sum(said(r) == ["run", "run"] for r in g),
             sum(r["emitter"][0].startswith("refused") for r in g), sum(r["emitter"][0].startswith("crash") for r in g), sum(bool(r["image"]) for r in g), sum("refused" in r["image"] for r in g),
             sum(any(f[2] == "emitter" for f in r["faults"]) for r in g), sum(any(f[2] == "image" for f in r["faults"]) for r in g)]
        if n != "(healthy documents)":
            total = [a + b for a, b in zip(total, c)]
        print(n, "|", " | ".join(map(str, c[:8])), "| %d / %d" % tuple(c[8:]))
    print("all faulty documents |", " | ".join(map(str, total[:8])), "| %d / %d" % tuple(total[8:]))
    modes = collections.Counter(tuple(r["modes"]) for r in rows if r["kind"])
    print("modes of the faulty documents:", dict(modes))


if __name__ == "__main__":
    if sys.argv[1] == "--table":
        table(sys.argv[2]); sys.exit()
    out = Path(sys.argv[1]); faults, healthy = int((sys.argv[2:3] or [1000])[0]), int((sys.argv[3:4] or [100])[0])
    done = sum(1 for _ in open(out)) if out.exists() else 0
    items = work(faults, healthy)[done:]
    with rig.pool(2) as p, open(out, "a") as f:
        for r in p.map(one, items, chunksize=2):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
    print("done")
