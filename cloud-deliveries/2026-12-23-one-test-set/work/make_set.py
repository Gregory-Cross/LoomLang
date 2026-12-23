"""Fills set/ from the chosen documents. Every answer of today is measured here; the decided records are translated from them (names.py) and compared
with an evaluator that has the decided rule built in. python3 -B make_set.py EVALUATOR DECIDED_EVALUATOR REPOSITORY CHOICE.json BIND.json
CHOICE: [{"name","source","hex"}]; BIND: the sentences with the documents that test them."""
import gzip, json, sys, tempfile
import concurrent.futures as cf
from pathlib import Path
HERE = Path(__file__).resolve().parent
SET = HERE.parent / "set"
sys.path[:0] = [str(HERE), str(SET)]
import names, run
def main():
    ev, dec, repo, choice, bind = sys.argv[1:]
    choice = sorted(json.load(open(choice)), key=lambda c: c["name"]); rows, records = [], {r: [] for r in run.RULES}
    (SET / "documents").mkdir(exist_ok=True)
    for p in (SET / "documents").iterdir(): p.unlink()
    for c in choice:
        raw = bytes.fromhex(c["hex"]); (SET / "documents" / (c["name"] + ".json")).write_bytes(raw + b"\n")
        row = dict(name=c["name"], source=c["source"], document=run.sha(raw + b"\n"), decided={}, today={})
        for o in run.OBSERVERS:
            now = run.ask_evaluator(ev, raw, o); new = run.ask_evaluator(dec, raw, o)
            if now[0] == 0 and new[0] == 0:
                assert names.translate(raw, now[1]) == new[1], (c["name"], o, "the translation and the trial evaluator differ")
            else: assert now == new or new[0] == 2 and "the labels are K0 and H0" in new[2], (c["name"], o)
            for rule, (code, out, words) in (("decided", new), ("today", now)):
                e = dict(ending=run.ending(code, out, words), exit=code)
                if code == 0: e["sha256"] = run.sha(out); records[rule].append([c["name"], o, out.decode()])
                else: assert code == 2 and not out; e["words"] = words
                row[rule][o] = e
        rows.append(row)
    (SET / "expected.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    for rule, x in records.items():
        with open(SET / ("records-%s.jsonl.gz" % rule), "wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as g:
            g.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in x).encode())
    with tempfile.TemporaryDirectory() as t:
        c = run.Compiled(repo, t)
        with cf.ThreadPoolExecutor(4) as pool: got = list(pool.map(lambda x: c.answers(x["name"], bytes.fromhex(x["hex"])), choice))
    table = dict(not_run={}, words={})
    for r, g in zip(rows, got):
        if g == "rules": table["not_run"][r["name"]] = dict(kind="rules", reason="the compiler has no definitions by rules yet"); continue
        if isinstance(g, tuple): table["not_run"][r["name"]] = dict(kind=g[0], reason="the compiled program has room for 64 calls that wait for each other and stops there for its stack; up to that place its record agrees"); continue
        for o in run.OBSERVERS: 
            if g[o][0] not in (0, 2): print("LOOK", r["name"], o, g[o][0], g[o][2][:200])
        if any(g[o][0] == 2 for o in run.OBSERVERS): table["words"][r["name"]] = {o: g[o][2] if g[o][0] == 2 else None for o in run.OBSERVERS}
    (SET / "compiled.json").write_text(json.dumps(table, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (SET / "sentences.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in json.load(open(bind, encoding="utf-8"))), encoding="utf-8")
    print(len(rows), "documents,", {k: len(v) for k, v in table.items()})
if __name__ == "__main__": main()
