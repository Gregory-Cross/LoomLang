# Review of the seven operations in compiled programs

| Patch | Verdict |
|---|---|
| 1-bitwise | **PASS WITH NITS**, but the author's file no longer applies on today's main (93fdc265). Use [patches/1-bitwise.patch](patches/1-bitwise.patch) in its place: the same added and removed lines, new surroundings |
| 2-mul-and-divmod | **PASS WITH NITS** |
| 3-development-tests | **PASS WITH NITS**. After it, no test in the repository runs any of the seven operations. My patch 4 adds one |

I found no wrong result, price, name, range or record, and no path on which a block is lost or given back twice.

**Still open**
- **Owner:** the price of `and`, `or`, `xor` (built: R+1), and how a division without room for its buffer ends (part 7).
- **Another reader:** my patch 4 and the two lines of patch 1 that I set by hand (part 9).
- **Windows:** everything in part 8. Nothing here ran on Windows.
- **The gate and the strict comparer** (`p2_gate`, `stream_compare.py`) don't know a4-pair. The gate refuses it. The comparer calls right records of a division wrong, since it expects one name for each formation, and right records with an analysis too.

Statements are INFERENCE from my own runs unless marked. Corrections are PROPOSED. "Evaluator" is today's main with its four patches.

## The faults, each with its smallest start

| Patch | Fault | Smallest start | Correction |
|---|---|---|---|
| 1 | Doesn't apply on today's main: hunk 3 of `a1_emit.py` | – | my file |
| 1 | The limit of a result isn't 2,000,000 digits, as `a4_event.h` line 4 and the report say, but about 1.536 million: a line shows the number in decimal too. The run still ends rightly, exit 3 `record bytes` | 1 shifted left by 1,536,006 | comment, patch 4 |
| 1 | A third place where image and evaluator end differently is not listed: exit 3 `account capacity`, when the work paid in the whole run passes a machine word | 0 shifted left twice by 2^61, W = 2^80 | this line |
| 1 | `a4_nat.h` lines 35–36 say that the zero mark is recorded with the number. It is worked out from the number's only word. The value is right | any division | comment, patch 4 |
| 1, 2 | The words on stderr name the limit, but not site and visit, as the proposed page (E4-e) asks. The older editions do the same | 1 shifted left by 2^62, W = 2^80 | none made |
| 2 | Three comments in `a1_runtime.c` are out of date: they speak of one formed value for each event, or stand above the wrong function | any division with a ≥ b | comments, patch 4 |
| 3 | The kept test misses all twelve of my faults | 1 divided by 1, fault 12 | patch 4 |

## 1. Reading

SOURCE, by reading; a subagent read the same lines separately and also found no wrong path.
- **Order.** Quote, work, buffer, size pass, construction, line of a stop, room, digits, record, commit. No block exists before the line of a stop is ready. Short and zero divisions check both parts of the price first.
- **Buffer of a division.** `reckon` takes it after the work check and frees it in one place, which every answer of `stage` passes.
- **Box and parts.** The event owns them until the commit. Both places that discard empty the pointers. After the commit the pair's slots own the parts, and `e->part` is empty.
- **Standing zero.** The pool owns it. A pair made by a division by zero adds an owner to it and to the dividend.
- **The certified stop** compares 2^power with what is left without forming either; `spent + a - minus` can't wrap.

## 2. The functions alone

- 552,275 cases in each of four builds (-O0 to -O3) against Python and the tables of the edition: **0 wrong**. Lengths lie around every word border up to 129 digits and around 160, 320, 700 and 1,024.
- **The two corrections of a guessed digit** were reached 52,639 and 21,112 times, both in one digit 2,847 times. Smallest start found that needs both corrections to work: 256811940123195797558 divided by 68719476760.
- 15 planted faults, 15 seen. 20,000 mistakes of a caller: none gave a wrong number, except the one that the header names (a told width that is too small).
- **The zero test of dot/0420:** it isn't here. 1 shifted right by 0 takes one step for the amount and one for the copy, 2 against 2 paid. The size pass reads no digit of x. So it doesn't matter any more.

## 3. Whole programs

| Starts | Runs of compiled programs | Different |
|---|---:|---:|
| 11,082 of my own | 44,328 | 0 |
| 2,000 of dot/0429, against records made from the page alone | 3,972 | 0 |

- **My own starts:** 1,260 programs, both build modes and both observers. 5,176 end for work, 2,120 for construction, 2,663 at a scheduled stop, the rest with a result or a report.
- **dot/0429:** the evaluator agrees on all 4,000 runs (price R+1). 14 of the starts are wrong documents, and the compiler refuses these too. Each start ran in one build mode.

