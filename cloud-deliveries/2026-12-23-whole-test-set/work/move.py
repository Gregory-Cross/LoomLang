"""move.py REPOSITORY PROGRAM: turns the set of the second review (commit 35ac6dc of this branch) into the new form, and says what is only moved.

Run once. Every record is made again with PROGRAM (the evaluator of main) and compared with the stored one; a difference stops the script unless it is
one of the two explained in FINDINGS (the words for the labels), which are kept beside the old words, not written over them."""
import gzip, json, subprocess, sys
from pathlib import Path
W = Path(__file__).resolve().parent; SET = W.parent / "set"; sys.path.insert(0, str(SET)); sys.dont_write_bytecode = True
import run
repo, program = Path(sys.argv[1]).resolve(), str(Path(sys.argv[2]).resolve())
OLD = "35ac6dc:cloud-deliveries/2026-12-23-whole-test-set/set/"
def old(name): return subprocess.run(["git", "-C", str(repo), "show", OLD + name], capture_output=True, check=True).stdout
lines = lambda raw: [json.loads(x) for x in raw.decode().split("\n") if x]
stored = {(n, o): t for n, o, t in lines(gzip.decompress(old("records-decided.jsonl.gz")))}
MADE = {"second review of the test set": "second review", "review of the test set": "first review"}
CHECKED = {
    "second": ["records and refusals: second review, two programs written from the page (desk.py, the stranger's in Go)", "endings, amounts and results: third reader, by hand"],
    "first": ["records and refusals: second review, two programs written from the page (desk.py, the stranger's in Go)"],
    "author": ["records and refusals: first review, a program written from the page (desk.py)", "again in the second review, the stranger's program in Go"],
}
out, kept, differ = [], {}, 0
def ask(name, observer, raw): return run.ask_evaluator(program, raw[:-1], observer)
for r in lines(old("expected.jsonl")):
    raw = old("documents/" + r["name"] + ".json")
    assert run.sha(raw) == r["document"] and (SET / "documents" / (r["name"] + ".json")).read_bytes() == raw, r["name"]
    who = "second" if r["source"].startswith("second review") else "first" if r["source"].startswith("review of the test set") else "author"
    answers = {}
    for o, e in r["decided"].items():
        code, text, words = ask(r["name"], o, raw)
        e = dict(e)
        if e["exit"] == 0:
            assert code == 0 and not words and text.decode() == stored[r["name"], o], (r["name"], o)
            kept[r["name"], o] = stored[r["name"], o]
        else:
            assert code == 2 and not text, (r["name"], o)
            if words != e["words"]:
                differ += 1; print("DIFFERS", r["name"], o, "\n   stored:", e["words"], "\n   main:  ", words)
                assert r["name"] in ("canonical-is-K0", "hash-is-H0")
                e["words_on_main"] = words
        answers[o] = e
    out.append(dict(name=r["name"], source=r["source"], checked=CHECKED[who], document=r["document"], answers={o: answers[o] for o in run.OBSERVERS}))
print("moved", len(out), "documents,", len(kept), "records equal byte for byte,", differ, "refusals in other words")
BY = "this delivery, by hand from the page before a run (work/hand)"
new = {"M20-two-site": ("a-site-twice-in-one-wrong-kind-add", "third reader (dot 0385), M20"), "M30-one-site": ("a-definition-called-interned", "third reader (dot 0385), M30"),
       "G21-a3a": ("G21-of-B11-in-a3a-pair", "B11 G21 of compiler/m2/frozen/A1/addenda/E2-A2B, turned into a3a-pair by E3-f"), "Gap21": ("Gap21-of-the-edition", "compiler/m2/editions/E3/gaps/Gap21.json")}
hand = {(n, o): t for n, o, t in lines((W / "hand/by-page.jsonl").read_bytes())}
for n, (name, source) in new.items():
    raw = (W / "hand/starts" / (n + ".json")).read_bytes(); (SET / "documents" / (name + ".json")).write_bytes(raw); a = {}
    for o in run.OBSERVERS:                                    # the stored record is the one written by hand; the evaluator only confirms it
        assert ask(name, o, raw) == (0, hand[n, o].encode(), ""), (n, o)
        kept[name, o] = hand[n, o]; a[o] = dict(ending=run.ending(0, hand[n, o].encode(), ""), exit=0, sha256=run.sha(hand[n, o].encode()))
    out.append(dict(name=name, source=source, checked=[BY + ", then equal to the evaluator"], document=run.sha(raw), answers=a))
extra = W / "extra.jsonl"                                      # further documents: [name, source, checked, document text]
for name, source, checked, text in lines(extra.read_bytes()) if extra.exists() else ():
    raw = text.encode(); (SET / "documents" / (name + ".json")).write_bytes(raw); a = {}
    for o in run.OBSERVERS:
        code, got, words = ask(name, o, raw)
        if code == 2:
            assert not got; a[o] = dict(ending=run.ending(2, b"", words), exit=2, words=words); continue
        assert code == 0 and not words
        kept[name, o] = got.decode(); a[o] = dict(ending=run.ending(0, got, ""), exit=0, sha256=run.sha(got))
    out.append(dict(name=name, source=source, checked=checked, document=run.sha(raw), answers=a))
out.sort(key=lambda r: r["name"])
dump = lambda rows: b"".join((json.dumps(r, ensure_ascii=False) + "\n").encode() for r in rows)
(SET / "expected.jsonl").write_bytes(dump(out))
(SET / "records.jsonl.gz").write_bytes(run.pack(dump([n["name"], o, kept[n["name"], o]] for n in out for o in run.OBSERVERS if (n["name"], o) in kept)))
print("the set has", len(out), "documents and", len(kept), "records")
