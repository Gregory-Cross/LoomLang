#!/usr/bin/env python3
"""notes_all.py TREE FOLDER_OF_SAME_ALL STARTS NEW_FOLDER    Is every claimed line of every note due? Small set of edition 4 (the frozen records) and the shelf (the list that the program
WITH its list writes, which same_all.py has held against the evaluator), both observers. The due lines are spelled here, from the record alone; nothing of run-note.py is used for them."""
import contextlib, importlib.util, io, json, lzma, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import same_all

def begin(tree):
    global rn; same_all.begin(tree)
    s = importlib.util.spec_from_file_location("rn", tree + "/compiler/run-note.py"); rn = importlib.util.module_from_spec(s); s.loader.exec_module(rn)

def due(lines, grant):
    last = json.loads(lines[-1])
    if last["kind"] == "pre-entry": return ["no answer: not begun, because of a fault in the start: " + last["report"]["cause"]]
    e = [x for x in map(json.loads, lines[-12:]) if x.get("kind") == "private-event"][-1]; p = last["projection"]; w, c = e["committed_pair"]; W, C = grant["W"], grant["C"]; n = e["committed_prefix_after"]
    more = "" if "result" in p else ", up to there"; money = ["%d work, %d construction, for %d paid steps%s" % (w, c, n, more), "%d work, %d construction, of %d and %d allowed" % (W - w, C - c, W, C)]
    if "result" in p: return ["an answer", str(p["result"]) if type(p["result"]) is int else '"%s"' % p["result"], *money]
    at = "%s, visit %d" % (e["site"], e["visit"]); s = p["stop"]
    if "axis" in s:
        d = e["deficits"][0 if s["axis"] == "work" else 1]; return ["no answer: not enough %s for the step %s. It costs %s than was left, and wasn't paid" % (s["axis"], at, "more" if d is None else "%d more" % d), *money]
    return ["no answer: cut off because the start says so, %s at %s" % ({"hold": "under the hold", "commit": "after the payment", "before-quote": "before the quote"}[e["terminal"]["stop"]["after"]], at), *money]

def one(job):
    name, raw, folder, records, other = job; folder = Path(folder); d = json.loads(raw); got = same_all.make(raw, folder, note=True)
    if got.startswith("none"): return name, ["not compiled"], []
    (folder / "open-calls").write_text("64\n"); seen, wrong = [], []
    for observer in ("ordinary", "linked-exact"):
        if other:
            s = other and subprocess.Popen([other], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={"LOOM_M1_READY": "2"}); import a1_emit
            lines = s.communicate(a1_emit.prepare(raw, observer)[1])[0].decode().split("\n")[:-1]
        else: lines = records.get(observer, "").split("\n")[:-1]
        n = folder / observer
        with contextlib.redirect_stdout(io.StringIO()): x = rn.note_of(folder, raw, n, observer)
        claim = [l[16:] for l in n.read_text().split("\n") if l.startswith("claimed ")]
        if x == 3: seen.append("claims no ending"); wrong += [] if len(claim) == 1 and claim[0].startswith("NONE.") else [(name, claim)]; continue
        want = due(lines, d["grant"]) if lines else ["no answer: the document is refused, nothing was run"]
        seen.append(" ".join(want[0].split(":")[0:2])[:34] if lines else "refused")
        if claim != want or x != (5 if lines else 2): wrong.append((name, observer, x, claim, want))
    return name, seen, wrong

if __name__ == "__main__":
    tree, same, starts, out = sys.argv[1:]; out = Path(out).resolve(); out.mkdir(); t = Path(tree) / "compiler/m2/editions/E4/tests"; records = {}
    for n, o, text in map(json.loads, lzma.open(t / "records.jsonl.xz", "rt", encoding="utf-8")): records.setdefault(n, {})[o] = text
    small = {l.split("\t")[0] for l in (t / "SET.tsv").read_text().splitlines() if l.split("\t")[1] == "small"}
    jobs = [("small/" + n, l + b"\n", records.get(n, {}), None) for l in (t / "starts.jsonl").read_bytes().split(b"\n") if l and (n := json.loads(l)["start"]) in small]
    jobs += [("shelf/" + f.name, f.read_bytes(), {}, str(Path(same).resolve() / "new" / str(len(jobs) + i) / "program")) for i, f in enumerate(sorted(Path(starts).glob("*.json")))]
    tally, wrong = {}, []
    with ProcessPoolExecutor(3, initializer=begin, initargs=(tree,)) as ex:
        for name, seen, bad in ex.map(one, [(n, r, str(out / str(i)), d, o) for i, (n, r, d, o) in enumerate(jobs)]):
            wrong += bad
            for s in seen: k = (name.split("/")[0], s); tally[k] = tally.get(k, 0) + 1
    for k, n in sorted(tally.items()): print(*k, n)
    for w in wrong[:10]: print("WRONG", str(w)[:600])
    print("every claimed line is due" if not wrong else "%d WRONG" % len(wrong), "|", len(jobs), "starts, both observers"); sys.exit(bool(wrong))
