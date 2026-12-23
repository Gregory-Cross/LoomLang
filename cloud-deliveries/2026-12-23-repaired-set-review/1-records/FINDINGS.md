# Part 1 · Records of the 125 new documents, read blind

**Verdict (INFERENCE).** The stored answers of all 125 new documents are what the page and the owner's decision on names ask for, under both observers. I found no wrong record, no wrong ending, no wrong count and no wrong byte. One member (`primitive.route`) isn't fixed by the page in one case; there the set follows the reference evaluator. Four file names say more than their documents show.

## Facts

How it was done: `desk.py` was written from the page, the contract and PROGRAM-INPUT.md, and frozen (FREEZE-A.txt) before any record was open. Then the 196 stored records of the old documents were opened to learn names of members; second freeze (FREEZE-B.txt). Then the set was opened. No evaluator was run or read.

| Stage | Result over the 250 answers (125 documents, 2 observers) |
|---|---|
| Freeze A, reports and refusals | 134 of 134 agree: 20 reports byte for byte, 114 refusals by ending, exit and byte |
| Freeze A, runs | 116 of 116 agree in every fact that A fixed. 22,668 facts compared, 22,668 equal (`compareA.py`, written after the set was open; it only maps my names to theirs) |
| Freeze B, whole bytes | 248 of 250 agree: 134 of 136 records byte for byte, 114 refusals |
| After one correction | 250 of 250: 136 records byte for byte and by SHA-256, 114 refusals |

- Controls of the program: the 38 trials of byte-cases.json agree (at A). All 163 old documents agree: 196 records byte for byte, 130 refusals. Over the whole set of 288: 332 records byte for byte, 244 refusals with ending, count and byte. The old records served at B to correct my program, so for them this is a weaker control. The old refusals weren't used for that.
- Refusals: the four bytes 11, 108, 277 and 523 of the five new reader refusals are the page's (108 twice). No new document has several grounds. The 28 stored counts of the old documents (15 documents) are right.
- Test of the comparison: 19 changes planted in the stored set, one at a time, 19 found, each alone and at its place (plants.txt). In 11 of them the stored hash was changed along with the record, so only my own record could find it. `compareA.py` found 2 of 2.
- The stored hash equals the hash of the stored record in all 332, and the document hashes fit.

### The one difference
`stop-hold-in-a-wrong-kind`, both observers, line 3: `primitive.route` is "unreached" in the set, "wrong-kind" in my freeze B.
SOURCE: E3-e says of a stop at the hold only "retain the normal funded prefix through full hold, including arithmetic work hold and sizing where applicable". No page names the member `primitive` or its route. At an add of two naturals the route at the hold is "natural-add", at a compare it is "unreached" (old records).
INFERENCE: nobody is wrong by the page. I took the stored value. The value differs between forms for no reason that a page gives. PROPOSED: one sentence in the page, or leave the member to the reference by name.

### Where I corrected myself at stage B
1. Labels other than K0 and H0 are refused (owner's decision, overlooked at A). No new document is concerned.
2. A value that a call returns names the call's Commit alone, also when the body ends in a bare none. Contract A10 says so; my reading at A was wrong. No new document is concerned.

### What the page doesn't give
Most names and shapes inside a `private-event` line. SILENT-MEMBERS.md lists them with the old record that taught each. A reader with the page alone can work out every number, name, order and ending, but can't write the bytes. INFERENCE: for those names the set's authority is the reference evaluator, not the page.
The page's text on names ("A hit keeps the name and records interned true") contradicts the decision, as the brief says. 50 of the 250 answers (25 documents) differ between today's rule and the decided one.

### File names that claim more than the document shows
1. `a-failure-passes-every-kind-of-place`: it shows six places (operand of length, first operand of get, let initializer, case payload, call argument, first operand of compare). It doesn't show a tuple field, the subject of an analysis, a second operand, a let body, a callee's body or an arm. `a-failure-ends-everything-without-a-cut` (old) has the field, the subject and the second operand of add. Together they still lack the index of get, a let body, a callee's body and an arm or else.
2. `a-tuple-dies-with-the-get-or-length-that-takes-it`: no line of the record shows a death or a release. The document can test that only on a compiled program with its own cleanup evidence.
3. `one-formed-value-twice-in-a-tuple-a-case-and-a-call`: the case holds one payload. The value stands twice in the tuple below the case, not in the case.
4. `a-formed-case-shares-no-name`: it shows two equal formed cases, and a formed none beside the installed none. The equal entry `c` of its pool isn't rooted, so it isn't installed and no name is there to share. A formed case that equals a rooted case stands in two old documents.
Not a wrong name, but the words of the refusal mislead: `reserved-grounds-have-a-bound` stops on 100,000 grounds, and the stored words speak of "100000 entries". The words of `parameter-has-not-the-name-of-a-site`, and of the other name faults, quote the name and don't give the reason. `there-is-no-reading` and `there-is-no-statement` are refused with words of the old routes. Every other stored text gives my reason.

## Open
- No document of the 288 forms by compare an `order` case that equals a rooted case of the document, and none forms `option.0` of the empty tuple while none stands in the document as a root (`coverage.py`). The decision on names covers both. PROPOSED: two small documents.
- NOT RUN: any evaluator, the compiled programs, run.py and seal.py (other parts).

## Files
desk.py (final), desk-A.py (freeze A), desk-B-to-final.diff (reversed on desk.py it gives freeze B), runall.py, runB.py, compare.py, compareA.py, plants.py and plants.txt, bytecases.py, coverage.py, FREEZE-A.txt, FREEZE-B.txt, silent-A.md, changes-B.md, SILENT-MEMBERS.md, answers-A.jsonl.gz, answers-final.jsonl.gz.
Run: `python3 -B runB.py DOCUMENTS out.jsonl`, then `python3 -B compare.py out.jsonl expected.jsonl records-decided.jsonl.gz DOCUMENTS`.
