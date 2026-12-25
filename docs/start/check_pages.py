#!/usr/bin/env python3
"""Type every command printed on the visitor pages into an empty folder, on Linux, and compare what comes out
with what the pages print. The clone is made from this repository as it stands on the disk; `sudo` lines are left out.
Not looked at: the browser, and the "Try" lines of the shelf. usage: python3 docs/start/check_pages.py"""
import json, pathlib, re, shutil, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[2]
PAGES = ["README.md"] + [f"docs/start/{n}.md" for n in ("RUN", "WRITE", "LONG-LOOPS", "RECORD", "MESSAGES", "ENDINGS", "SHEET", "MODEL")] + ["examples/README.md"]
PAGES += [p for n in ("YOUR-OWN", "COMPILE", "EDITION-4", "NEGATIVE", "FRACTIONS", "PATTERNS") if (REPO / (p := f"docs/start/{n}.md")).exists()]     # pages that may be missing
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
        check(p.returncode == (5 if "run-note.py run " in line else 0), page, line, p.stdout + p.stderr); return p.stdout + p.stderr     # a run without its list never ends with 0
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
            if kind == "sh" and all(x.endswith(" --cap") for x in block.splitlines()): [type_in(x) for x in block.splitlines()]      # runs nothing: compared below
            elif kind == "sh": out = "".join(type_in(x) for x in block.splitlines() if not x.startswith("sudo "))
            elif kind == "json" and '"batch"' in block:
                (here / "my.json").write_text(block, encoding="utf-8"); said("Result: 6" if page.endswith("LONG-LOOPS.md") else "⟨0,3⟩", type_in("python3 reference/ocaml/linux-quickstart.py ../loom-linux run my.json"))
            elif re.match(r"(Result|Stopped|No rule fits|Ended):|line  step|\d\d-|\{", block):
                if page.endswith("WRITE.md"): out = start("docs/start/first.json", x=12)
                check(re.search(re.escape(block.strip()) + r"(?!\d)", out), page, block, out)
            elif re.match(r" +\d+  add", block):
                start("docs/start/first.json", W=35); out = type_in("python3 docs/start/read_record.py ../loom-linux/record.jsonl"); check(block in out, page, block, out)
            elif kind not in ("text", "json") or "Paid in all:" in block: check(False, page, "nobody compares this block: " + block)
        if page.endswith("21-colours/README.md") and "How much to allow" in text[page]:   # enough for the evidence of the page, not for a row that is far too long
            for more, says in ((0, "Result: 1"), (1 << 4000, "Stopped: construction ran out")):
                d = json.loads((here / "examples/21-colours/input-1.json").read_text(encoding="utf-8")); d["data"][2][0] |= more; d["grant"] = {"W": 56013, "C": 3797}
                (here / "my-input.json").write_text(json.dumps(d), encoding="utf-8"); said("| 10, 4 | 56013 | 3797 |", type_in("python3 examples/run.py 21-colours --input my-input.json"), says)
        for name, prices in (("10-pell-least-solution/edition-4", ((None, 5735, 396), ("examples/10-pell-least-solution/d-109.json", 107563, 7678))), ("23-refutation", (("block", 5354, 366),)), ("25-never-negative", (("block", 11884, 1030),))):
            if page != f"examples/{name[:2]}{page[11:]}" or "How much to allow" not in text[page]: continue      # the caps that the page works out
            for inp, w, c in prices:
                if inp == "block": inp = "my-input.json"; (here / inp).write_text(re.search(r"^~~~json\n(.*?)^~~~$", text[page], re.S | re.M)[1], encoding="utf-8")
                cap = type_in(f"python3 examples/run.py {name} --cap" + (f" --input {inp}" if inp else ""))
                check(f"at most {w} work and {c} construction" in cap and str(w) in text[page] and str(c) in text[page], page, f"a cap of {w} and {c}", cap)
        if page.endswith("/RUN.md"):
            rows = [x.split() for x in type_in("python3 reference/ocaml/linux-quickstart.py ../loom-linux suites").splitlines()]
            said("936 in all", str(sum(int(r[1]) for r in rows if r[-1] == "PASS")) + " in all"); said("13 lines", f"{len(rows)} lines")
            out = start("docs/start/no-solution.json"); said("contradiction.0(⟨⟩)", out); said("6682 work and 455 construction", out)
        if page.endswith("/NEGATIVE.md"):
            out = type_in("python3 docs/start/signed_check.py 100"); check(" as Python says, 0 not" in out, page, "the ten definitions against Python", out)
            copied = json.loads((here / "docs/start/signed.json").read_text(encoding="utf-8"))["program"]["definitions"]["main"]["sites"]
            shown = re.findall(r'"(\w+)": (\[.*?\])(?=, "\w+":|,?$)', next(b for k, b in blocks if k == "json").split("\n", 1)[1], re.M)
            check(len(shown) == 4 and all(copied.get(k) == json.loads(v) for k, v in shown), page, "main as it is shown", str(shown))
        if page.endswith("/FRACTIONS.md"):
            out = type_in("python3 docs/start/fractions_check.py 60"); check(" as Python says, 0 not" in out, page, "the nine definitions against Python", out)
            copied = json.loads((here / "docs/start/fractions.json").read_text(encoding="utf-8")); shown = [json.loads("{" + b.strip().rstrip(",") + "}") for k, b in blocks if k == "json"]
            check(len(shown) == 2 and all(copied["pool"].get(k) == v for k, v in shown[0].items()) and shown[1] == {"main": copied["program"]["definitions"]["main"]}, page, "pool and main as they are shown", str(shown))
        if page.endswith("/WRITE.md"):
            copied = json.loads("{" + next(b for k, b in blocks if '"larger"' in b) + "}")   # the two definitions to copy, called on a pair
            for name, x, y, says in (("larger", 5, 9, "9"), ("larger", 9, 5, "9"), ("larger", 7, 7, "7"), ("larger", "empty", 5, "option.0(⟨⟩)"), ("less", 5, 9, "truth.1(⟨⟩)"),
                                     ("less", 9, 5, "truth.0(⟨⟩)"), ("less", 7, 7, "truth.0(⟨⟩)"), ("less", 5, "empty", "option.0(⟨⟩)")):
                d = json.loads((here / "docs/start/first.json").read_text(encoding="utf-8")); d["grant"] = {"W": 1000, "C": 100}; d["admissions"]["input"] = "mine"
                d["pool"] = {"zero": 0, "one": 1, "empty": ["tuple", []], "false": ["case", "truth", 2, 0, "empty"], "true": ["case", "truth", 2, 1, "empty"], "none": ["case", "option", 2, 0, "empty"],
                             "m": 5, "n": 9, "k": 7, "mine": ["tuple", [{5: "m", 9: "n", 7: "k"}.get(v, v) for v in (x, y)]]}
                d["program"]["definitions"] = {name: copied[name], "main": {"parameters": ["x"], "root": "c", "sites": {"c": ["call", name, ["p", "q"]],
                    "p": ["get", "x1", "i0"], "q": ["get", "x2", "i1"], "x1": ["local", "main.x"], "x2": ["local", "main.x"], "i0": ["literal", "zero"], "i1": ["literal", "one"]}}}
                (here / "my.json").write_text(json.dumps(d), encoding="utf-8"); out = type_in("python3 reference/ocaml/linux-quickstart.py ../loom-linux run my.json")
                check(f"Result: {says}\n" in out, page, f"{name} of {x} and {y}: {says}", out)
            said("run it again: 14", start("docs/start/first.json", x=12, W=44), "Result: 14"); out = start("docs/start/times.json"); said("639 work and 55 construction", out); said("gives 42", out, "Result: 42")
        for w, c, says, pw, pc in re.findall(r"^\| (\d+) \| (\d+) \| `(.*?)` \| (\d+) work, (\d+) construction", text[page], re.M):
            out = start("docs/start/first.json", W=int(w), C=int(c)); check(f"{says}\nPaid in all: {pw} work and {pc} construction" in out, page, f"W {w}, C {c}: {says}", out)
        if page.endswith("/LONG-LOOPS.md"):   # what an entry costs, small and of 40 digits
            for many, digits, low, high in ((4, 1, 95, 110), (40, 1, 135, 155), (4, 40, 750, 1000), (40, 40, 750, 1000)):
                d = json.loads((here / "docs/start/sum-4.json").read_text(encoding="utf-8")); entries = [10 ** (digits - 1) * 7 + i for i in range(4)] if digits > 1 else [0, 1, 2, 3]
                if digits > 1: d["pool"].update({f"e{i}": v for i, v in enumerate(entries)})
                d["pool"]["list"] = ["tuple", [(f"e{i % 4}" if digits > 1 else ("zero", "one", "two", "three")[i % 4]) for i in range(many)]]; d["grant"] = {"W": 10 ** 6, "C": 10 ** 5}
                (here / "my.json").write_text(json.dumps(d), encoding="utf-8"); out = type_in("python3 reference/ocaml/linux-quickstart.py ../loom-linux run my.json")
                each = int(re.search(r"(\d+) work", out)[1]) / many; check(low <= each <= high, page, f"{many} entries of {digits} digits: {low} to {high} work for each", f"{each} {out}")
        if page.endswith("02-larger-number/README.md"):   # the extra price for equally many digits, by the price list
            for x, y in ((6, 6), (4, 6), (9, 6)):
                (here / "my-input.json").write_text('{"data":%d,"grant":{"W":1000,"C":200}}' % x, encoding="utf-8"); mine = type_in("python3 examples/run.py 02-larger-number --input my-input.json")
                a = x.bit_length(); want = 4 + a + 3 + 4 + 4 * (2 * (a + 3 + 2)).bit_length() + (6 if a == 3 else 0); said("40 work. Of these, 6 are extra", mine, f"{want} work")
        if page.endswith("/PATTERNS.md"):   # its table: each file with two inputs; the first must be the one in the file. And each line of JSON must stand in its file
            seen, paid, folder = {}, {}, here / "docs/start/patterns"
            def pooled(pool, v):   # the name of a value in the pool, put there if it is missing
                entry = v if isinstance(v, int) else ["tuple", [pooled(pool, x) for x in v]]
                name = next((k for k, x in pool.items() if x == entry), f"mine{len(pool)}"); pool[name] = entry; return name
            for name, given, says, pw, pc in re.findall(r"^\| `(.*?)` \| `(.*?)` \| `(.*?)` \| (\d+) work, (\d+) construction \|$", text[page], re.M):
                d = json.loads((folder / name).read_text(encoding="utf-8")); value = json.loads(given.replace("⟨", "[").replace("⟩", "]")); was = d["admissions"]["input"]
                d["admissions"]["input"] = pooled(d["pool"], value); check(name in seen or d["admissions"]["input"] == was, page, f"{name}: the first input isn't the one in the file")
                seen[name] = seen.get(name, 0) + 1; paid.setdefault(name, pw); (here / "my.json").write_text(json.dumps(d), encoding="utf-8")
                out = type_in("python3 reference/ocaml/linux-quickstart.py ../loom-linux run my.json"); check(f"Result: {says}\nPaid in all: {pw} work and {pc} construction" in out, page, f"{name} with {given}: {says}, {pw}, {pc}", out)
            files = sorted(f.name for f in folder.glob("*.json")); check(sorted(seen) == files and set(seen.values()) == {2}, page, f"two rows for each of {len(files)} files", str(seen))
            for part in re.split(r"^## ", text[page], flags=re.M):
                for name in re.findall(r"\(patterns/(.*?)\)", part):
                    whole = re.sub(r"\s", "", (folder / name).read_text(encoding="utf-8"))
                    for block in re.findall(r"^```json\n(.*?)^```$", part, re.S | re.M):
                        for line in block.splitlines(): check(re.sub(r"\s", "", line).rstrip(",") in whole, page, f"{name} has no {line}")
            for name, words in (("10-check.json", "Checking one place costs {} work"), ("08-first-hit.json", "pattern 8 costs {} for")): check(words.format(paid.get(name)) in text[page], page, f"{name}: {words.format(paid.get(name))}")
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
