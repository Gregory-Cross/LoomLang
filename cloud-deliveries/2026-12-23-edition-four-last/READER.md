# Edition 4 with `shl.zero`: an independent reading

Tree 38a921e. SOURCE = I ran it. INFERENCE = I read it. Linux only, OCaml 4.14.1, gcc 13, python 3.13.

| Part | Verdict | In short |
|---|---|---|
| A. `3-shift-zero` | **right**, 3 nits | one rule on page, evaluator, compiled program, planner, tests, Lean text |
| B. `a4_page.py` | **fault** | never reads the column *When* of the price table; 30 of my 50 faults not noticed |
| C. `check_pins.py` | **nit** | places every literal; one new line is weaker than it need be |
| D. page and judges | **fault**, four of them | D1 page against compiled program; D2 to D4 judges against page |
| E. pages read through | **fault**, one sentence of WORDS.md | every worked price and count is right |

## Faults

**D1. The own stop at `add` and `sub`: the page says one line, the compiled program writes another.** SOURCE (`holds.py`, `compiled.py` part 2).
E4-e: the build's stop has "the form of a stop at `hold`", and it is a difference if the stop is "not exactly" that. MEMBERS, `primitive`: "`add.natural` and `sub.natural` keep their route at a stop at `hold`". Compiled 13+3 whose n-th allocation fails writes `"route":"unreached"` (17 places of failure), an ordered stop has `"route":"natural-add"`. The runtime says so itself (`a1_records.c`: "The memory guard's own line doesn't"). `run.py`, `stream_compare.py`, `a1_compare.py` all expect the compiled form. So by the page our own programs are *different*, and a program that follows the page is *different* for the runner. All other rows agree, `shl.zero` too.
Cheapest is the page, since the runtime does the same for E3:
- MEMBERS, `primitive`, for "keep their route at a stop at `hold`." write: "keep their route at a stop at `hold` that the schedule ordered. At a program's own stop (E4-e) theirs is `"unreached"` too." In the table's last cell, "with the exception above" stays.
- EDITION E4-e, for "in the form of a stop at `hold` with the cause `stack guard` or `memory guard`," write: "in the form of a stop at `hold` with the cause `stack guard` or `memory guard`, but with `"unreached"` as `route` also for `add` and `sub`,". For "are not exactly those of a stop at `hold` there" write "are not exactly those of such a stop there".

**D2. `run.py`, `own_stop`: what follows the stop line is hardly looked at.** SOURCE (`judges.py`, `own_stop_new.py`). E4-e: "the stop and the lines after it, as far as they were written, are not exactly those of a stop ..., it is a difference". The runner says *incomplete* for: the stop line and then `?`; a projection of another batch; a projection with `result` beside `stop`; a projection with a member too many; a missing `analysis-subject-cut`. All are failed runs, so no wrong pass comes of it.
Exact code: `own-stop.patch`. It writes the lines that must follow and asks for a beginning of them. It mends a stand-in of `run_test.py` whose projection wasn't a right one, and adds two tests. SOURCE: 48 tests pass, 1,128 runs still match, 1,008 stops made from ordered ones are judged right. Digests must be sealed anew.

**D3. `stream_compare.py` (`after_guard`) and `a1_compare.py` (`violation`):** a projection with *another* cause than the stop line (`memory guard`, then `stack guard`) is *incomplete*; page and runner say *different*. SOURCE. In `after_guard`:
`return end["projection"] is None or end["projection"].get("stop") == {"cause": json.loads(stopped)["terminal"]["stop"]["cause"]} and "result" not in end["projection"]`
In `violation`, for `("stop" not in after["projection"] or`: `(after["projection"].get("stop")!={"cause":decode(line)["terminal"]["stop"]["cause"]} or`
Both also pass over a cut last line of other bytes, and a member too many in the projection, as D2. Not mended in my patch.

**D4. `a1_compare.py`, `broke_off`:** exit 0 and a stop line that is cut off after its first other byte is *different*; page, runner and `stream_compare.py` say *incomplete*. SOURCE. For `if code or not lf:` write
`if code or not line+lf or reference.startswith(line+lf,end):`
and for `any(line+lf==stop_record(paid,last_debit(out,end),cause) for cause in`
`any(stop_record(paid,last_debit(out,end),cause).startswith(line+lf) for cause in`
D3 and D4 with C1 are in `judges-and-pins.patch`. SOURCE: stream_compare_test, broken_off_test, p2_e4_test and p2_verify_test pass with it.

**B1. `a4_page.py` doesn't read *When*.** SOURCE (`page_faults.py`, output in `page_faults.txt`). Smallest case: "`shl.zero` | two numbers, x = 0" changed to "y = 0" passes. So do "x > 0" left out of `shl.natural`, `a ≤ b` for `divmod.short`, `a > b` for `divmod.funded`. Its head promises "the tables ... held against the descriptor". Put into the loop over x and y, after `rows`:
~~~python
for op, name in zip(SEVEN, rows):
    fits = [k.split(" ")[0] for k, v in page.prices.items() if k.startswith(op + ".") and "wrong" not in k
            and all(value(formula(g), base) for g in v["when"].replace("two numbers", "").strip(" ,").split(", ") if g)]
    if fits != [name]: out.append("%s, %d and %d: the page has the rows %s" % (op, x, y, fits))
~~~
Tried in `page_when.py`: the page passes, all four are seen.

**E1. WORDS.md:** "Work depends only on how many binary digits the operands have." False since `shl.zero`, and already for a divisor 0: 0 and 1 shifted left by 3 have the same widths and cost 17 and 29; 7 by 0 costs 8, 7 by 1 costs more. SOURCE. Write: "Work depends only on how many binary digits the operands have, and on whether a divisor or a number shifted left is 0."

