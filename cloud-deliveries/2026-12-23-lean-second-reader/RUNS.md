# Builds, the repaired reader, both sides, and dot/0424

## 2 · Build and axioms

SOURCE. Lean 4.34.0, commit 293d5d0c0c3f3dded4688b3ccd6a33939ac5102b: here the **release** archive could be downloaded (SHA-256
caaa98356098c85dc0fcbbd28e1ec66f39eb6551829972b752ff20e1286b646b), so this is the released binary that the author couldn't get. No build from source was needed.

| | Theorems | Build from nothing | Kernel again |
|---|---|---|---|
| PROOFS.patch on 93fdc265 | 1260 | no warning, 192 s | 30 files pass |
| `ALL.patch` on a clean export of 93fdc265 | 1268 | no warning, 86 s with the machine to itself | 30 files pass |

`logs/axioms.txt` lists what each of the 439 theorems with a place in the text rests on: 20 on nothing, 135 on propext, 172 also on Quot.sound, 112 also on Classical.choice. Nothing else
occurs: no `sorry`, no added axiom, no `native_decide`. (It was printed before three examples were added to Checks.lean; examples aren't in it.) After part 2 alone and after parts 2 and 3
all four checks pass too. The folder's own planted faults: 37 of 37 noticed, control passes (`logs/faults.txt`).

## 4 · The reader

**Cause** (SOURCE). Not Decode.lean: `Main.lean` read the file with `IO.FS.lines`. That function makes a `String` of any bytes and puts U+FFFD where they aren't
UTF-8, so the reader never saw the fault. CHOICES.md 17 said that such a file stops `e3run` as a whole; that was wrong too.
**Repair.** The file is read as bytes and cut into lines. `Decode.documentOfBytes` refuses what isn't UTF-8 (Lean's own strict check) and gives the rest to the reader, which is
unchanged. Its promise stands in the comment, and `documentOfBytes_ok` proves its core: what is read is a text whose UTF-8 form is these very bytes. No theorem was changed.
Check 4 now puts 24 wrong and 10 right forms into a document, U+FFFD itself among the right ones, so that "refuse every U+FFFD" doesn't pass as a repair.

**Runs** against the evaluator built from 93fdc265 (OCaml 4.14.1, Linux; not the recorded Windows image), both observers:

| Documents | main | repaired |
|---|---|---|
| the 320 with the 110 of final.patch | 6 differ: the four, and two more of the 110 with the same cause | 0 of 430 |
| 2,800 drawn programs, 51,419 events (`tools/draw.py`, seeds 11 to 14) | NOT RUN | 0 |
| 3,000 documents with a few bytes changed (`tools/fuzz.py`) | 241 of the first 1,500 | 0 |
| the 132 of the folder | 0 | 0 |

- The stored answers of the set hold for today's evaluator as well: 430 ran, 0 failed. The set was sealed for the page of f2d9b048, so I laid that page beside it; for today's page it must be sealed again.
- The comparison can fail: with one unit more on every *second* visit of `get.outside` the drawn programs found it at 9 of 700, while the 430 and the 132 documents did **not**.
- A line feed in a document becomes a tab for `e3run`, which takes one document per line.

**What both sides speak about:** for each paid event its place and visit, row, price, balances after it, names of the operands, and the name and key of what it formed or chose; the end with result or
failure, cut (kind, phase, request, deficits, width bounds) or interruption; the accesses of the projection; the linked-exact sample; for refusals, one or how many grounds.
**What Lean leaves out:** every line between events (a record of the edition has them for let, analysis and rules); of an event line, activation, pending arguments, origins, holds, digit reads and fragments except
what gives the row; the start context; the words, place and category of a refusal. So "a refusal" agrees even if the two sides refuse for different reasons. The row isn't in a record: `compare.py` works it out, so a mistake there would
have to match one in Lean. Limits stay outside: 8,000,000 bytes, storage, and shared values, which Lean walks as trees.

## 5 · dot/0424 (data from outside, not reviewed before)

**The theorem** `return_enters_body` is right: it builds here on main, from propext and Quot.sound. It says that a run which returned has paid the entry and is from there the run of the body. Worth taking
in, but in a stronger form that costs no more: `runs_iff_body` holds in both directions and for every end, and `finished_enters_body` includes failure. The contributor's statement follows from it in one line
(SOURCE, checked). It is a small step: that the rules suffice for every finished run stays open, as the contributor says too.

**Its runs** agree with mine: the four documents, and no other difference. Two things to know: the 2,000 drawn programs were compared with *stored* bytes of an earlier delivery, and 45 answers only as "refused".

**The page** (MATHEMATICIAN.md) is honest on the whole. Sentences that promise too much:
- **14** "The three worked model programs compute sum, gcd and search at proved logical prices": on which inputs, in which coding, and only without an interruption. As it stands one takes it for every input and every run.
- **17 and 18** "matches", "agree": it doesn't say that the other side is stored answers, not the evaluator of the day.
- **10** "With typed admission": `admitted` is less than what the edition asks before entry.
Lines 2, 14, 16 and 18 are out of date after this patch (theorems, programs, the converse, the four documents). PROPOSED: don't take the page in; THEOREMS.md and README.md say the same with more care.
