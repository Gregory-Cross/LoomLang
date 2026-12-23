# What a visitor may be told today

Written before the reviewer opened any file of the branch `claude/cloud-2026-12-23-pages-for-newcomers`, apart from its list of file names. Clock: 2026-12-23T11:01:37Z. Read for it, at commit 3208040f034c: the old README, DESIGN.md §0 to §1.5, §14 (the one line on proofs) and the headings, `reference/ocaml/README.md`, `compiler/README.md`, `compiler/m2/OPEN-ITEM.md`, `compiler/m2/editions/E3/EDITION.md` and `QUESTIONS.md`, `playground/README.md`, `docs/about/WHERE-TO-PICK-UP.md`, and the titles of the last 40 commits.

## True, and may be said (SOURCE unless marked)

1. Loom is unfinished. It is a research project of one person who directs AI agents. No human wrote its code or specification. The playground is an outside contribution and that sentence does not cover it.
2. The aim is new mathematics and computer science (SkeinLab); exact reference meaning first, plain compiler second, optimizer last. SkeinLab is an aim: nothing of it can be run here.
3. No written syntax has been chosen. A program is a JSON document, a *start document*, with program, input, grant, choices, schedule and observer.
4. What a program of edition 3 can do: naturals of any size, tuples, cases of declared choices, add, truncated subtract, compare, length, get, let, calls with recursion, analysis, and (profile `a3b-pair`) definitions by rules. **No multiplication, no division, no text, no negative numbers, no input or output, no functions as values, no guards, no loops except by calls.**
5. Every priced step is paid from two balances, work and construction, before it happens. If either is short, nothing is paid for that step and the run stops there. Analysis, let and rule matching are free. The prices are those of the edition, not measured time or memory.
6. Three ways a run ends once it has started: a result, a stop (work, construction, or a scheduled interruption), or an unmatched call. Before the start: a report (one ground) or a diagnostic (document error, or several grounds).
7. The same document gives the same record, byte for byte, on the reference evaluator.
8. The record can be checked step by step against the edition's page. INFERENCE: a check by re-running or by recomputing prices is a check of the run. It is no proof that the program does what its author wanted.
9. Reference evaluator: OCaml, runs. Edition 3 on it is PARTIAL with **author evidence only** (`a3b-pair`). Nothing has full acceptance.
10. Edition 3 itself is marked "PROPOSED · Draft for review", and `QUESTIONS.md` holds closure back.
11. The playground is a second evaluator in JavaScript, with no install and no network. It agreed with the reference on all 200 files of the E3 folder and on the other starts of its table. It shows outcome and priced steps, not the private records. Where it differs from the edition or the reference, it is wrong until shown otherwise.
12. The compiler: M1 (five tiny programs) and A-1a, A-1b (add, subtract, reads, calls, let) have exited at PARTIAL. Later pieces, up to compiled programs of edition 3, are in the code but have **no exit section**. The compiler makes Windows x64 programs and **does not run from a fresh clone**.
13. The recorded build of the reference is for Windows x64 with one fixed OCaml distribution. The same sources build elsewhere through `playground/test/build_reference.py` with an ordinary OCaml. That is not the recorded build.
14. "Nothing is proved in Loom": the two main theorems are owed. INFERENCE: theorems in Lean about a Lean text of edition 3 exist on branches only, so a page in the main text may not count them as published, or must say where they are.
15. MIT license. The previous version is published in another repository.

## Must not be said, or only with its limit

- "Verified", "certified", "proved correct", "secure", "fast", "efficient", "ready", "stable".
- "Checked by independent reviewers" without the scope: the independent reviews cover R2, 47 starts, and named packages of the compiler.
- "Two independent evaluators" without saying that the second follows the first's edition, that two details were taken over from the reference, and that agreement is on finite lists of starts.
- "Any program ends": it ends because the grant is finite and every call costs work, not because the programs are total. With a huge grant a run can take longer than anybody waits.
- "The price is the cost": it is a number fixed by a table.
- "A compiled program gives the same": only measured rows, on Windows, PARTIAL.

## An honest page has to say, near its top

(a) unfinished, one person with AI agents; (b) no syntax, programs are JSON; (c) nothing proved, no full acceptance, edition 3 is a draft; (d) what is missing for real use (no multiplication, text, input or output); (e) which evaluator decides; (f) the compiler can't be run by the visitor; (g) what a checked record does and doesn't show; (h) that names in a record may change (an owner decision on names is not in the evaluator yet, SOURCE: the Lean text's README on its branch).
