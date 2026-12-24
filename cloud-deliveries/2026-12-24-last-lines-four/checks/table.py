"""table.py REPO FORE FINAL OUT : the difference file by file with my verdicts. It stops if a file of the difference has no verdict, or a verdict no file."""
import subprocess,sys
R,A,B,out=sys.argv[1:]; g=lambda *a:subprocess.run(["git","-C",R,*a],capture_output=True,text=True,check=True).stdout
m,d,e,i,o,l="compiler/m2/","compiler/m2/development/","compiler/m2/editions/E4/","compiler/m2/integration/","reference/ocaml/","reference/lean/E4/"
RD,GEN="read","made again"
V={
m+"a1_compare.py":(RD,"right. The rule sits in one place, `REFUSES`, and older profiles never reach it; `own_end` fixes every byte after an own stop. One gap in tests: `document:`, `reader:` and capitals (mend 4)"),
d+"stream_compare.py":(RD,"right: the same `REFUSES` and `own_end`, imported. The selected visit was in no test (mend 4)"),
d+"stream_compare_test.py":(RD,"right: a refusal now says so"),
d+"broken_off_test.py":(RD,"right. The rows agree with E4-e and E4-f, read one by one; my 37 edge cases besides"),
m+"machine/check_image.py":(RD,"right: the path splits at each answer, and after a no only the cleanup may follow. Three of the helpers in `ASKED` were in no test (mend 5)"),
d+"a1_frames.py":(RD,"right; mend 5 adds four cases"),d+"a1_hand.py":(RD,"right"),d+"a1_jumps.py":(RD,"right"),
m+"machine/a1_emit.py":(RD,"right: only what stopped the writer changes, and older profiles keep their words"),
m+"machine/a2_subject.py":(RD,"right. A rule without body, or with a member more, was in no test (mend 3)"),m+"machine/calls.py":(RD,"right"),
d+"writer_refusal.py":(RD,"right; mend 3 adds two cases"),
m+"runtime/a1_runtime.c":(RD,"right: under `LOOM_A4` alone; `refused:` only with status invalid"),
i+"child.c":(RD,"right, with one remark: an offer cut or written wrongly by its maker says `refused:` too (REFUSALS.md)"),
i+"p2_e4_test.py":(RD,"right: one wire more"),
d+"a4_ends.py":(RD,"right"),d+"a4_ends.json":(GEN,"`--reference` and the images give them; the two of `spent-shl` came from the images alone, the evaluator NOT RUN (7 minutes each)"),
d+"a4_storage.py":(RD,"right"),d+"a4_storage.json":(GEN,"all 64 by the evaluator"),d+"a4_texts.py":(RD,"right: 64 texts, 58 to refuse"),
d+"a4_set.py":(RD,"right"),d+"a4_set.json":(GEN,"by `set/make.sh`, byte for byte; `a4_set.py` ends as INSTALL says"),
d+"plan_runs.py":(RD,"three counts of drawn runs. They follow the price of a product. `trees` and `kept` pass; the whole run NOT RUN"),
d+"e3_gaps.py":(RD,"right"),d+"e3_gaps.json":(GEN,"470 cases by the evaluator, 468 runs by images. All 117 reasons read, and each fits its allowance and its stop"),
e+"EDITION.md":(RD,"right, with two gaps: an exit that is neither 0 nor 2, and how the word is compared (mend 2)"),
e+"tests/README.md":(RD,"**one false sentence**: the evaluator in Rust also says `grounds:`, `operand:` and `walk:` (mend 2)"),
e+"tests/run.py":(RD,"right"),e+"tests/run_test.py":(RD,"right; mend 2 adds one word"),
e+"tests/starts.jsonl":(GEN,"by `set/make.sh`, byte for byte; the first 565 are those of the forerunner; 40 answered by hand"),
e+"tests/SET.tsv":(GEN,"byte for byte. **The section is wrong in 74 of the 278 new rows** and could be better in 8 more (mend 2)"),
e+"tests/KEYS.tsv":(GEN,"byte for byte"),e+"tests/SHA256SUMS":(GEN,"right"),
e+"tests/expected.tsv":(GEN,"1,686 rows by the evaluator, 0 differences"),e+"tests/records.jsonl.xz":(GEN,"byte for byte, the 1,130 old records unchanged"),
"docs/design/DECISIONS.md":(RD,"right"),l+"OPERATIONS.md":(RD,"a count, right"),l+"README.md":(RD,"a count, right"),l+"checks/later.py":(GEN,"digest, right"),l+"checks/pins.json":(GEN,"digest, right"),
o+"run.py":(GEN,"digests, by `tools/repin.py`, byte for byte"),o+"src/guard-sites.json":(GEN,"the same"),o+"src/program-sites.json":(GEN,"the same"),
o+"src/driver.ml":(RD,"right"),o+"src/program.ml":(RD,"right: `L` hangs on the mark that a4-pair alone hands over; the 13 suites pass")}
rows=[x.split("\t") for x in g("diff","--numstat","--no-renames",A,B).splitlines()]
miss=[r[2] for r in rows if r[2] not in V]; more=[f for f in V if f not in {r[2] for r in rows}]
assert not miss and not more,(miss,more)
for r in rows:  # a file outside Git's text, or a changed mode, must not hide
    assert r[0]!="-" or r[2].endswith(".xz"),r
assert not [x for x in g("diff","--summary",A,B).splitlines() if "mode change" in x or "delete" in x or "rename" in x]
a=sum(int(r[0]) for r in rows if r[0]!="-"); b=sum(int(r[1]) for r in rows if r[1]!="-")
w=["# The difference, whole","",f"{len(rows)} files, {a} lines more and {b} less, one of them packed. SOURCE: `checks/table.py` takes the list from `git diff` between the two built trees, and stops if a file has no verdict or a verdict no file. No file was deleted, renamed or given another mode.",
"The trees: main `c6ef29ca`, the eleven commits of `three-installs`, then the seven or the eight patches. Each applies without a fault, and the five folder names after each of the eight are those of INSTALL.","","| File | + | − | How | Verdict |","|---|---:|---:|---|---|"]
w+=[f"| `{f}` | {x} | {y} | {V[f][0]} | {V[f][1]} |" for x,y,f in rows]; open(out,"w",encoding="utf-8",newline="\n").write("\n".join(w)+"\n"); print(len(rows),a,b)
