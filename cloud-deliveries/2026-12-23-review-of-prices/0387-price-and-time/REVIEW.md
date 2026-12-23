PASS WITH NITS (proposed). The main claim is right and its numbers repeat to the byte. The report misses its own strongest case, and its list of the three worst cases mostly measures starting the process.

Labels: SOURCE is read, INFERENCE is reasoned, and everything under "Evidence" was run here. Prices are [work, construction].

## 1. What "7d+2" says

**The statement is exact, with one condition it leaves out: the input has one bit.**

SOURCE (E3-b), the program: `main(x) = let t1 = (x,x) in let t2 = (t1,t1) in ... in td`.

| Event | Work | Construction |
|---|---:|---:|
| top.entry | 1 | 0 |
| each step: two local.read | 2 | 0 |
| each step: tuple.form, s+j+1 with s=1+1, j=2 | 5 | 3 |
| last local.read | 1 | 0 |

- Total [7d+2, 3d]. The 7d+2 is **work only**; both together are 10d+2. The lets cost nothing.
- An input of b bits makes the first formation cost 2b+3, so W = 7d+2b for d ≥ 1. With b=100, d=3: [223, 9], run.
- Size of the answer, by induction. T(d) characters: T(0)=1, T(d)=2T(d−1)+3, so **T(d) = 4·2^d − 3**. In UTF-8 each bracket has three bytes: 8·2^d − 7. Accesses in the record: one header, two slots and both halves, the same recurrence, 4·2^d − 3. The text formulas are for a one-digit input.
- It holds for the printed answer *and* for the record, with the ordinary *and* the linked-exact observer. The linked record at d=3 is 234 bytes longer; result and access count are equal.
- "Doubles with each step" is exact for T(d)+3 and holds in the limit for the bytes. The whole record grows about 8.3 KB a step besides, and visibly doubles only from about d=10 (577,349 → 1,077,187 → 2,068,553 bytes for d=10, 11, 12).
- INFERENCE: two slots are not the worst. Three slots cost [10,4] a step and multiply by 3; 3^(1/10)=1.116 beats 2^(1/7)=1.104 per unit of work. At W=72 the answer has 6,559 characters instead of 4,093 (run).

## 2. Faults

**F1. The strongest case is missing (PROOF, "Separating families", items 1 and 4).** The shared tree can be part of the input. Then `main(x) = x` pays **[2,0] at every depth**, and prints 4·2^d − 3 accesses. A 989-byte start gives a 14,749,350-byte record at d=15. The 100,000-visit bound of the admission walk (E3-d) refuses d=16. So this growth is exponential in the start but cut off at d=15; the leaf's digits still multiply it (d=8, one leaf of 10,000 digits: 2.7 MB for [2,0]). The author has the pooled *number* (linear) and the *formed* tree, not this.

**F2. "Three worst measured" (REPORT §3; DESIGNER-PAGE, second paragraph) ranks by launch time.** The author's shortest runs take about 4.5 ms; over W=2 that is already 2250 μs/W. In the author's own table `dead-defs` with n=16 has 2556.6 and `wide-return` with n=64 has 2634.9. The order says little about Loom. It is also no worst case: a grant of 10^40000 on the smallest start pays [2,0] and takes 8.0 s of CPU here, about 4,000,000 μs/W.

**F3. "Wide pooled integer (admission+display)" (DESIGNER-PAGE, second paragraph) names the wrong half.** The author's phases at 4096 bits: 3.5 ms before the run, 0.3 ms for everything after. Here 65,536 bits take 1.34 s when printed and 1.43 s when only `length` reads them and nothing is printed. The time is admission, and quadratic in the digits. The report never says quadratic; its largest size, 4096, is too small to show it.

**F4. Every family in the report grows the program or the input with n**, so a reader can object that the program was big. The objection fails, but the report does not say so. One fixed program that counts n down and pairs its accumulator with itself pays [842, 96] at n=12 and [986, 114] at n=14; the answer has 4·2^n − 3 characters. "For fixed input/program, evaluator core without record could be proportional or not" (REPORT §3, last paragraph) should be replaced by this.

**F5. A consequence for DESIGN §15.13 is missed (INFERENCE).** §15.13 `[proposed]` counts "the largest terminal record" in B, and its example B is affine in W0 with a constant T per paid event. With E3's expanded projection, a program that forms the tree needs a last record exponential in W, so no constant T or Q serves if that record is held. This evaluator holds it: peak memory 28, 50, 93 MB for d=13, 14, 15 at [2,0], against a flat 11 MB for an 18 MB record made of many lines. Either the last record is streamed or §15.13 needs a term for it. DESIGNER-PAGE cites §15.13 as already covering this. That is for the owner of §15.13 to settle, not for this card.

**Nits.** VISITOR-PAGE: 1,023 heads are rejected and the last matches, not 1,024 rejected. `reader/` is called independent, but it is part of the same delivery. DESIGNER-PAGE omits the one-bit input. `corrections.patch` covers F1 to F4 and these nits, except F5, the word "independent" and the further cases of part 3.

## 3. Other places where output or time outgrows the price

"Has it" means that the author's text names it. All prices were derived by hand and equalled the run.