## 4. Where the two end differently

**The image never wrote a wrong line there.** On 141 judged runs it wrote the first lines of the evaluator's record and no last line, named the limit and ended with exit 3. Refusals and stops that come before the limit are equal.
- For most results over a million digits the evaluator takes too long. I waited for three: 1,000,001 digits and a division of 500,002 digits are equal; 1,537,001 digits ends as above.
- **Not judged against the evaluator:** 2,000,001 digits and more, except the two runs at 9,000,001, where the evaluator stops too, with exit 4.

## 5. The older editions

**The C compiler gets the same text.** For all 2,594 stored starts of editions 1 to 3, in both modes, program text, flags, offers and words of refusal are equal. The runtime units have the same tokens and give the same object code at -O2. A changed shared line was noticed. The seven names under ten older or unknown profiles are refused in the same words as before.

## 6. Twelve planted faults

| Seen by | Faults |
|---|---:|
| my starts | 12 |
| what stays in the repository after patches 1 to 3 | **0** |
| `a4_compared.py` of patch 4 | 12 |

My first starts missed one: the point 1 of a left shift held against the whole C. It needs a shift of a computed 1 when C is used up. I added such starts. The list is in [results/faults.txt](results/faults.txt).

**Patch 4** adds `a4_compared.py` with 87 starts and the twelve faults, in the form of `a1_compared.py`. It took 12 seconds on Linux. If the owner takes another price for `and`, `or`, `xor`, its digests must be made again (`checks/keep.py`).

## 7. A division that finds no room: for the owner

When a compiled program divides, it needs some scratch space. If the computer has none left, the program has already set aside the work, but doesn't yet know how long the answer will be. The question is what the record should say then. I would take **way A now**, as built: the program stops, says "incomplete", and claims nothing false. When the edition's text is next opened, I would take **way C**: a line of its own that says "stopped here for lack of room, the work was given back". Then a reader can see from the record alone why it ended. Way B would say something false, D would hide refusals behind a lack of room, and E can't work, since numbers grow. A changes nothing in the evaluator. C needn't change it either, because the evaluator has no such buffer, but the edition's page, its table of members and the comparers must learn the line. Only if a start should be able to ask for this stop as a test must the evaluator learn it too.

## 8. Installing

On today's main all of this applies cleanly in this order, and I tested that tree:
1. The evaluator's `1-bitwise`, `1-pins`, `2-mul-and-divmod`, `2-pins`.
2. My `1-bitwise`, then the author's `2-mul-and-divmod` and `3-development-tests`, **in one commit**.
3. My `4-kept-test`.

The author asks for the evaluator before patch 3. It must come before patch 1: from there on `profile_names.py` fails without it. `plan_runs.py` fails between patches 1 and 3.

21 of the repository's tests pass on Linux before and after ([results/tests.txt](results/tests.txt)). `profile_names.py` and the new `a1_compared.py` ran only after, and pass. These two and `a1_order.py` pass with patch 4 as well.

**To build again on the Windows machine**
- The evaluator, regular and probe. Then both rows of `REFERENCE_IMAGES` in `run.py` are renewed, with the digest of `run.py` in `stream_reference.py`. Then all suites and the source gate.
- `check_pins.py`.
- Images of a4-pair: `a4_compared.py`, `check_image.py`, the reader of the assembly and the stack frames, since an event is larger there.
- One image of each older edition and mode, to confirm part 5 with the pinned compiler. Receipts that bind digests of runtime sources need the new ones.

## 9. Lines of mine that need another reader

- `patches/1-bitwise.patch`: the two lines `name in LATER` in `start` of `a1_emit.py`.
- `patches/4-kept-test.patch`: `formations` and `counts` in `a4_compared.py`, which say how many blocks and owners a run must have, and the five comments. The comments change no token and no object code.

## NOT RUN

- The pinned Windows toolchain; `a1_offer.py`, `a1_rules.py` and `a1_jumps.py`, which need it.
- Any failure of memory and any memory checker, as asked. These paths were read only.
- A `size_t` of 32 digits.
- The other price of `and`, `or`, `xor`.
- Offers of one edition given to an image of another.

Lessons: a test set drawn from single operations misses faults that need an allowance already used up by an earlier event, so let one start spend C before the row under test (`programs.py`, `point-1-40`).
New ideas: (1) for each new row, ask that a kept test fails when that row's price, range and value are changed, before the patch is called done (cards); (2) compare object code besides text for "older editions unchanged", as it needs no rule for taking parts out (tools); (3) teach `stream_compare.py` that a division forms three values before the gate learns a4-pair (tools); (4) a decimal printer that isn't quadratic would let the evaluator judge long results (evaluator).
