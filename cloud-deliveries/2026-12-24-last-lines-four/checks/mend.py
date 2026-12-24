"""mend.py TREE : my mends, each at one place of the tree after patch 8"""
import sys,pathlib
T=pathlib.Path(sys.argv[1])/"compiler/m2"
def put(f,*pairs):
    p=T/f; t=p.read_bytes().decode()
    for a,b in pairs: assert t.count(a)==1,(f,t.count(a),a); t=t.replace(a,b)
    p.write_bytes(t.encode())
put("editions/E4/EDITION.md",
 ("The first gives exit 2 and no line. Table","The first gives exit 2 and no line of a record. Table"),
 ("A line begins at the start of the stream or after an LF.","A line begins at the start of the stream or after an LF, and its bytes are compared: with a capital letter, with a blank or a byte order mark before the word, or in UTF-16 it doesn't count."),
 ("whatever words stand on standard error.","whatever words stand on standard error. Nor does any exit other than 0 and 2, also where a refusal is due."))
put("editions/E4/tests/README.md",
 ("The last three are what the evaluator of this repository and the one in `contrib/evaluator-rust` have always written.","The last three are older: the evaluator of this repository begins each refusal with `program:`, and the one in `contrib/evaluator-rust`, which knows edition 3 alone, begins most of its own with `document:` or `reader:`."),
 ("ended with exit 2 without the line of a refusal, or wrote","ended with exit 2 without the line of a refusal, refused the document with another exit than 2, or wrote"))
p=T/"editions/E4/tests/SET.tsv"; out=[]; n=0
for l in p.read_bytes().decode().split("\n"):
    r=l.split("\t")
    if r[0].startswith("row-"):      # the table of E4-b has the seventeen new rows alone, and a stop from outside stands in E4-e
        assert r[4]=="E4-b, Table E4-b, prices"; r[4]="E4-e, Interruptions" if r[0].rsplit("-",1)[1] in ("before","hold","commit") else "E3-b, Charges and timing"; n+=1
    out.append("\t".join(r))
assert n==82; p.write_bytes("\n".join(out).encode())
put("development/broken_off_test.py",
 ('''b"program: x at /pool\\n", WRONG),\n''','''b"program: x at /pool\\n", WRONG),
    ("nothing, exit 2, the word document", b"", 2, b"document: x\\n", WRONG),
    ("nothing, exit 2, the word reader", b"", 2, b"reader: x\\n", WRONG),
    ("nothing, exit 2, a capital letter", b"", 2, b"Refused: x\\n", OPEN),\n'''))
put("development/a1_frames.py",
 ('"a1_carry", "a1_lost"))}','"a1_carry", "a1_lost", "a1_bind", "a1_move"))}'),
 ('''            ("a refused release in the body that goes on",''','''            *(("a refused %s that goes on" % h, ask("definition_1", put(one, "?a1_step 5", *unheard(h + " 5"), "?a1_step 5"), planned), gone_on) for h in ("a1_open", "a1_bind", "a1_move")),
            ("a refused argument that goes on", ask("definition_1", put(one, "?a1_receive", *unheard("a1_receive")), planned), gone_on),
            ("a refused release in the body that goes on",'''))
put("development/writer_refusal.py",
 ('''        (F, ruled([dict(patterns=5, body="a")]),''','''        *((F, ruled([rule]), "Choice form of a rule", "Subject root or list of rules") for rule in (dict(patterns=[["var", "v"]]), dict(patterns=[["var", "v"]], body="a", more=0))),
        (F, ruled([dict(patterns=5, body="a")]),'''))
put("editions/E4/tests/run_test.py",('"Refused: x", "refused")','"Refused: x", "refused : x", "refused")'))
put("development/broken_off_test.py",
 ('''    def test_words_beside_the_right_record(self):''','''    def test_the_selected_visit_and_no_later_one(self):
        """The start selects visit 2 of a site; with 1 in its place stream_compare.py has to keep the first of the two paid events."""
        start, lines = json.loads(DOCUMENTS[SELECTED], parse_int=str), RECORDS[SELECTED].splitlines(True)
        start["selection"][2] = "1"
        ending = K.S.Ending(start, "ordinary")
        self.assertEqual([ending.take(x) for x in lines[:-1]], [None] * (len(lines) - 1))
        self.assertEqual([json.loads(ending.picked)[x] for x in ("definition", "occurrence", "visit")], [*start["selection"][:2], 1])

    def test_words_beside_the_right_record(self):'''))
