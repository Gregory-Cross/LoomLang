"""repair.py SET : puts the proposed repairs into a copy of the set; each old text must stand there once."""
import sys
from pathlib import Path
here = Path(sys.argv[1])
def change(name, *pairs):
    t = (here / name).read_bytes().decode()
    for old, new in pairs:
        assert t.count(old) == 1, (name, t.count(old), old)
        t = t.replace(old, new)
    (here / name).write_bytes(t.encode())
# 1. a check that ran nothing and ended with exit 0 counted as good
change("seal.py", ('''        for name, (code, said) in answers.items():
            good = code == 0 or name == "cases" and code == 3 and without is not None      # 3: this system can't run those for compiled programs
''', '''        for name, (code, said) in answers.items():
            ends = dict(sentences=r"[1-9]\\d* different sentences: .*; 0 bound sentences are gone", cases=r"[1-9]\\d* cases, 0 wrong, \\d+ not run").get(name, r"NOT A PASS: .*" if trial or name.startswith("compiled") else "PASS, renamed" if "renamed" in name else "PASS")
            whole = re.fullmatch(ends, said.strip().split("\\n")[-1])      # exit 0 alone may mean that it ran nothing
            good = code == 0 or name == "cases" and code == 3 and without is not None      # 3: this system can't run those for compiled programs
'''), ('''            if not good:
                wrong.append(''', '''            if not good or not whole:
                wrong.append('''),
# 2. a changed heading, order or link was named only if no sentence had changed too
('''def told(argv, cwd):''', '''def beside(old, new):
    """What changed on the page that no row of sentences.jsonl can show."""
    pages = [raw.decode("utf-8").replace("\\r\\n", "\\n") for raw in (old, new)]
    a, b = ([key for key in sentences.sentences(p)] for p in pages)
    both = set(a) & set(b)
    looks = {"the headings": lambda p: [x for x in p.split("\\n") if x.startswith("#") or x.strip() in sentences.HEADS], "the targets of links": lambda p: re.findall(r"\\]\\([^)]*\\)", p)}
    return [what for what, f in looks.items() if f(pages[0]) != f(pages[1])] + ["the order of the sentences, or how often one stands there"] * ([x for x in a if x in both] != [x for x in b if x in both])


def told(argv, cwd):'''), ('''    print("documents", before.get("documents"), "->", top["documents"])
''', '''    try:
        quiet = beside(git("cat-file", "blob", "%s:%sEDITION.md" % (before["page_commit"], E3)), files["EDITION.md"])
    except (Refused, KeyError):
        quiet = ["nobody knows what, since the page of the seal before isn't here"]
    if quiet:
        print("CAREFUL: beside its sentences the page changed in: %s. Read its difference" % "; ".join(quiet))
    print("documents", before.get("documents"), "->", top["documents"])
'''))
# 3. `check` didn't say why the set was sealed, so nor that compiled programs weren't run; 4. a final seal with open points could pass
change("run.py", ('''        print("made for the page of commit %s" % suite["top"]["page_commit"])
''', '''        print("made for the page of commit %s" % suite["top"]["page_commit"])
        print("sealed because: %s" % suite["top"]["why"])
'''), ('''    return dict(expected=expected, documents=documents, records=records, compiled=compiled, sentences=sentences, top=top, placed=placed, open=strict(files["open.json"]))''',
'''    points = strict(files["open.json"])
    need(top["trial"] or points == [], "a final seal, but open.json still lists a point")
    return dict(expected=expected, documents=documents, records=records, compiled=compiled, sentences=sentences, top=top, placed=placed, open=points)'''))
change("cases.py", ('''        for q in (self.set, *self.set.rglob("*")):            # the folder here may be one that can only be read
            q.chmod(q.stat().st_mode | (0o700 if q.is_dir() else 0o600))
''', '''        for q in (self.set, *self.set.rglob("*")):            # the folder here may be one that can only be read
            q.chmod(q.stat().st_mode | (0o700 if q.is_dir() else 0o600))
        (self.set / "open.json").write_bytes(b"[]\\n")         # a copy counts as finally sealed
'''), ('''    def seal(self, kind="trial", change=lambda e3: None, commit="HEAD"):''', '''    def seal(self, kind="trial", change=lambda e3: None, commit="HEAD", program=None):'''),
('''commit, str(self.player({}, real=False)), "a case"''', '''commit, program or str(self.player({}, real=False)), "a case"'''),
('''@case("sealing for a commit that isn't there", 1, "REFUSED")''', '''@case("a set sealed as final by hand while points are open", 2, "open.json still lists a point")
def _(p):
    (p.set / "open.json").write_bytes(b'["somebody must still read this"]\\n')
    p.reseal(True)
    return p.evaluator(p.answers())


@case("sealing: cases.py ends with exit 0, but no case ran", 1, "cases ends with exit 0", linux=True)
def _(p): return p.seal(program="/bin/false")                 # `repository` puts such a cases.py there


@case("sealing: what no row of sentences.jsonl shows is named", 0, "[] ['the headings'] ['the targets of links'] ['the order of the sentences, or how often one stands there']")
def _(p):
    page = """# E3 · Page\\n## E3-b · Charges\\nOne pays. Two [pays](a.md).\\n"""
    others = page, page.replace("Charges", "Charges. A literal is free"), page.replace("a.md", "b.md"), page.replace("One pays. Two [pays](a.md).", "Two [pays](a.md). One pays.")
    return p.tool("-c", "import sys; sys.path.insert(0, '.'); import seal; print(*(seal.beside(%r.encode(), x.encode()) for x in %r))" % (page, others))


@case("sealing for a commit that isn't there", 1, "REFUSED")'''))
