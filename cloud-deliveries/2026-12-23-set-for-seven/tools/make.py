"""Make the set, or make it again after another answer of the owner.

    python3 make.py expected                         writes set/expected.tsv and set/records.jsonl.xz for the answers in choices.json
    python3 make.py again --steps "2(m+1)" --names tuple,quotient,remainder --room WORD --out FOLDER
                                                     writes a whole set for other answers and says which documents and records change

The one place of each answer is choices.json: bitwise_steps (its formulas stand in STEPS in writer.py), division_names, division_without_room.
A start that is paid to the last unit, or misses it by one, must keep that property when a price changes. So `again` adds to its grant W the
difference in price of every and, or, xor that the run reaches. A start that has 1000 units left over at its end keeps its grant."""
import argparse, hashlib, json, lzma, os, shutil, sys
from writer import write, STEPS, Silent
HERE = os.path.dirname(os.path.abspath(__file__)); SET = os.path.join(os.path.dirname(HERE), "set"); OBS = ("ordinary", "linked-exact")
def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
def answers(d, ch): return {o: write(d, o, ch)[:2] for o in OBS}
def fit(d, old, new):
    """the document with its grant moved from the prices of `old` to those of `new`"""
    if old["bitwise_steps"] == new["bitwise_steps"]: return d
    code, _, facts = write(d, "ordinary", old); reached = [f for f in facts if f["row"] in ("and.natural", "or.natural", "xor.natural") and f["w"] is not None and f["hook"] != "before-quote"]
    if code or not reached: return d
    last = facts[-1]
    if last["W"] - (last["w"] or 0) >= 1000: return d
    move = 0
    for f in reached:
        a, b = (max(1, x.bit_length()) for x in f["x"]); m = max(a, b); R = min(a, b) if f["event"] == "and" else m
        move += STEPS[new["bitwise_steps"]](R, m) - STEPS[old["bitwise_steps"]](R, m)
    o = json.loads(d); o["grant"]["W"] += move; return dump(o)
def store(folder, docs, ch):
    exp = ["name\tobserver\texit\tbytes\tsha256\n"]; rec = []
    for n, d in docs:
        for o, (x, t) in answers(d, ch).items():
            b = t.encode(); exp.append(f"{n}\t{o}\t{x}\t{len(b)}\t{hashlib.sha256(b).hexdigest()}\n"); rec.append(json.dumps([n, o, t], ensure_ascii=False) + "\n")
    open(os.path.join(folder, "expected.tsv"), "w", newline="\n").write("".join(exp))
    with open(os.path.join(folder, "records.jsonl.xz"), "wb") as f: f.write(lzma.compress("".join(rec).encode(), preset=9 | lzma.PRESET_EXTREME))
def read(folder): return [(json.loads(l)["start"], l.rstrip("\n")) for l in open(os.path.join(folder, "starts.jsonl"), encoding="utf-8")]
def main():
    p = argparse.ArgumentParser(); p.add_argument("what", choices=("expected", "again")); p.add_argument("--steps"); p.add_argument("--names"); p.add_argument("--room"); p.add_argument("--out"); a = p.parse_args()
    old = json.load(open(os.path.join(HERE, "choices.json"))); docs = read(SET)
    if a.what == "expected": store(SET, docs, old); print(len(docs), "documents,", 2 * len(docs), "records"); return
    new = dict(old)
    if a.steps: new["bitwise_steps"] = a.steps
    if a.names: new["division_names"] = a.names.split(",")
    if a.room: new["division_without_room"] = a.room
    if new["bitwise_steps"] not in STEPS or sorted(new["division_names"]) != ["quotient", "remainder", "tuple"]: sys.exit("no such answer")
    moved = [(n, fit(d, old, new)) for n, d in docs]; kinds = {"grant": [], "record": [], "same": []}
    for (n, d), (_, e) in zip(docs, moved):
        kinds["grant" if d != e else "record" if answers(d, old) != answers(e, new) else "same"].append(n)
    small = {l.split("\t")[0] for l in open(os.path.join(SET, "SET.tsv"), encoding="utf-8") if l.split("\t")[1] == "small"}
    for k, t in (("grant", "another grant, and so another document and record"), ("record", "the same document, another record"), ("same", "nothing changes")):
        print(f"{t}: {len(kinds[k])} ({sum(n in small for n in kinds[k])} of the small set)"); print("   " + " ".join(kinds[k])) if k != "same" else None
    if a.out:
        os.makedirs(a.out); open(os.path.join(a.out, "starts.jsonl"), "w", newline="\n").write("".join(e + "\n" for _, e in moved)); store(a.out, moved, new)
        shutil.copy(os.path.join(SET, "SET.tsv"), a.out); shutil.copy(os.path.join(SET, "run.py"), a.out); json.dump(new, open(os.path.join(a.out, "choices.json"), "w"), indent=2)
        print("written to", a.out)
if __name__ == "__main__": main()