| Place | Price | Unpaid growth | Measured here | Has it |
|---|---|---|---|---|
| Shared tree in the input | [2,0] | accesses 4·2^d−3, d ≤ 15 | 118,691 → 14,749,350 bytes, d=8 → 15 | **no** |
| Unmatched call, k arguments | [k+2,0] | all k printed in full: k·2^d | k=64, d=6: [66,0], last line 2,174,543 bytes | **no** |
| Fixed program, input n | O(n·bits(n)) | answer 4·2^n−3 | n=14: [986,114], 8,332,825 bytes | **no** |
| Digits of the grant G | [2,0] | about 10 copies of G in each paid event (W and C both G); CPU quadratic | 40,000 digits: 803,744 bytes, 8.0 s | width named as input work; not the copies or the square |
| start_context in every line | [r+1,0] | lines × length of choice names | name of 100,000 bytes, 64 lines: 6,488,816 bytes | **no** |
| n nested subjects, stopped | [1,0] | n enter lines and n cut lines | n=400: 803 lines, 733,808 bytes | **no** |
| The same, funded | [2,0] | 2n lines, each a full context; CPU quadratic | n=4096: 8,595,965 bytes, 1.3 s | **no** |
| k failing heads on every jump | independent of k | turns × k | k=1 → 200: 366,635 → 1,273,254 bytes at [1030,84] | once per run, not per jump |
| Non-tail recursion, fixed program | [18078,2148] at n=200 | pending frames, quadratic in depth | 31,754,098 bytes; the tail loop with [17478,1748] has 4,396,196 | wide tuple and wide call only |
| Unread branches | [3,0] | CPU quadratic, no output | 4096: 0.27 s, 8,360 bytes | yes, without the square |
| Dead definitions, one-shot rules, wide tuple, wide call | | | see part 4 | yes |

Tried, nothing found:
- A tree formed and only counted by `length`: 541,395 bytes at d=64, linear, no hidden expansion.
- 4,000 unread pool numbers beside a loop: CPU 0.18 → 0.21 s, so computed numbers are not compared with the whole pool.
- 800 distinct one-slot tuples: CPU and bytes linear.
- Two observers: same accesses.

## 4. Three measurements repeated

Chosen because the report rests on them: the tree (its main claim), the rules (time at constant price) and the wide call (21 MB for W=515). I read `panel.py` for the labels and rebuilt the starts with my own writer. **All 15 completed records, with the wide tuple as a fourth family, have the author's SHA-256.**

| Point | W, C | Bytes, here = theirs | CPU ms here | Their wall ms, old build |
|---|---|---:|---:|---:|
| tree d=12 | 86, 36 | 2,084,388 | 36 | 65.9 |
| rules 1024 | 4, 0 | 384,060 | 56 | 67.4 |
| wide call 512 | 515, 0 | 21,196,573 | 852 | 668.6 |
| wide tuple 512 | 1538, 513 | 44,622,153, theirs capped at 32 MiB | 1688 | no pass |

The shapes agree. Wide call: 14 times the bytes from 128 to 512. The author's capped point finishes here with the expected price. Rules from 2048 to 4096: CPU × 3.9, output × 2.0. The square is time, not output.

## 5. What can be relied on

**About the language** (E3's text forces it, whatever the build):
- [7d+2, 3d] and 4·2^d − 3, for a one-bit input.
- [2,0] for returning any admitted value, with the full expansion.
- Rejected heads, nested subjects, pending arguments and the context appear in the record and cost nothing.
- "No universal ratio of seconds per work unit", if output counts as time.
- The panel's 16 price formulas and PROOF's rows for E3-b: checked against the table, no error found.

**About this evaluator only:**
- Every millisecond, every μs/W and the phase split.
- All quadratic times above: numbers, grants, rules, branches, dead definitions, nested subjects.
- Memory that follows the last record.

**Do not rely on:**
- The ranking of three worst cases (F2) and "admission+display" (F3).
- "Old → new" (branch 34 → 11 ms, rules 67 → 35, chain 267 → 168): the changed evaluator is not in the branch, so nobody can repeat it from there. "Static index likely responsible" is the author's inference.
- Any statement about time *without* a record. The author says it was not measured, and that is correct.

## Evidence

Reference evaluator at the repository's HEAD, OCaml 4.14.1 with a small list shim (`build.py`). Three recorded suites give the recorded digests: a3b 16 runs, b14 86, b16 132. The author's branch has the same evaluator sources and the same E3 text.

| Script | Checks | Planted fault |
|---|---|---|
| `dag.py` → `dag.txt` | price, characters, bytes, accesses; 2, 3 and 4 slots; both observers | one formation off by one: 12 lines flagged |
| `more.py` → `more.txt` | part 3 | price off by one: all 20 points tried flagged |
| `repeat.py` → `repeat.txt` | part 4 | another build label: all 15 records differ |
| `shape.py` → `shape.txt` | CPU growth, least of three runs | a linear family: reported "NOT QUADRATIC" |
| `memory.py` → `memory.txt` | peak memory | none planted, so this is an observation only |

My first planted family for `shape.py`, nested subjects, was not reported: it is quadratic itself, which is how that row was found.

Run with `LOOM_EVAL=<evaluator>`. `corrections.patch` passes `git apply --check` in a scratch copy.

**NOT RUN:** the author's scripts; the changed evaluator and the phase timers; compiled programs; an evaluator without a record; E4's operations (mul, divmod, shifts, bitwise); deep single patterns; long admission walks that end in a refusal.

## Added by the lead reviewer
- F1 repeated with a start of my own and another build of the evaluator (`lead_check.py`, `lead_check.txt`): [2,0] pays for 131,069 accesses at d = 15, and d = 16 is refused. The bytes differ a little from the ones above, since the names in the start differ.
- SOURCE. The doubling itself isn't new. The report of the last review of multiplication (5bcbe505, part 6) already has "Each level pays 7 and doubles it", and says there that one sentence about it is missing in the edition. 0387 adds the general proof.
