"""The gate's modules on many starts of a4-pair, with the compiler's own record and the evaluator's own word.
TREE=.. EV=.. python3 -B gate.py own|79|dot29|swapped [FILE] [FAULT]
  own      the 87 kept starts                    580      the evaluator's session (FILE)
  dot29    2,000 starts (FILE)                   swapped  every stored start of a3b-pair with the profile's name exchanged
For each start and observer: the build's record and the writer's offer go through p2_gate.release, with a row made here (the table is missing).
Asked: Match and Enter where the evaluator enters; the evaluator's own line where it reports; no release where it refuses."""
import base64, collections, json, lzma, sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import feed
sys.path.insert(0, str(feed.M2 / "integration"))
import calls, p2_gate, p2_receive_e3 as e3
from p2_receive import Enter, Report, Several
IMAGE = b"image"
sha = lambda b: sha256(b).hexdigest()


def asked(raw, observer):
    """What the gate gets for this start, or the compiler's words"""
    kept = []
    try:
        meta = feed.a1_emit.emit(raw, "production", None, kept.append)[1]
        wire = feed.a1_emit.prepare(raw, observer)[1]
    except (ValueError, KeyError) as why:
        return str(why)
    row = dict(suite="E4-A4", fixture_key="k", variant="v", observer=observer, build_mode="production", profile="a4-pair", source=dict(bytes=len(raw), sha256=sha(raw)),
               emitted_offer=dict(bytes=len(wire), sha256=sha(wire)), only_reports=meta["export"] == p2_gate.NO_RECORD)
    return dict(wire=wire, row=row, start=raw, frame=wire, record=kept[0] if kept else None, manifest=dict(meta, source=sha(raw), profile="a4-pair", mode="production", plant=None),
                approved=sha(IMAGE), image=IMAGE)


def look(raw):
    out = []
    for o in feed.OBSERVERS:
        code, left, err = feed.evaluated(raw, o, 10)
        name = json.loads(raw)["start"]
        first = json.loads(left[:left.index(b"\n")]) if left else {}
        want = "refusal" if code == 2 and not b"pre-entry faults" in err else "several" if code == 2 else "report" if first.get("kind") == "pre-entry" else "enter"
        given = asked(raw, o)
        if type(given) is str:
            out.append((want, "compiler: " + given[:70], name, o)); continue
        answer = p2_gate.release(**given)
        if type(answer) is p2_gate.Release:
            a = answer.answer
            good = type(a) is Enter and want == "enter" or type(a) is Report and want == "report" and a.line == left or type(a) is Several and want == "several" and b"%d pre-entry faults" % a.count in err
            out.append((want, "released" if good else f"WRONG {a}"[:200], name, o))
        else:
            detail = "" if answer.detail is None else type(answer.detail).__name__ + " " + str(getattr(answer.detail, "failures", getattr(answer.detail, "reason", "")))
            out.append((want, f"withheld: {answer.part}: {answer.reason} {detail}"[:170], name, o))
    return out


if __name__ == "__main__":
    which = sys.argv[1]
    if which == "own":
        jobs = [feed.a1_emit.written(r["start"]) for r in json.loads((feed.M2 / "development/a4_compared.json").read_bytes())]
    elif which == "580":
        jobs = [x + b"\n" for x in Path(sys.argv[2]).read_bytes().splitlines()]
    elif which == "dot29":
        jobs = [feed.a1_emit.written(d) for d in json.loads(lzma.decompress(base64.b64decode(Path(sys.argv[2]).read_bytes())))["starts"]]
    else:
        jobs = [r.replace(b'"profile":"a3b-pair"', b'"profile":"a4-pair"') for r in feed.starts_of(feed.TREE, {"a3b-pair"})]
    count, first = collections.Counter(), {}
    with ProcessPoolExecutor(2) as ex:
        for rows in ex.map(look, jobs, chunksize=8):
            for want, said, name, o in rows:
                count[want, said] += 1; first.setdefault((want, said), (name, o))
    print(which, len(jobs), "starts,", sum(count.values()), "runs. The evaluator's word, then the gate's")
    for k, n in sorted(count.items()):
        print(f"{n:6} {k[0]:8} {k[1]}   first: {first[k]}")
