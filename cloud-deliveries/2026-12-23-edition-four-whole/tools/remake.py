"""Makes everything anew that stores a record of edition 4, after the page has changed what a record says. No start is changed here.
usage: remake.py TREE SECOND EVALUATOR     SECOND is the folder of the second evaluator (writer.py), which writes from the page alone. The reference evaluator is only asked whether it agrees."""
import hashlib, json, lzma, re, subprocess, sys
from multiprocessing import Pool
from pathlib import Path
tree, second, evaluator = Path(sys.argv[1]), sys.argv[2], sys.argv[3]; sys.path.insert(0, second); sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
import writer as W
CH = dict(W.CHOICES, variant="c12"); T = tree/"compiler/m2/editions/E4/tests"; D = tree/"compiler/m2/development"; OBS = ("ordinary", "linked-exact"); sha = lambda b: hashlib.sha256(b).hexdigest()
def both(line, o):
    """the second evaluator's exit and record; it stops if the reference evaluator says anything else"""
    b = line.encode()+b"\n"; d = json.loads(line); c, t, _ = W.write(line, o, CH); t = t.encode()
    p = subprocess.run([evaluator, d["batch"]+"/"+d["start"], o, "program-stdin", str(len(b))], input=b, capture_output=True)
    if (p.returncode, p.stdout) != (c, t): raise SystemExit(f"{d['start']}, {o}: the two evaluators differ, exits {p.returncode} and {c}")
    return c, t
def one(l): return json.loads(l)["start"], [both(l, o) for o in OBS]
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    old = lzma.decompress((T/"records.jsonl.xz").read_bytes()); exp, rec = ["name\tobserver\texit\tbytes\tsha256"], []
    with Pool(4) as P:
        for n, r in P.imap(one, (T/"starts.jsonl").read_bytes().decode().split("\n")[:-1], 8):
            for o, (c, t) in zip(OBS, r): exp.append(f"{n}\t{o}\t{c}\t{len(t)}\t{sha(t)}"); rec.append(json.dumps([n, o, t.decode()], ensure_ascii=False))
    new = ("\n".join(rec)+"\n").encode(); a, b = old.split(b"\n"), new.split(b"\n"); print("set:", len(rec), "records, changed", sum(x != y for x, y in zip(a, b)))
    (T/"expected.tsv").write_bytes(("\n".join(exp)+"\n").encode())
    if new != old: (T/"records.jsonl.xz").write_bytes(lzma.compress(new, preset=9 | lzma.PRESET_EXTREME))
    for name in ("a4_compared.json", "a4_ends.json", "a4_set.json", "a1_hand.json", "a1_deep.json", "stream_compare_test.json", "profile_names.json"):
        p = D/name; rows = p.read_bytes().decode().split("\n"); changed = seen = 0
        for i, l in enumerate(rows):
            if '"a4-pair"' not in l or not l.startswith("{"): continue
            tail = "," if l.endswith(",") else ""
            try: r = json.loads(l[:-1] if tail else l)
            except ValueError: continue
            if type(r.get("start")) is not dict: continue
            seen += 1; m = l
            if "records" in r:
                c, t = both(dump(r["start"]), r["observer"]); new = [json.loads(x) for x in t.decode().split("\n")[:-1]]
                if not any(x.get("start_context") == r["context"] for x in new): r["context"] = next(x["start_context"] for x in new if "start_context" in x)
                for x, y in zip(r["records"], new):
                    if x.get("start_context", 0) is None: assert y["start_context"] == r["context"]; y["start_context"] = None
                assert len(new) == len(r["records"]); r["records"], r["sha256"] = new, sha(t); m = dump(r)+tail
            elif "streams" in r:
                for o, s in r["streams"].items(): m = m.replace(s["sha256"] if type(s) is dict else s, sha(both(dump(r["start"]), o)[1]))
            changed += m != l; rows[i] = m
        p.write_bytes("\n".join(rows).encode()); print(name, "rows", seen, "changed", changed)
