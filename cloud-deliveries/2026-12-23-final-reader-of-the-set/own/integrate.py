"""python3 -I -B integrate.py TESTS OUTDIR: puts the final reader's documents, rows and corrections into the set. The stored records are those of page_eval.py,
written from the page; each must equal the evaluator of main byte for byte, or nothing is written."""
import sys, json, gzip, subprocess, hashlib, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import page_eval as p
T, OWN, REF = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
s = importlib.util.spec_from_file_location("run_", T / "run.py"); run = importlib.util.module_from_spec(s); s.loader.exec_module(run)
rows = lambda n: [json.loads(l) for l in (T / n).read_text(encoding="utf-8").split("\n") if l]
sha = lambda b: hashlib.sha256(b).hexdigest()
exp = {r["name"]: r for r in rows("expected.jsonl")}
rec = {(a, b): c for a, b, c in map(json.loads, gzip.decompress((T / "records.jsonl.gz").read_bytes()).decode().split("\n")[:-1])}
comp = json.loads((T / "compiled.json").read_text(encoding="utf-8"))
sent = rows("sentences.jsonl")
said = {k: v for f in ("comp.json", "comp5.json") for k, v in json.loads((OWN / f).read_text(encoding="utf-8")).items()}
twice = {"form-a-pattern-has-a-known-word", "form-a-pool-entry-has-a-known-word"}      # the sentence reader's two documents test the same
new = {f.stem: f.read_bytes() for d in ("docs", "docs5") for f in sorted((OWN / d).glob("*.json")) if f.stem not in twice}
by5 = {f.stem for f in (OWN / "docs5").glob("*.json")}
# G21 once more by the steps of E3-f alone: `declarations` stays as B11 has it
g = "G21-of-B11-in-a3a-pair"; raw = (T / "documents" / (g + ".json")).read_bytes(); assert raw.count(b'"declarations":[]') == 1 or raw.count(b'"declarations":{}') == 1
new[g] = raw.replace(b'"declarations":[]', b'"declarations":{}')
for n, raw in new.items():
    try: d = json.loads(raw); key = "%s/%s" % (d["batch"], d["start"])
    except Exception: key = "x/x"
    ans = {}
    for o in run.OBSERVERS:
        c, t, m = p.answer(raw[:-1], o)
        r = subprocess.run([REF, key, o, "program-stdin", str(len(raw) - 1)], input=raw[:-1], capture_output=True, env={})
        w = r.stderr.decode().rstrip("\n")
        assert (c, t.encode()) == (r.returncode, r.stdout), n
        if c == 0: ans[o] = dict(ending=run.ending(0, r.stdout, ""), exit=0, sha256=sha(r.stdout)); rec[n, o] = t
        else:
            assert run.grounds(m) == run.grounds(w); ans[o] = dict(ending=run.ending(2, b"", w), exit=2, words=w)
    old = exp.get(n)
    if n == g:
        assert old["answers"] == ans; old["document"] = sha(raw); old["source"] = "compiler/m2/frozen/A1/addenda/E2-A2B/starts/B11-G21.json by the steps of E3-f, with a3a-pair and the labels empty and none; no other field changed"
        if len(old["checked"]) == 1: old["checked"].append("final reader: an evaluator written from the page, blind")
    else:
        assert n not in exp or exp[n]["source"].startswith("final reader"), n
        exp[n] = dict(name=n, source="final reader" + (", for a new sentence of the page" if n in by5 else ", for a mistake that no document noticed"),
                      checked=["the record is that of an evaluator written from the page (own/page_eval.py), and equal to the evaluator of main" if ans["ordinary"]["exit"] == 0 else "exit and kind of ending: an evaluator written from the page (own/page_eval.py); the words are main's"], document=sha(raw), answers=ans)
    (T / "documents" / (n + ".json")).write_bytes(raw)
    if n in said:
        w = {o: None if ans[o]["exit"] == 0 else said[n][o][1] for o in run.OBSERVERS}
        for o in run.OBSERVERS: assert said[n][o][0] == ans[o]["exit"], n
        if any(w[o] is not None and w[o] != ans[o]["words"] for o in w): comp["words"][n] = w
# ---- sentences
fix = {(r["section"], r["words"]): r for r in map(json.loads, (OWN / "new_rows.jsonl").read_text(encoding="utf-8").split("\n")[:-1])}
gone = {(r["section"], r["words"]) for r in map(json.loads, (OWN / "gone.jsonl").read_text(encoding="utf-8").split("\n")[:-1])}
sent = [fix.pop((r["section"], r["words"]), r) for r in sent if (r["section"], r["words"]) not in gone]
for k, r in fix.items():          # a new sentence goes behind the last one of its section
    sent.insert(max(i for i, x in enumerate(sent) if x["section"] == k[0]) + 1, r)
def also(begins, names):
    hit = [r for r in sent if r["words"].startswith(begins)]; assert len(hit) == 1, (begins, len(hit))
    hit[0]["tests"] = list(dict.fromkeys([*hit[0]["tests"], *sorted(names)])); assert set(names) <= set(exp), names
mine = set(new) - by5 - {g}
const = {n for n in mine if "constants" in n or n.startswith("a-none-holds")}
also("So is a value of another form", {n for n in mine if n.startswith("form-")} | {"a-context-is-no-string", "a-list-is-no-map-of-definitions", "a-list-is-no-pool", "a-number-is-no-list-of-declarations", "a-string-is-no-list-of-parameters", "the-entry-is-a-definition"})
also("Apply PI 15’s reader rules", {n for n in mine if n.startswith("reader-")})
also("Reuse equal rooted constants first.", const); also("Seed every catalogue natural and the rooted", const); also("Name other installed constants", {n for n in const if not n.startswith("a-literal")})
also("Sort keys by their UTF-8 bytes", {"members-are-sorted-by-bytes-not-by-utf-16"}); also("Preserve normalization.", {"two-spellings-of-one-letter-are-two-names"})
also("At each live Add, Sub, Compare and get inspect", {n for n in mine if n.startswith("an-analysis-in-an-operation")}); also("Within reached definitions visit the plain tree", {n for n in mine if n.startswith("an-analysis-in-an-operation")})
also("The bounds stand in contract 36", {"reserved-grounds-of-exactly-100000", "reserved-grounds-of-100001", "root-walk-of-100001-entries"})
also("Reserve empty tuple and option.0(empty).", {"option-0-over-something-else-is-not-the-none"}); also("Binary s has exactly w", {"binary-zero-is-one-digit"})
also("For Sub use {1} if a<b", {"cut-of-work-in-sub-smaller-of-width-two"}); also("For Sub use {1} if a<b", {"cut-of-work-in-sub-equal-widths-of-one"}); also("The latter gives no missing-name", {"one-ground-a-pattern-of-a-choice-declared-twice-adds-none"})
tested = {n for r in sent for n in r.get("tests", ())}; assert mine <= tested, mine - tested
line = lambda r: json.dumps(r, ensure_ascii=False) + "\n"
names = sorted(exp)
(T / "expected.jsonl").write_bytes("".join(line(exp[n]) for n in names).encode())
(T / "records.jsonl.gz").write_bytes(run.pack("".join(line([n, o, rec[n, o]]) for n in names for o in run.OBSERVERS if (n, o) in rec).encode()))
(T / "sentences.jsonl").write_bytes("".join(map(line, sent)).encode())
comp["words"] = dict(sorted(comp["words"].items()))
print(len(names), "documents,", len(new) - 1, "new")
(T / "compiled.json").write_bytes((json.dumps(comp, ensure_ascii=False, indent=INDENT) + "\n").encode()) if (INDENT := 1) else None
