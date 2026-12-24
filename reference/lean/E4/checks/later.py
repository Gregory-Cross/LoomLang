#!/usr/bin/env python3
"""Check 5: the later operations (and, or, xor, shl, shr, mul, divmod under the profile a4-pair) beside answers of an evaluator that has them.

    later.py [--evaluator PROGRAM] [--lean E4RUN]
    later.py --evaluator PROGRAM --write STARTS...    makes later.jsonl and later-expected.jsonl again

The last three documents are left shifts whose result is not written. later.jsonl has one start document per line, later-expected.jsonl the
answer to each, cut down as `compare.py` does it. The answers are those of the evaluator of edition 4, `reference/ocaml` with
division without restoring and the digits of products and quotients kept, its src/program.ml of SHA-256
9c6838848036f8c3aa758ccb81fe91880f999f15a1a1d07343b18733486a5b56, built by ../../E3/checks/build_reference.py. With --evaluator that program is asked again. --write keeps of the given documents
the first one of each kind of start and answer (give later.jsonl itself first, or its last three are lost).
later-digits.jsonl has for each document the ranges of digits read by each operation on two numbers.
Then three questions about the profiles, with documents made from the fixed files: the starts of edition 3 written for a3b-pair must
have the same answers under a4-pair; a program with a later operation must be refused under a3a-pair and a3b-pair; and one with an
unknown name is refused under a4-pair too. Exit 1 on any difference, or if a row or a kind of stop is missing."""
import argparse, collections, hashlib, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
import compare as C                        # the one of this folder

HERE = Path(__file__).resolve().parent
OPS = ["and", "or", "xor", "shl", "shr", "mul", "divmod"]
ROWS = [f"{o}.{k}" for o in OPS for k in ("natural", "wrong-kind") if o != "divmod"] + ["shl.zero", "divmod.zero", "divmod.short", "divmod.funded", "divmod.wrong-kind"]
SWEEPS = {"column", "dividend", "divisor", "compare", "remainder-emission", "amount", "copy"}
ABSENT = ["mod", "band", "AND", "div", ""]
NEED = ROWS + [f"{o} {k}" for o in OPS for k in
        ("cut work", "cut construction", "interruption before-quote", "interruption hold", "interruption commit")] + ["shl without a price"]


def lines(name):
    return [l for l in ((HERE if name.startswith("later") else C.E3) / name).read_text(encoding="utf-8").split("\n") if l]


def kinds(line, answer):
    """What a start and its answer show: rows, and the stops at a later operation."""
    run = answer["ordinary"].get("run")
    if not run:
        return set()
    found, end, sites = {e["row"] for e in run["events"]}, run["end"], json.loads(line)["program"]["definitions"]
    if "place" in end:
        d, o, _ = end["place"]
        site = sites[d]["sites"].get(o, [None])
        if site[0] == "prim" and site[1] in OPS:
            found.add(f"{site[1]} {end['kind']} " + (end["axis"] if end["kind"] == "cut" else end["after"]))
            if end["kind"] == "cut" and end["requested"][0] is None:
                found.add("shl without a price")
    return found


def ranges(records):
    """The digits read as a record shows them: place, size pass, emission, of each event that read some or says that it read none."""
    out = []
    short = lambda l: [[r["position"], r["first"], r["last"], r["sweep"]] for r in l]
    for e in records:
        if e["kind"] != "private-event" or e["event"] not in OPS + ["add", "sub", "compare"]:
            continue
        found = {f["phase"]: (f.get("order_witness") or f).get("digit_ranges") for f in e["fragments"] if f["phase"] in ("SizePass", "Stage")}
        found = [found.get(p) for p in ("SizePass", "Stage")]
        if found != [None, None]:
            out.append([C.place(e), *(l if l is None else short(l) for l in found)])
    return out