## Nits

- **B2.** Not noticed either, SOURCE, and no other test that I found reads them (`a4_descriptor.py` passes five of them too): the phases of the kinds of row; `length.tuple` left out of *paired*; `shr.natural` near under "sized by its headers"; the rule of the certified stop, on the page and `certified` in the descriptor; `row_count`; `prerequisites`; `when`; `image`; the names; `shl.zero` missing in the descriptor's `digit_ranges`; the counts "seventeen" and "ten"; the sum "= 85"; the results 4 and 40; the price of `0 shifted left by 1000`. Least to add: `d["row_count"] == 25 + len(d["rows"])`; each `prerequisites[op]` is the list of the rows of `op`; `^` in place of `-` for `digit_ranges` without `divmod.zero` and the wrong kinds; and in `WORDS`
  `(r"(\d+) shifted left by (\d+) is 0, for \[(\d+),(\d+)\]", "shl", 3)`. Add to its head: "The phases, the certified stop and the counts aren't read."
- **B3.** It can't pass vacuously: an unreadable table, a missing row and an exception each give a sentence. INFERENCE. Dead since `3-shift-zero`: `point-interval` in `possible`, `of_the_descriptor` and `a4_descriptor.possible`, and `or (\d+) if (x = 0)` in `row`. Take them out: else a page that brings the point back is still read.
- **A1.** `a4_set.py` line 4: "2,208 runs". 564 documents by 2 by 2 are 2,256.
- **A2.** `a4_nat.c`, `nat_size_shl`: `x` is no longer used, `(void)x;` hides it. Drop the parameter, or say in the comment why it stays.
- **A3.** The record of `shl.zero` doesn't say how x was found to be 0, as `divisor_classification` does for a divisor. The route tells it, so nothing is lacking.
- **C1.** `later.py` is classified with whatever digests it holds: two more, a wrong one or none all pass (SOURCE), against the comment "never silently absorb new bindings in a known file". Its digest is that of `reference/ocaml/src/program.ml`, so it can be a pin:
~~~python
    found = HEX.findall(read(later).decode())
    if len(found) != 1:
        raise ValueError("expected one evaluator digest in later.py")
    pin(later, "evaluator", found[0], ref / "src/program.ml")
~~~
- **D5.** E4-e: "A cut line counts here if its bytes are the beginning of such a line." A stop line cut before it parts from the paid line, with exit 0, is *incomplete* by these words; all three judges say *different*, which E4-f wants ("a short answer with that claim is a difference"). Add on the page: "and no longer the beginning of the expected one".
- **D6.** E4-e allows the own stop "in place of the line of that call or event". An event that is refused, or stopped before the quote, has no hold, so no such line exists. Write "of an event that has reached its FullHold". INFERENCE.
- **E2.** tests/README.md, row *incomplete*: add "or wrote the whole right record and ended with another exit than 0". E4-f says it, and the runner does it.

## What I ran

**A.** SOURCE. My own model from the page against the evaluator: 2,877 documents, 5,754 runs, none different (1,150 of `shl.zero`). x in 0, 1, 2, 5; amounts 0 to 2^300; W and C at, below and above each edge; 0 of the pool under a label, offered, from sub, shl, mul, and, shr, length, quotient, and the standing 0 of a division by zero; one site for both operands, read and formed; wrong kinds; the three stops; a refusal before `hold` and `commit`. `price.c`: 347,900 quotes of the runtime's `a4_price`, none different. Compiled programs in both build modes: 20 programs, 1,144 whole records, none different; the set's 80 `shl` documents as `a4_set.json` has them. The set shows each of these cases for `shl.zero`, with all three stops. `shl.natural` says nothing false for x > 0, a = 1: S is 1+l..1+u without a point, 1..2 at b = 1. "Cheaper by 1" for another number is right (`b+1+R` to `b+R`). The Lean text states the same two rows; INFERENCE, it wasn't built.
**C.** SOURCE. `pins.py`: no literal unresolved; the four of `a4_ends.py`, the one of `later.py`, `SEAL` of edition 3's set, `ANSWERS` of contrib/second-set and the catalogue of the 15 examples are placed. A literal too many in `a4_ends.py` is noticed. One pin is *different*: `RUNNER_SHA256` in `stream_reference.py`, stale since `1-evaluator`; INSTALL.md says so and `pin.py` mends it. `pins_linux.py` looks only for the file's name, so a new digest in any `run.py` counts as placed: rely on `pins.py`. `check_pins.py` itself NOT RUN to its end, it needs the PC.
**D.** SOURCE, all three judges with the page: whole record with exit 0, 2, 3, 7; strict prefix with exit 0 and with others; cut line of other bytes; exit 2 with and without a word; ordered stops at all three boundaries with the cause `memory guard`, whole and short. The seven places of SERIES.md read as they say: *action* and "the two parts", "may ask", [79,6], the digests, the Lean README's sentences on R and T. `RECORD NAME` still stands in DECISIONS.md and DESIGN 15.12, to be filled.
**E.** SOURCE. Recomputed: [56,3] [56,4] [87,6] [45,5] [34,3]; [79,6] [95,7] [8,3] [58,6] [39,6] [38,3] [25,1] [36,4]; 85 and 7. Both printed records of E4-i are the evaluator's, byte for byte. 42 = 25 + 17; ten and seven; nine sized rows; 564, 178, 722, and the small set shows all 722. Widest operand 300, longest result 1,300, highest price 67 digits.

NOT RUN: Windows, the pinned compiler, the launcher, the Lean build, the source gate, the whole set in compiled programs.
