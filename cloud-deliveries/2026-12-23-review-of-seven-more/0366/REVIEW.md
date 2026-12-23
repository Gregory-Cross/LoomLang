# 0366 · Words of the record as names — review

**Verdict: PASS WITH NITS.** Every number reproduces byte for byte and "no collision found" holds for what was run.
What was run is narrower than the page suggests: six roles of one program shape. The 5,322 records shouldn't be
installed. A set of 58 starts (supplied) notices more planted faults than all of them.

Words: a *mark* is a unique token used as a name in a neutral start, so that replacing it by text is exact.
A *planted fault* is a wrong reader of a right record (R..) or a faulty copy of the evaluator (V..).

## 1. Their set, run again (SOURCE; `rerun_author.py`, results.txt)
- My decoder: every archive I read has the size and SHA-256 of ARCHIVE-INDEX.json. All 5,322 inputs equal the start I build from the plan row.
- 5,322 of 5,322 records and diagnostics are identical to theirs; also 400 corpus, 46 ground/host and 6 collision records.
- My rule: a mark-named start, renamed in the record, written with keys in UTF-8 order, compared **byte for byte** (theirs ignores key order): 4,914 of 4,914 equal.

| Role | return | failure | refused, exit 2 | pre-entry | built-in used |
|---|---:|---:|---:|---:|---:|
| choice | 790 | 36 | 72 | 6 | 6 |
| ruled definition | 804 | 36 | 64 | | |
| entry definition | 804 | 36 | 64 | | |
| parameter | 802 | | 66 | | |
| site | 802 | | 66 | | |
| rule variable | 804 | | 64 | | |

Sum 4,806 + 108 + 396 + 6 + 6 = 5,322. Paid: (15,4) in 4,812 records, (9,2) in 108. No cut.

## 2. Findings on the delivery
**F1, medium: four of the roles that the edition names are absent and the report doesn't say so.** E3-a (EDITION.md line 19, which
REPORT.md cites) says that "a choice name, pool label, handle, batch or start may be any string". Pool labels, handles, batch,
start, context texts and the host cause are fixed in all 5,322 starts (`e none v h DOT0366 name-pair`). PAGE.md says "actual result by
legal name role". Effect: an evaluator that prints the label `none` as the reserved `["builtin","none"]` (V02) passes all 5,322.
Correction: `report-headline.patch`.

**F2, medium: one program shape.** It has a let, a call, two case formations and one rule. The tested name never stands beside a case analysis,
tuple, literal, primitive, cut, host stop or pre-entry report, and one name never has two roles. The word `formed` as a choice is
told from a formed reference only by the six extra controls: each of the 5,322 already has a real formed reference.

**F3, low: "binder ambiguity is correctly refused" is the one-scope case.** With disjoint scopes the program is admitted and one record
shows one text for two binders. Smallest example (`binder_twice.py`, start `binder-twice`): f's rule 0 is `a.0(b0)` with body `local f.r0.b0`; its rule 1
has the analysis site `r0`, whose first branch reads `local f.r0.b0`. Two calls return on both observers, and the reads `f.u` and `f.k` both write
`"binder":"f.r0.b0"`, once for the rule variable (value 7) and once for the branch binder (9). `binder-unread` does it inside one scope when nobody reads the text.
This is no evaluator fault: the text is documented as not injective (PROGRAM-INPUT.md "Words", ANALYSIS.md line 113), and the two source
objects differ in members (`rule`, `payload_depth` against `analysis_site`, `branch_position`). A reader must not use `binder` as an identity.
My search of `reference/ocaml/*-starts.json` and the E1–E3 edition files found no start with such a pair.

**F4, low: not usable as a suite as delivered.** All 2,661 starts have the key `DOT0366/name-pair`; `run.py` requires distinct keys and exit 0.
`run_names.py` also refuses any evaluator other than one Linux image that isn't supplied.

## 3. Names and combinations they left out (own list in EXPECTED.md, 171 names, 79 not among their 434)
Counts are purchases on both observers; "all" means every role where the name is legal.

| Left out | Why it could matter | Outcome |
|---|---|---|
| 1. label `none`, `natural-zero`, `formed`, `canonical` | reserved references are arrays, labels strings | record equal |
| 2. label or choice `7`, `0` | a numeral as text; printed `7.1(0)` | equal |
| 3. label `nat:7` | the evaluator's inner id of a natural | equal |
| 4. labels `['formed', 1]` and `formed,1` | Python's `str()` and a joined text of a reference | equal |
| 5. batch, start, context texts = record words, empty, with `/` | first members of each record | equal; ("R/a","b") and ("R","a/b") share one purchase key and give different records |
| 6. host cause `HostStop`, `Release` | user text inside `stop` | equal |
| 7. blank, `" lead"`, `"trail "` | trimming | equal, preserved |
| 8. U+007F, U+0085, U+00A0, U+FEFF, U+200B, U+202E | escaping, line splitting | equal, preserved |
| 9. U+2329, U+3008, U+27EA, U+FF0E | look-alikes of the forbidden marks | admitted as choices |
| 10. NFC and NFD é, a and A, Latin and Cyrillic a, K and U+212A together in one program | normalization | two distinct names |
| 11. choices U+FFFF and U+10000 | UTF-8 key order differs from UTF-16 | UTF-8 order, as E3-d says |
| 12. `__proto__`, `toString`, `%s`, `%n`, `~1` | object keys, formats, pointers | equal |
| 13. one name in up to 11 roles at once | homonyms | equal |
| 14. `r0` with `b0` in disjoint scopes | F3 | admitted |