def reads(program, line):
    """The same, asked of the evaluator."""
    d, raw = json.loads(line), line.encode()
    p = subprocess.run([program, f'{d["batch"]}/{d["start"]}', "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    records = C.lines_of(p.stdout) if p.returncode == 0 else []
    return ranges(records) if records and records[-1]["kind"] != "pre-entry" else None


def profiles(program, evaluator):
    """The faults in what the three profiles let in."""
    as_ = lambda l, new: re.sub(r'("profile": ?")a[34][ab]?-pair"', lambda m: m[1] + new + '"', l)
    named = lambda l: any(s[0] == "prim" and s[1] in OPS for d in json.loads(l)["program"]["definitions"].values() for s in d["sites"].values())
    refused, cases = {o: {"refused": True} for o in C.OBSERVERS}, []
    for l, r in zip(lines("starts.jsonl"), map(json.loads, lines("expected.jsonl"))):
        if as_(l, "a3b-pair") == l and as_(l, "a4-pair") != l:
            cases.append(("of a3b-pair under a4-pair", as_(l, "a4-pair"), {o: r[o] for o in C.OBSERVERS}))
    for l in lines("later.jsonl"):
        if named(l):
            cases += [("with a later operation under an old profile", as_(l, p), refused) for p in ("a3a-pair", "a3b-pair")]
    first = lines("later.jsonl")[0]
    assert '"prim","shr"' in first
    cases += [("with an operation that isn't there", first.replace('"prim","shr"', f'"prim","{o}"'), refused) for o in ABSENT]
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "profiles"
        file.write_bytes(("\n".join(l for _, l, _ in cases) + "\n").encode("utf-8"))
        got = C.lean(program, file, [l for _, l, _ in cases], False)
    faults = [f"  a document {t}: {o}{C.difference(g[o], w[o])}" for (t, _, w), g in zip(cases, got) for o in C.OBSERVERS if g[o] != w[o]]
    if evaluator:
        asked = [c for c in cases if c[0] != "with an operation that isn't there"]
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            faults += [f"  a document {t}: the evaluator has another answer" for (t, _, w), g in zip(asked, pool.map(lambda c: C.ask(evaluator, c[1]), asked)) if g != w]
    count = collections.Counter(t for t, _, _ in cases)
    print("profiles: " + ", ".join(f"{n} documents {t}" for t, n in count.items()) + f"; {len(faults)} wrong answers")
    print("\n".join(faults[:8]), end="\n" if faults else "")
    return faults if len(count) == 3 else ["a kind is missing"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--evaluator")
    p.add_argument("--lean", default=str(HERE.parent / ".lake/build/bin/e4run"))
    p.add_argument("--write", nargs="+")
    a = p.parse_args()
    if a.write:
        chosen, rows, had = [], [], set()
        for l in (l for f in a.write for l in Path(f).read_text(encoding="utf-8").split("\n") if l):
            d = json.loads(l)
            answer = C.ask(a.evaluator, l)
            kind = (re.sub(r"\d+", "", d["start"]), json.dumps(sorted(kinds(l, answer))))
            if kind not in had:
                had.add(kind)
                chosen.append(l)
                rows.append(json.dumps({"name": d["start"], "sha256": hashlib.sha256(l.encode()).hexdigest(), **answer}, ensure_ascii=False, separators=(",", ":")))
        for name, text in (("later.jsonl", chosen), ("later-expected.jsonl", rows),
                           ("later-digits.jsonl", [json.dumps(reads(a.evaluator, l), separators=(",", ":")) for l in chosen])):
            (HERE / name).write_bytes(("\n".join(text) + "\n").encode("utf-8"))
        print(f"written: {len(chosen)} documents")
    docs, rows = lines("later.jsonl"), [json.loads(l) for l in lines("later-expected.jsonl")]
    assert docs and [r["sha256"] for r in rows] == [hashlib.sha256(l.encode()).hexdigest() for l in docs], "other starts"
    ours = C.lean(a.lean, HERE / "later.jsonl", docs, False)
    sides = [("the stored answers", rows)]
    if a.evaluator:
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            sides.append(("the evaluator", list(pool.map(lambda l: C.ask(a.evaluator, l), docs))))
    bad, seen = 0, collections.Counter()
    shown = [("the stored answers", [json.loads(l) for l in lines("later-digits.jsonl")])]
    assert len(shown[0][1]) == len(docs), "not one line of digits for each document"
    if a.evaluator:
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            shown.append(("the evaluator", list(pool.map(lambda l: reads(a.evaluator, l), docs))))
    for title, theirs in shown:
        wrong = [f"  {r['name']}: digits{C.difference(x.get('digits'), y)}" for r, x, y in zip(rows, ours, theirs) if x.get("digits") != y]
        print(f"{title}: {sum(len(y or []) for y in theirs)} events with digits read, {len(wrong)} documents differ")
        print("\n".join(wrong[:8]), end="\n" if wrong else "")
        bad += len(wrong)
        bad += {s for y in theirs for e in y or [] for l in e[1:] for *_, s in l or []} != SWEEPS
    for title, theirs in sides:
        wrong = [f"  {r['name']}: {o}{C.difference(x[o], y[o])}" for r, x, y in zip(rows, ours, theirs) for o in C.OBSERVERS if x[o] != y[o]]
        print(f"{title}: {len(docs)} documents, {len(wrong)} differences")
        print("\n".join(wrong[:8]), end="\n" if wrong else "")
        bad += len(wrong)
    bad += len(profiles(a.lean, a.evaluator))
    for l, r in zip(docs, rows):
        seen.update(kinds(l, r))
    missing = [k for k in NEED if not seen[k]]
    print(f"rows and stops of the later operations: {len(NEED) - len(missing)} of {len(NEED)}" + (f", missing {missing}" if missing else ""))
    return 1 if bad or missing else 0


if __name__ == "__main__":
    sys.exit(main())
