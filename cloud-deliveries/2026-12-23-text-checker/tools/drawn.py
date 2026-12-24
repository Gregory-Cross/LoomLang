"""python3 drawn.py FIRST LAST [--run] : draws starts (plain.py), asks the emitter for each text and the checker for its word. With --run each is
also compiled and its record compared with the evaluator's (environment and lab.py as in REPEAT.md). Prints one summary."""
import collections, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import lab, plain, textcheck


def one(seed):
    d = plain.make(seed)
    raw = lab.raw(d)
    try: text = lab.text(raw)
    except ValueError as why: return seed, "no text: " + str(why)[:80], {}, None, None
    verdict, why = textcheck.check(raw, text)
    kinds = collections.Counter(("prim " + s[1] if s[0] == "prim" else s[0]) for f in d["program"]["definitions"].values() for s in f["sites"].values())
    kinds["jumps"] = text.count(b"goto body;"); kinds["shared operand"] = b" first[]" in text
    ran = end = None
    if RUN:
        ran = lab.judge(raw, text)
        last = json.loads(lab.reference(raw, "ordinary")[1].splitlines()[-1])
        p = last.get("projection", {})
        end = "result" if "result" in p else "report" if not p else "scheduled stop" if "cause" in p["stop"] else "cut"
    return seed, (verdict + " " + why).strip(), {k: int(v > 0) for k, v in kinds.items()}, ran, end


RUN = "--run" in sys.argv
if __name__ == "__main__":
    a, b = map(int, sys.argv[1:3])
    said, kinds, runs, ends = (collections.Counter() for _ in range(4))
    with ProcessPoolExecutor(3) as pool:
        for seed, verdict, k, ran, end in pool.map(one, range(a, b + 1), chunksize=8):
            said[verdict.split(" at ")[0]] += 1; kinds.update(k)
            if not verdict.startswith("ACCEPT"): print(seed, verdict)
            if ran is not None:
                runs.update(ran.values()); ends[end] += 1
                if set(ran.values()) != {"equal"}: print(seed, ran)
    print("texts", dict(said)); print("programs that have", dict(sorted(kinds.items())))
    if RUN: print("runs", dict(runs), "ends", dict(ends))
    sys.exit(set(said) != {"ACCEPT"})
