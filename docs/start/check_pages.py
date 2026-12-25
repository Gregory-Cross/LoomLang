#!/usr/bin/env python3
"""Type every command printed on the visitor pages into an empty folder, on Linux, and compare what comes out
with what the pages print. The clone is made from this repository as it stands on the disk; `sudo` lines are left out.
Not looked at: the browser, and the "Try" lines of the shelf. usage: python3 docs/start/check_pages.py"""
import json, pathlib, re, shutil, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[2]
PAGES = ["README.md"] + [f"docs/start/{n}.md" for n in ("RUN", "WRITE", "LONG-LOOPS", "RECORD", "MESSAGES", "ENDINGS", "SHEET", "MODEL")] + ["examples/README.md"]
PAGES += [p for n in ("YOUR-OWN", "COMPILE", "EDITION-4") if (REPO / (p := f"docs/start/{n}.md")).exists()]     # pages that may be missing
PAGES += sorted(str(p.relative_to(REPO)) for p in REPO.glob("examples/*/README.md"))
text = {p: (REPO / p).read_text(encoding="utf-8") for p in PAGES}
good, bad = 0, []
def check(ok, page, what, got=""):
    global good
    if ok: good += 1
    else: bad.append(f"{page}: {what}\n    came out: {got[-600:]}")
with tempfile.TemporaryDirectory() as tmp:
    top = pathlib.Path(tmp); at = top; here = top / "LoomLang"
    def type_in(line):
        global at
        if line.startswith("git clone "):
            shutil.copytree(REPO, here, symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__", "my-*")); return ""
        if line.startswith("cd "): at = (at / line[3:]).resolve(); return ""
        p = subprocess.run(line, shell=True, cwd=at, capture_output=True, text=True, encoding="utf-8")
        check(p.returncode == 0, page, line, p.stdout + p.stderr); return p.stdout + p.stderr
    def start(name, **change):   # a copy of a start document with other allowances or input
        d = json.loads((here / name).read_text(encoding="utf-8")); d["grant"].update({k: v for k, v in change.items() if k in "WC"})
        if "x" in change: d["pool"]["mine"] = change["x"]; d["admissions"]["input"] = "mine"
        (here / "my.json").write_text(json.dumps(d), encoding="utf-8")
        return type_in("python3 reference/ocaml/linux-quickstart.py ../loom-linux run my.json")
    def said(quote, out, there=None):   # the page prints this, and the program says it
        check(quote in text[page] and (there or quote) in out, page, there or quote, out)
    for page in PAGES:
        for link, at_head in re.findall(r"\]\((?!https?:)([^)#]*)#?([^)]*)\)", text[page]):
            there = (REPO / page).parent.joinpath(link) if link else REPO / page
            check(there.exists(), page, "no file " + link)
            if at_head and there.suffix == ".md" and there.exists():   # GitHub's name of a heading
                heads = re.findall(r"^#+ (.*)$", re.sub(r"^(```|~~~).*?^\1", "", there.read_text(encoding="utf-8"), flags=re.S | re.M), re.M)
                names = {re.sub(r"[^\w\- ]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h).strip().lower()).replace(" ", "-") for h in heads}
                check(re.sub(r"-\d+$", "", at_head) in names or at_head in names, page, "no heading " + link + "#" + at_head)
        if page.startswith("examples/") and not (here / "my-input.json").exists():
            shutil.copy(here / "examples/01-add-and-budget/input-1.json", here / "my-input.json")
        out = start("docs/start/first.json") if page.endswith("/RECORD.md") else ""   # "after you have run first.json"
        blocks = re.findall(r"^```(\w*)\n(.*?)^```$", text[page], re.S | re.M)
        if re.match(r"examples/\d", page): blocks.sort(key=lambda b: b[0] != "sh")   # there the command stands last
        for kind, block in blocks:
            if kind == "sh": out = "".join(type_in(x) for x in block.splitlines() if not x.startswith("sudo "))
            elif kind == "json" and '"batch"' in block:
                (here / "my.json").write_text(block, encoding="utf-8"); said("Result: 6" if page.endswith("LONG-LOOPS.md") else "⟨0,3⟩", type_in("python3 reference/ocaml/linux-quickstart.py ../loom-linux run my.json"))
            elif re.match(r"(Result|Stopped|No rule fits|Ended):|line  step|\d\d-|\{", block):
                if page.endswith("WRITE.md"): out = start("docs/start/first.json", x=12)
                check(re.search(re.escape(block.strip()) + r"(?!\d)", out), page, block, out)
            elif re.match(r" +\d+  add", block):
                start("docs/start/first.json", W=35); out = type_in("python3 docs/start/read_record.py ../loom-linux/record.jsonl"); check(block in out, page, block, out)
            elif kind not in ("text", "json") or "Paid in all:" in block: check(False, page, "nobody compares this block: " + block)
        if page.endswith("/RUN.md"):
            rows = [x.split() for x in type_in("python3 reference/ocaml/linux-quickstart.py ../loom-linux suites").splitlines()]
            said("936 in all", str(sum(int(r[1]) for r in rows if r[-1] == "PASS")) + " in all"); said("13 lines", f"{len(rows)} lines")
            out = start("docs/start/no-solution.json"); said("contradiction.0(⟨⟩)", out); said("6682 work and 455 construction", out)
        if page.endswith("/WRITE.md"):
            said("run it again: 14", start("docs/start/first.json", x=12, W=44), "Result: 14"); out = start("docs/start/times.json"); said("639 work and 55 construction", out); said("gives 42", out, "Result: 42")
        for w, c, says, pw, pc in re.findall(r"^\| (\d+) \| (\d+) \| `(.*?)` \| (\d+) work, (\d+) construction", text[page], re.M):
            out = start("docs/start/first.json", W=int(w), C=int(c)); check(f"{says}\nPaid in all: {pw} work and {pc} construction" in out, page, f"W {w}, C {c}: {says}", out)
        if page.endswith("03-recursive-sum/README.md"):   # a stop inside the subject of a case_of: a line without a price follows it
            (here / "my-input.json").write_text('{"data":100,"grant":{"W":1000,"C":200}}', encoding="utf-8")
            stop = type_in("python3 examples/run.py 03-recursive-sum --input my-input.json"); said("the run stops", stop, "Stopped: work ran out")
        inputs = len(list((REPO / page).parent.glob("input-*.json"))) if re.match(r"examples/\d", page) else 0
        rows = re.findall(r"^\| \[((?:input|wires)-\d+\.json)\].*?\| `(.*?)` \| (.*?) \|$", text[page], re.M) if inputs else []   # the shelf
        check(sum(r[0].startswith("input") for r in rows) == inputs, page, f"{inputs} inputs, but not as many rows")
        for inp, says, paid in rows:
            row = next((x for x in out.splitlines() if f" {inp} " in x), "")
            check(f" | {says}" in row and f" | {paid} | " in row and row.endswith("MATCH"), page, f"{inp}: {says}, {paid}", row)
        if page.endswith("/RECORD.md"):   # then the page on the run sheet
            page = "docs/start/RUN-SHEET.md"; text[page] = (REPO / page).read_text(encoding="utf-8")
            for kind, block in re.findall(r"^```(\w*)\n(.*?)^```$", text[page], re.S | re.M):
                if kind == "sh": out = "".join(type_in(x) for x in block.splitlines())
                else: check(block.strip() in out, page, block, out)
print("\n".join(bad)); print(f"{good} as printed, {len(bad)} not"); sys.exit(1 if bad else 0)