Runs (`sweep.py`, `hand.py`): one role at a time, 171 names, 31 positions: 10,602 (9,994 equal, 608 refused as predicted).
One name everywhere, 1,311 names (my list and the short string literals of five source files): 17,736, all equal, over return, failure, cut, host stop and two
pre-entry reports. 4,000 random mixtures: 8,000 (5,910 equal, 2,090 refused as predicted; only one start was the ambiguous local).
**36,338 purchases, no exception.** My comparison noticed 499 of 499 single-word exchanges planted in a right record.

Joined texts: definition `d.a` with site `b`, and `d` with `a.b`, are both refused (exit 2, no record), even where unreached. A parameter with the name of a site of
its definition is refused. So `definition.site` is injective in admitted E3 programs (INFERENCE from the two checks and the no-dot rule).
Tab, NUL, quote and backslash can't be written: the reader refuses them.

Outside the set, SOURCE:
- On `b4-pair` the frozen G28 start is recognised by its names. Site `n1` renamed `m1` turns the pre-entry report into exit 2. PROGRAM-INPUT.md says so.
- The purchase key is a command argument and must equal batch/start. A 200,000-byte batch can't be purchased here, even by `program-stdin`, although E3-a admits any string.
  PROPOSED: one sentence with this limit in PROGRAM-INPUT.md.

## 4. Does it belong in the tests? Yes, as 58 starts
- `a3b-name-starts.json`: 48 admitted starts, format of `a3b-program-starts.json`; goes to `reference/ocaml/`. `suite-a3b-names.patch` adds the suite row (96 runs), its record identity (3,484,528 bytes, `e5e82e24…`) and the README row; `git apply --check` passes.
  With the patched `run.py` table and the `program` transport I got the same digest on Linux.
- `a3b-name-expected.json`: kind, paid pair, bytes and SHA-256 of each run. 44 of the 48 are also checked against a mark-named twin. I derived the paid pairs by hand from E3-b's table: (20,6) for 42 starts, (18,3), (5,0), (3,0) and (12,2).
- `name-refusals.json`: 10 refusals (9 exit 2, 1 pre-entry) with diagnostic or report line, both observers. They can't enter a `run.py` suite, which stops at a nonzero exit; put them beside `compiler/m2/editions/E3/byte-cases.json`.

Starts that notice each planted fault (`faults.py`, `variants.py`; ordinary observer, author's 2,661 / mine 58):

| Fault | a / m | Fault | a / m |
|---|---|---|---|
| R01 renames back by text | 1254 / 41 | R22 empty name read as absent | 1 / 2 |
| R02 renames every equal value | 949 / 41 | R23 keys in UTF-16 order | 0 / 1 |
| R03 keeps the old key order | 145 / 5 | R24 script object loses `__proto__` | 0 / 1 |
| R04 word formed = fresh value | 0 / 1 | R25 cut at 255 bytes | 6 / 1 |
| R05 word natural-zero = zero | 7 / 1 | V01 label natural-zero as reserved | 0 / 2 |
| R06 word none = reserved none | 4 / 2 | V02 label none as reserved | 0 / 1 |
| R07 key interned = formation | 4 / 1 | V03 numeral label as number | 0 / 1 |
| R08 word WorkHold = hold | 4 / 2 | V04 empty choice refused | 1 / 2 |
| R09 word HostStop = interrupted | 4 / 1 | V05 blanks trimmed | 0 / 2 |
| R10 word stop = no result | 0 / 1 | V06 DEL escaped | 0 / 1 |
| R11 `splitlines()` on text | 12 / 2 | V07 slash escaped | 6 / 1 |
| R12 `\w` names in printed values | 86 / 12 | V08 built-in names refused | 15 / 2 |
| R14 references by `str()` | 0 / 1 | V09 entry refused | 5 / 2 |
| R15 references by joined text | 0 / 1 | V10 look-alike bracket refused | 0 / 1 |
| R16 numeral label as number | 0 / 1 | V11 length limit 255 | 5 / 1 |
| R17 label nat:7 as inner id | 0 / 1 | V12 keys sorted without case | 2059 / 3 |
| R18 binder known by its text | 0 / 2 | V13 binders without case | 0 / 1 |
| R19 normalization | 0 / 1 | V14 dotted names admitted | 140 / 3 |
| R21 names trimmed | 0 / 4 | V15 inner of two binders taken | 0 / 1 |
| | | V16 U+0085 as blank | 0 / 1 |

Author 19 of 39 (21 with the six controls, which add R04 and V15), mine 39 of 39; nothing is noticed by theirs alone. I chose the faults knowing both lists, so 39 of 39 shows coverage of these faults, not of all.

## 5. Is the headline honest?
Yes in its counts, PARTIAL and NOT READ. It should add F1 and F2. "No collision" also doesn't cover: compiled images, the probe image, other profiles (B2 to B16, A2), or any real comparer.
I read `run.py` and searched `a1_compare.py` and `compare.py` for name handling: they serve fixed starts and split bytes, and I saw no word search; that isn't an audit.

## 6. NOT RUN
Windows build and the installed runner; `check_pins.py` with the patched `run.py`; probe image; compiled programs; B15 result maps and guard names; the author's scripts; names above 4,096 bytes beyond one definition of 100,000 bytes.

## 7. Against EXPECTED.md
I expected rule variables to be missing; they were tested. The rest of my predictions held, including the admitted binder pair.

Replay: `LOOM_EVAL=<evaluator> python3 -B rerun_author.py <author folder> out.jsonl`; `sweep.py single|random|homonym out.jsonl`; `hand.py`; `binder_twice.py`; `subset.py`; `variants.py <built folder> <new folder>`; `faults.py <author folder> <variants folder>`.
