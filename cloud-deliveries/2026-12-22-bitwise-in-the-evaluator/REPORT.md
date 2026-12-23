# The bitwise operations in the reference evaluator, and the third text

**Done.** The third text has all 17 corrections. The reference evaluator has `shl`, `shr`, `and`, `or` and `xor` under the new profile a4-pair (patch 1), and also `mul` and `divmod` (patch 2). Its records equal those of `e4.mjs`, the second evaluator, in every one of 134,354 compared runs. All 13 suites of `run.py` give their bound digests after each patch, in the regular and in the probe build.

**Still open**
- Both patches need an independent review: [FOR-THE-REVIEWER.md](FOR-THE-REVIEWER.md). Everything here is the author's evidence.
- **Names.** I left them alone, as asked: under a4-pair equal contents still share a name, and `interned` is still written. The comparison translates the names. When the other change lands, the pins must be made again (`checks/move_pins.py`).
- **Windows.** `REFERENCE_IMAGES` in `run.py` still has the digests of the old images. Only a build with the pinned tools gives the new ones; until then `run.py build` stops at that comparison.
- **For the owner, small:** a paid shift that is wider than an array can be ends with exit 4 and no further line. The text only says that a build names its limits.
- **NOT RUN:** the pinned Windows compiler; the source gate and the written-order scan; `compiler/check_pins.py`, which stops on Linux already at the base; any compiled Loom program; a fresh blind reader of the third text.

Labels: SOURCE is taken from a page or a decision, INFERENCE is what I ran or concluded, PROPOSED is my own choice. Both patches and the third text are PROPOSED. The results below are INFERENCE. Two subagents made the text and the comparison program; I read their work and ran the comparisons myself.

## 1. The third text

[text/CHANGES.md](text/CHANGES.md) says for each correction where it is and how it was checked; [text/DIGESTS.txt](text/DIGESTS.txt) has the old and new digests.
- T1 to T7, T10 and T11: `check_changed_sentences.py` runs 22 small starts through both programs. Each record says what the sentence says, and an altered record is refused.
- T8, T9 and T12 speak of pages and images, which no record shows. They were read, and T12 was checked against the C functions.
- Four record digests change, those of `mul-0-5-F` and `mul-5-0-F` for both observers, as the review said. No other entry of `checks.json` changes.
- No correction is wrong. T10 left one sentence behind, change 25 of CHANGED-SENTENCES; it is mended and listed as an addition.

## 2. The patches

| File | What |
|---|---|
| `patches/1-bitwise.patch` | `program.ml`, a paragraph in `PROGRAM-INPUT.md` |
| `patches/1-bitwise-pins.patch` | both site tables, the pins in `run.py` and `stream_reference.py` |
| `patches/2-mul-and-divmod.patch`, `…-pins.patch` | the same for the second step, on top of the first |

- **One way through.** The five operations run through the function of `add` and `sub`. So order of checks, holds, refusals, stops and evidence are written once. Each row brings its price, its widths, its size pass and its emission.
- **Ranges for `add`, `sub` and `compare` too**, under a4-pair only (SOURCE: the decision says "for every operation"). A range is made from the digits really read. If a pass read digits that are no range, the run would stop with an error.
- **Numbers** are those of the evaluator's own library. A power of two in a certified stop is formed only if the construction left has at least as many digits.
- **Division** carries out the schedule of the page on its price: load, K rounds, remainder. b8-pair keeps its own row and schedule.

## 3. Older profiles

`checks/old_profiles.py` puts each of the seven names into a running start of each of eleven older profiles, in both spellings. Every answer is exit 2 with a message at the operation. **One exception, which must stay:** `divmod` is a good name of b8-pair. After patch 1 alone, `mul` and `divmod` under a4-pair are refused with "is not built in this evaluator yet".

The evaluators before and after both patches were also compared on the 577 starts that the repository keeps for older profiles and on 3,000 random ones of edition 3: 7,154 runs, exit, record and message the same.

## 4. The comparison with `e4.mjs`

Whole records byte for byte, and exit codes, for both observers. The counts by kind of ending are in `results/`.

| Starts | Different starts | Runs | Differences |
|---|---:|---:|---:|
| **Patch 1**, names translated | | | |
| the author's, without `mul` and `divmod` | 174 | 348 | 0 |
| all pairs 0..23, the five and `add`, `sub`, `compare`, five grants | 23,040 | 46,080 | 0 |
| random programs over all forms | 20,000 | 40,000 | 0 |
| long numbers, word edges | 1,498 | 2,996 | 0 |
| the certificate of `shl`, the far row of `shr` | 4,738 | 9,476 | 0 |
| operands formed in the run, equal contents often | 6,000 | 12,000 | 0 |
| **Patch 2**, with the stand-in for the names | | | |
| all of the author's | 267 | 534 | 0 |
| all pairs 0..23, `mul` and `divmod`, five grants | 5,760 | 11,520 | 0 |
| long numbers, computed operands, random programs, all seven operations | 5,700 | 11,400 | 0 |

