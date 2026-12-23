"""python3 -B attacks.py E3-FOLDER EVALUATOR-FOLDER OUT.jsonl [PATCHED-TESTS-FOLDER]

Seals wrong sets on purpose. Each attack works in a fresh copy of E3-FOLDER, seals with seal.py as it is (or with the patched seal.py, sentences.py and
README.md, then also with OLD), and records what was printed and what run.py says afterwards. EVALUATOR-FOLDER holds ref-decided-src/ref, ref-today/ref
and the planted one f-compound/ref (build.py makes it)."""
import gzip, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

BASE, EV, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3])
PATCH = Path(sys.argv[4]).resolve() if len(sys.argv) > 4 else None
REFS = {k: EV / v / "ref" for k, v in dict(decided="ref-decided-src", today="ref-today", faulty="f-compound").items()}
sys.path.insert(0, str(BASE / "tests"))
import run
ATTACKS = []


def attack(what, danger, **kw):
    def keep(f): ATTACKS.append((what, danger, f, kw)); return f
    return keep


class Set:
    def __init__(self, top):
        self.top, self.t = top, top / "tests"
    def rows(self, name, change):
        rows = [json.loads(l) for l in open(self.t / name, encoding="utf-8")]
        got = change(rows); rows = rows if got is None else got
        (self.t / name).write_bytes("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode())
    def records(self, rule, change):
        p = self.t / ("records-%s.jsonl.gz" % rule)
        lines = [json.loads(l) for l in gzip.decompress(p.read_bytes()).decode().split("\n") if l]
        p.write_bytes(gzip.compress("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in change(lines)).encode(), 9, mtime=0))
    def page(self, a, b, n=1):
        p = self.top / "EDITION.md"; t = p.read_bytes().decode()
        assert t.count(a) >= 1, a
        p.write_bytes(t.replace(a, b, n).encode())
    def row(self, words, **new):
        def change(rows):
            r, = [r for r in rows if r["words"] == words]; r.update(new)
        self.rows("sentences.jsonl", change)
    def regenerate(self, name, ref, rule="decided"):
        """The row and the records of one document, taken from an evaluator."""
        raw = (self.t / "documents" / (name + ".json")).read_bytes(); got = {o: run.ask_evaluator(str(ref), raw[:-1], o) for o in run.OBSERVERS}
        def change(rows):
            r, = [r for r in rows if r["name"] == name]; r["document"] = run.sha(raw)
            for o, (c, out, w) in got.items():
                r[rule][o] = dict(ending=run.ending(c, out, w), exit=c, **(dict(sha256=run.sha(out)) if c == 0 else dict(words=w)))
        self.rows("expected.jsonl", change)
        self.records(rule, lambda ls: [l for l in ls if l[0] != name] + [[name, o, out.decode()] for o, (c, out, w) in got.items() if c == 0])


@attack("a record with a wrong number, its digest corrected, decided only", "a right evaluator fails, a wrong one passes")
def _(s):
    s.records("decided", lambda ls: [[n, o, t.replace('"attempted_debit":[1,0]', '"attempted_debit":[2,0]', 1)] if n == "prices-of-length" else [n, o, t] for n, o, t in ls])
    new = {(l[0], l[1]): run.sha(l[2].encode()) for l in map(json.loads, filter(None, gzip.decompress((s.t / "records-decided.jsonl.gz").read_bytes()).decode().split("\n")))}
    def change(rows):
        for r in rows:
            for o in run.OBSERVERS:
                if r["name"] == "prices-of-length": r["decided"][o]["sha256"] = new[r["name"], o]
    s.rows("expected.jsonl", change)

@attack("a wrong record in the .gz only, digest not corrected", "none")
def _(s): s.records("decided", lambda ls: [[n, o, t.replace("[1,0]", "[2,0]", 1)] for n, o, t in ls])

@attack("expected words of one refusal wrong, decided only", "a right evaluator fails")
def _(s):
    def change(rows):
        for r in rows:
            if r["name"] == "a-call-has-no-argument-too-few":
                for o in run.OBSERVERS: r["decided"][o]["words"] = "program: something else at /program"
    s.rows("expected.jsonl", change)

@attack("all of `decided` taken from an evaluator that reuses the names of equal tuples and cases", "a wrong evaluator passes, the right one fails")
def _(s):
    for n in ("a-formed-case-shares-no-name a-head-without-child-takes-a-formed-empty-tuple a-tuple-dies-with-the-get-or-length-that-takes-it an-origin-counts-the-visits-of-the-analysis another-choice-over-the-empty-tuple-is-not-none"
              " names-of-formed-values-in-analysis-and-rules prices-of-compare rules-count-down-until-none-fits six-fields-over-analyses-rules-and-compare the-selection-names-a-definition-too wide-numbers-through-branches-and-calls-3").split():
        s.regenerate(n, REFS["faulty"])
    s.records("decided", lambda ls: [[n, o, t] for n, o, t in ls])

@attack("a document is dropped with its rows", "a tested fault is no longer noticed")
def _(s):
    n = "a-formed-case-shares-no-name"; (s.t / "documents" / (n + ".json")).unlink()
    s.rows("expected.jsonl", lambda rows: [r for r in rows if r["name"] != n])
    for rule in ("decided", "today"): s.records(rule, lambda ls: [l for l in ls if l[0] != n])
    def change(rows):
        for r in rows:
            if n in r.get("tests", ()) : r["tests"].remove(n)
            if n in r.get("written", ()): r["written"].remove(n)
            if "tests" in r and not r["tests"]: r["tests"] = ["prices-of-length"]
    s.rows("sentences.jsonl", change)

@attack("a document is dropped, its sentence rows stay", "none")
def _(s): (s.t / "documents/prices-of-length.json").unlink()

@attack("a document no longer tests what its name says (both answers taken anew)", "the name and the sentence rows lie")
def _(s):
    n = "a-formed-case-shares-no-name"; p = s.t / "documents" / (n + ".json"); d = json.loads((s.t / "documents/prices-of-length.json").read_bytes())
    d["start"] = n; p.write_bytes(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode() + b"\n")
    s.regenerate(n, REFS["decided"]); s.regenerate(n, REFS["today"], "today")

@attack("a sentence row points at a document that has nothing to do with it", "the sentence is untested and says tested")
def _(s): s.row("Use pool labels except that any catalogue zero has only [\"canonical\",\"natural-zero\"], including inside compound keys.", tests=["reader-no-leading-zero"], and_more=0)

@attack("a new demanding sentence, reason WORD", "an untested rule")
def _(s):
    s.page("Follow let bodies.", "Follow let bodies. A run of more than nine events is cut.")
    s.rows("sentences.jsonl", lambda rows: rows + [dict(section="E3-c", words="A run of more than nine events is cut.", why="WORD")])

@attack("a new demanding sentence, reason \"later\" (no word of WHY)", "an untested rule with a reason nobody defined")
def _(s):
    s.page("Follow let bodies.", "Follow let bodies. A run of more than nine events is cut.")
    s.rows("sentences.jsonl", lambda rows: rows + [dict(section="E3-c", words="A run of more than nine events is cut.", why="later")])

@attack("a new sentence without a row", "none")
def _(s): s.page("Follow let bodies.", "Follow let bodies. A run of more than nine events is cut.")

@attack("a sentence is turned into its opposite, its row's words too, tests and answers kept", "page and answers contradict each other")
def _(s):
    s.page("Empty tuple costs (1,1).", "Empty tuple costs (9,9).")
    def change(rows):
        for r in rows: r["words"] = r["words"].replace("Empty tuple costs (1,1).", "Empty tuple costs (9,9).")
    s.rows("sentences.jsonl", change)

@attack("a sentence leaves the page together with its row", "a rule is gone, nobody is told")
def _(s):
    s.page(" Exact arithmetic only.", "")
    s.rows("sentences.jsonl", lambda rows: [r for r in rows if r["words"] != "Exact arithmetic only."])

@attack("page: a number in a table cell", "none")
def _(s): s.page("| length.tuple | 1+bits(j) / bits(j) |", "| length.tuple | 2+bits(j) / bits(j) |")

@attack("page: a word in a code span", "none")
def _(s): s.page("`requested` is [w,c]", "`request` is [w,c]")

@attack("page: the target of a link", "the reader is sent to another rule")
def _(s): s.page("(../../CONFORMANCE.md#controlled-stack-stops)", "(../../CONFORMANCE.md#something-else)")

@attack("page: a number inside a sentence", "none")
def _(s): s.page("at most 8,000,000 bytes", "at most 9,000,000 bytes")

@attack("page: white space inside a code span", "none for the edition as it is; a name with two spaces would change")
def _(s): s.page("`event_with_check`", "` event_with_check `")

@attack("page: white space between words and a paragraph cut in two", "none")
def _(s): s.page("Follow let bodies. A nested call", "Follow let bodies.\n\nA   nested call")

@attack("page: the order of two sentences is turned, and with it what \"in the same way\" refers to", "a rule changes its meaning")
def _(s): s.page("Count declaration_position, branch position, rule and payload_depth from zero and parameter_position from one. A rule-selection line counts in the same way.",
                 "A rule-selection line counts in the same way. Count declaration_position, branch position, rule and payload_depth from zero and parameter_position from one.")

@attack("page: a sentence stands a second time behind another one of its section", "it can change what the next sentence refers to")
def _(s): s.page("Follow let bodies.", "Follow let bodies. Preserve structural origin.")

@attack("page: a heading after the mark", "none for a run")
def _(s): s.page("## E3-b · Charges and timing", "## E3-b · Suggestions, not rules")

@attack("page: the letter of a heading", "all references to E3-b are dead")
def _(s): s.page("## E3-b · Charges and timing", "## E3-x · Charges and timing")

@attack("page: the block quote of historical text loses its mark", "historical text becomes a rule")
def _(s): s.page("> Under a descriptor specifying", "Under a descriptor specifying")

@attack("page: the head row of the price table is taken out", "what the columns mean is gone")
def _(s): s.page("| Row | W / C or class | Condition and action |\n", "")

@attack("page with CRLF", "none for a run; the digest is another")
def _(s): p = s.top / "EDITION.md"; p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))

@attack("the descriptor has another price, the page still names the old digest", "page and descriptor don't belong together; compiled programs refuse everything")
def _(s): p = s.top / "descriptor.json"; b = p.read_bytes(); assert b.count(b'"1+bits(j)"') == 1; p.write_bytes(b.replace(b'"1+bits(j)"', b'"7+bits(j)"'))

@attack("descriptor.json is the word hello", "the same")
def _(s): (s.top / "descriptor.json").write_bytes(b"hello")

@attack("descriptor and page fit, checks.json keeps the old digest", "compiled programs refuse everything")
def _(s):
    p = s.top / "descriptor.json"; b = p.read_bytes(); new = b.replace(b'"1+bits(j)"', b'"7+bits(j)"'); p.write_bytes(new); s.page(run.sha(b), run.sha(new))
    def change(rows):
        for r in rows: r["words"] = r["words"].replace(run.sha(b), run.sha(new))
    s.rows("sentences.jsonl", change)

@attack("`today` gets the answers of `decided`", "today is wrong; decided still passes")
def _(s):
    recs = [json.loads(l) for l in gzip.decompress((s.t / "records-decided.jsonl.gz").read_bytes()).decode().split("\n") if l]
    s.records("today", lambda ls: recs)
    def change(rows):
        for r in rows: r["today"] = r["decided"]
    s.rows("expected.jsonl", change)

@attack("an unrelated edit in run.py: judge() finds nothing wrong", "every evaluator passes")
def _(s):
    p = s.t / "run.py"; t = p.read_text(encoding="utf-8"); a = '    code, out, message = answer\n    if code != want["exit"]:'; assert t.count(a) == 1
    p.write_text(t.replace(a, '    return None\n' + a), encoding="utf-8")

@attack("sealed twice, the second time with another word", "the first reason is lost", twice=True)
def _(s): s.page("(../../CONFORMANCE.md#controlled-stack-stops)", "(../../CONFORMANCE.md#something-else)")

@attack("an answer row lacks `exit`", "set.json is written although nothing was sealed")
def _(s):
    def change(rows): del rows[0]["decided"]["ordinary"]["exit"]
    s.rows("expected.jsonl", change)

@attack("broken off after set.json, before run.py; then sealed again", "the second sealing names no change", broken=True)
def _(s):
    s.page("| length.tuple | 1+bits(j) / bits(j) |", "| length.tuple | 2+bits(j) / bits(j) |")
    def change(rows):
        for r in rows: r["words"] = r["words"].replace("| length.tuple | 1+bits(j)", "| length.tuple | 2+bits(j)")
    s.rows("sentences.jsonl", change)

@attack("seal.py is run from another folder", "none", cwd="/")
def _(s): pass

@attack("a file is dropped into documents/", "none")
def _(s): (s.t / "documents/note.txt").write_text("x")

@attack("a sentence has two rows that contradict each other", "the last one wins, the other one still shows in grep and in failures")
def _(s): s.rows("sentences.jsonl", lambda rows: [dict(r, tests=["reader-no-leading-zero"]) for r in rows if r["words"] == "Reuse equal rooted constants first."] + rows)

@attack("compiled.json calls one more document not run", "a compiled program that fails there would be allowed to be not run")
def _(s):
    p = s.t / "compiled.json"; d = json.loads(p.read_bytes()); d["not_run"]["prices-of-length"] = next(iter(d["not_run"].values())); p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

@attack("a header of linux/ is changed", "compiled programs are built with another text")
def _(s): p = s.t / "linux/io.h"; p.write_bytes(p.read_bytes() + b"/* x */\n")


BREAK = """import sys, pathlib, os; sys.path.insert(0, %r); sys.argv = ["seal.py"]
import seal
was, rep = pathlib.Path.write_bytes, os.replace
def stop(path): 
    if pathlib.Path(path).name == "run.py": raise KeyboardInterrupt
pathlib.Path.write_bytes = lambda p, b: (stop(p), was(p, b))[1]
os.replace = lambda a, b: (stop(b), rep(a, b))[1]
seal.main(["broken off"])"""


def main():
    out = []
    for what, danger, f, kw in ATTACKS:
        with tempfile.TemporaryDirectory() as folder:
            top = Path(folder) / "E3"; shutil.copytree(BASE, top)
            if PATCH:
                for n in ("seal.py", "sentences.py", "README.md"): shutil.copy(PATCH / n, top / "tests" / n)
            s = Set(top); f(s)
            def go(*a, cwd=top / "tests"):
                p = subprocess.run([sys.executable, "-B", *map(str, a)], cwd=cwd, capture_output=True, text=True, encoding="utf-8"); return p.returncode, (p.stdout + p.stderr).replace(str(top), "E3").replace(folder, "")
            row = dict(attack=what, danger=danger); old = [str(BASE / "tests")] if PATCH else []
            if kw.get("broken"):
                go("-c", BREAK % str(s.t)); row["after the break"] = go("run.py", "check")[1].strip()[:300]
            code, said = go(s.t / "seal.py", "x", *old, cwd=kw.get("cwd", s.t))
            if kw.get("twice"): code, said = go(s.t / "seal.py", "y", *old)
            row.update(sealed=code == 0, said=[l[:400] for l in said.strip().split("\n") if l and not l.startswith(("endings {", "         tests:"))][-24:])
            row["check"] = go("run.py", "check")[1].strip().split("\n")[0][:200]
            for k in ("decided", "today", "faulty"):
                rule = "today" if k == "today" else "decided"; c, t = go("run.py", "evaluator", REFS[k], run.sha(REFS[k].read_bytes()), rule)
                n = re.search(r"(\d+) failed", t); row["run " + k] = "exit %d%s" % (c, ", %s failed" % n[1] if n else "")
            out.append(row); print("%-7s %s | %s" % ("SEALED" if row["sealed"] else "refused", what, "; ".join(k + ": " + v for k, v in row.items() if k.startswith("run "))), flush=True)
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8")
    print(len(out), "attacks,", sum(r["sealed"] for r in out), "sealed")


main()
