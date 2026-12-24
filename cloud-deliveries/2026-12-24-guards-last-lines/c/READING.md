# C. The second checker for edition 4: the reading

SOURCE unless marked. Linux, GCC, Python 3, OCaml 4.14.1. Changed texts were read as data and never compiled. "Delivered" is `dot/0586` at 96b3cef9; "mended" is [checker/](checker/), eight files, with my lines in [my-lines.diff](my-lines.diff).

## 7. The two lists: [COMPARED.md](COMPARED.md)

## 8. Looking for a wrong yes

**Found in the delivered file: three kinds.** All three came from holes that the forerunner had mended already: this checker grew from an older ancestor.

| Kind | What the program does | Mended |
|---|---|---|
| a line or a value of more than 4,000,000 bytes, **in an unchanged, right text** | exit 3, `record bytes` or `projection bytes`; the record promised never comes | the exact number: 4,000,000 gets a yes and is right, 4,000,004 a no ([results/edge.txt](results/edge.txt)) |
| an empty table where `NULL` belongs | refused by the runtime | yes |
| a table behind the one that uses it | doesn't compile | yes |

**Not found:**

| Tried (delivered, unless marked) | Result |
|---|---|
| the forerunner's 25 holes, carried over to edition 4 | delivered: 4 wrong yes (the three kinds above); mended: none. No. 25 is right in edition 4, where the line is shorter |
| each word of four texts gone, twice, exchanged, or another of its kind; each line gone, twice, moved: 223,389 changed texts | no wrong yes. What gets a yes is the same C: a declaration at another place before its use, a comma less before a brace |
| calls in last place and their drivers, seven operations: one word put for another everywhere, in the functions, in one driver or one body, or both exchanged; then 2 to 4 random words in drivers, hand-overs and rows of calls (mended): 69,591 changed texts, a random part of 23,605 of the 27,680 pairs of words, ended by its time limit | no yes |
| **right** texts, record beside the compiled program and the evaluator, byte for byte: 101 starts that hand over, and the seven operations on all 64 pairs of eight operands (naturals 0, 1, 5 and one of 71 digits; two tuples; two cases), both observers | 1,098 of 1,098 the same |
| the same operations at every grant one below and exactly at each price: 5,525 runs beside the evaluator | all the same |

By reading: the body of every function and every driver is printed again by the checker from the tree and compared word for word; which site goes to which definition is worked out from the start. The runtime never compares a driver's definition with the row's callee, so this is the one place where that is checked. It is.

A yes is also given to starts that the evaluator refuses or only reports on (50 of 1,650 answers on the set). The checker says "assuming admitted start"; so ask the evaluator first.

## 9. Right texts

| Mended checker | |
|---|---|
| edition 4's set and a1_hand.json, both observers | **1,452 of 1,452 records of the evaluator: yes, the same bytes.** 148 no, all for starts that are refused or only reported ([results/set.txt](results/set.txt)) |
| the shelf's fifteen programs under edition 4, two inputs each, as a build prints them for 130 open calls | 13 programs: yes, the same bytes as image and evaluator, with three texts of a1_hand ([results/deep.txt](results/deep.txt)). 07 and 14: the compiler itself prints no text |

**The delivered checker says no to texts that a build really prints.** A build works out how many calls may be open at once and prints its tables for that number; the checker had 64 fixed. At 130, programs 03, 04, 08, 10 and 12 of the shelf got "canonical capacities". Now the number is an argument (`D` under `stack` in the manifest) or is read from the text's `A1_DEPTH`. INFERENCE: real builds of these programs have at least 130; a build with the pinned compiler: NOT RUN.

Also a no for right texts, now a yes: a declared count of 2^64 or more; a grant of 2^62 or more (17 starts, 3 of them in the set).

**Reasons.** The delivered file gave a bare `KeyError` for a start without a grant, and "image pointers" for an image that only reports. Both have words now. [results/RIGHT-TEXTS.md](results/RIGHT-TEXTS.md) has the count for each source of 7,302 documents, with the delivered file.

## 10. What a yes means

The delivered file didn't say it, only its report did, in words for the author's team. `checker.py` now begins with it: one paragraph for yes, no, and what always gets a no.

## 11. In an hour?

**No.** 1,450 lines, 98 KB, many with ten statements and names of one letter. An hour is enough for `checker.py`, `cutter.py`, `invariants.py` and `body_check` (about 400 lines): these decide whether the text is the program. The other thousand predict the record, and the comparison with the evaluator covers them better than reading does.

Can go, PROPOSED:
- `e3_checker.py`, 808 lines: nothing calls it. Left out here.
- `match_diag` in `rule_reader.py`, 28 lines: `diagnostics` checks the same words exactly.
- every branch for `a3a-pair` and `a3b-pair`: `checker.py` accepts edition 4 only.
- comments, universal prefixes and the like in `cutter.py`: `parse` refuses them before.