Together 110,900 runs for patch 1 and 23,454 for patch 2.

**There was no difference to sort:** none is due to the text, to `e4.mjs` or to the patch. That says that the two programs read the text alike. It doesn't say that the text is right.

How the names were bridged: `compare/translate.mjs` turns the names of the edition into the old ones, by the rule that the names branch proved. On edition 3's operations it agreed with the unpatched evaluator in 19,520 runs, and 8 faults planted in it were noticed. Independently, `compare/names-stand-in.patch` gives the evaluator the new names; then the raw records agree too (9,174 starts of patch 1).

## 5. What existed stays

After each patch: 13 suites, 904 runs, records equal to the bound digests; in the probe build the observation lines too (`results/suites-after-*.txt`). The probe build writes the same records as the regular one on all starts of the author.

## 6. Planted faults

`faults/plant.py`, results in `faults/RESULTS-*.txt`. The unchanged patch is silent.

| | Planted | Noticed | Not noticed |
|---|---:|---:|---|
| Patch 1 | 48 | 47 | *order of ranges by first read*: changes nothing, since in each pass operand 1 is read first wherever both are read |
| Patch 2 | 18 | 16 | *ranges of the size pass kept*: changes nothing, both passes of a division read the same digits. *The dividend of n/0 has no holder*: a true fault that **no record can show**; only the account of owners differs |

Five faults of patch 1 are missed by the author's 174 starts, and four of them by nearly everything but the starts around the certificate. The smallest starts that see them are in `faults/own.txt`; I propose them for the kept starts of the edition:

| Fault | Start that sees it |
|---|---|
| certificate one step too early | `not-yet-certified`: 1 shifted by 2 at W = 1 |
| lower end of D not 0 where C equals it | `lower-end-just-0`: 2 shifted by 4 at W = 1, C = 6 |
| the width forgotten in that comparison | `lower-end-just-above-0`: the same, C = 5 |
| the power compared one digit too loosely | `lower-end-just-0` |
| the screen before entry skips the new operations | `analysis-as-operand-of-and` |

## 7. Run again

BASE, P1, P2 are builds made with `shared/build_reference.sh` of the branch `claude/cloud-2026-12-22-review-of-stops-and-refusals`; OCaml 4.14.1, Node 22 and `cc` are enough. REPO is a checkout with the patch applied.

```
python3 -B checks/run_suites.py REPO P1/ref regular          # and: P1-probe/ref probe
python3 -B checks/old_profiles.py REPO P1/ref                # after patch 2: add the word  seven
python3 -B checks/old_editions.py REPO BASE/ref P1/ref
E4=text/second-evaluator/e4.mjs
node compare/starts.mjs $E4 author text/cases > author.txt ; node compare/starts.mjs $E4 programs 20000 1 > programs.txt
node compare/compare.mjs $E4 P1/ref translate programs.txt --part 0/2 --out differences.tsv
python3 -B faults/plant.py P1 $E4 STARTS SCRATCH 0/4
```

The other populations are `pairs 24 1`, `long 1500 1`, `edges 6000 1` and `formed 6000 1`. The starts with `mul` and `divmod` come from the reviewer's own `starts.mjs`: `pairs 24 1`, and `long 700 7`, `computed 2500 7`, `programs 2500 7`; compare them in mode `raw` with a build that has `compare/names-stand-in-after-2.patch`. The planted faults used every eighth, fifth, eighth, twentieth and third start of `pairs`, `edges`, `formed`, `programs` and `long`.

Lessons: let a range in a record come from the reads and not from the formula of the page, then the comparison tests the reading itself; and let new rows run through the function that the old suites already hold, so that 904 old runs check the shared part (`program.ml`, `Ranges`, `run_arithmetic`).

New ideas: (1) take the five starts of `faults/own.txt` into the edition, since the kept ones miss these faults (editions); (2) give the ownership account a line in the probe build at the end of a run, because a missing holder shows in no record (evaluator); (3) `checks/move_pins.py` after any edit of `program.ml`, in place of moving 1,573 offsets by hand (tools); (4) run `text/second-evaluator/e4.mjs` in the comparison of compiled images as well, since it needs no Windows tool (compiler).
