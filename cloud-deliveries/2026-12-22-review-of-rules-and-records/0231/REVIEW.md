# Review of 0231 · every way to refuse a document

**Verdict: PASS WITH NITS** as what it calls itself, a PARTIAL desk check. **It is not the complete list of the ways to refuse.** The list is in `ways.py`, `ways.log` and `WAYS-STARTS.json` here.

What is open:
1. The inventory lacks 12 kinds of refusal (23 of my 179 refusing starts). See F1.
2. The evaluator accepts one thing the pages don't allow: a hexadecimal argument with an underscore. See F2. This is a finding about the evaluator, not about 0231.
3. One error message of the evaluator points at a place the document doesn't have. See F3.

Labels: "ran" means on the reference evaluator, both observers. ED = EDITION.md and PI = PROGRAM-INPUT.md, line numbers at 9485e68 unless I write "pin" (1ed6404).

## Findings

**F1 · 0231 · middle · the inventory is not complete.** SOURCE for the refusals: ED:11, 15, 120 and PI:6, 12, 18, 25, 32, 33. I compared 179 refusing starts with DIAGNOSTICS.md, C01..C24, S01..S09 and the cases: 19 are covered by a case, 137 are named in a row (often only by a wide word such as "canonical" or "framing"), 23 are named nowhere. The search for the words (escape, numeral, hex, repeated member, control byte, ...) in its pages gives nothing. The report says itself that "the complete requested catalogue ... was not constructed", so this is a gap and no false claim. Smallest repair: take the table under "Special question" as an addendum.

**F2 · evaluator against pages · small · `X_` counts as a hex digit pair.** SOURCE PI:6: the argument is the "hexadecimal encoding of the document bytes". Ran: `a_` before the hex of a good document gives exit 0 and a complete run; so do `9_`, `d_` and `A_` (`extra.log`). `1_` is read as byte 1 and refused later by the reader. Cause: driver.ml, `bytes`, uses `int_of_string ("0x" ^ pair)`, and OCaml allows underscores after a digit. Only a low digit can be hidden, so only a tab, LF or CR can be put in this way (INFERENCE). The stdin way isn't touched. PROPOSED repair: test both characters with the `in_range` test that already stands there. I pick no winner: the page could also be widened.

**F3 · evaluator · small · a wrong pointer.** A schedule that names an unknown definition `e` gives `unknown definition e at /program/definitions/e`. That place isn't in the document; the wrong field is `/context/schedule/selection/0`. The two other faults of the same triple are given at `/context/schedule/selection/1` and `/2`, and the B13 route gives `/0` (program.ml:1278 against 1627). PI:149 says that the error "identifies the field actually inspected by the rejecting branch". Exit and records are right. A call of an unknown definition (E11a) has the same habit.

**F4 · 0231 · small · the second 107 checks add little.** `observer_crosscheck.py` calls the same `classify` as the first 107. The observer enters that function only at the selection grounds. So 214 matches are one model checked twice, not two witnesses. No planted fault is recorded, so nothing shows that the checks could fail. My translation and runs give the missing outside witness.

**F5 · 0231 · small · its cases let two faults pass.** With an evaluator that accepts a disconnected site, or one that takes a branch number equal to the count, all 214 translated runs still match (`plant.log`). `ways.py` catches the first, `byte_cases.py` the second. The `literal` locus of the root causes, both get positions, both prim positions in B14, and all reader faults also have no case.

**F6 · 0231 · note · don't use `desk_model.py` as a checker.** INFERENCE from reading: it calls an analysis covered when `len(used) == count`. So `option` with branches 0 and 5 and no else counts as covered, where ED:106 gives two grounds. It never looks for disconnected sites. It crashes on an unknown label or call target. The packet says that range and structure are taken as given.

**F7 · note · a name of another profile.** An E3 document with profile `a3c-pair` gets `missing member fixture_key`, exit 2: the B8 reader takes it. ED:100 allows this (original route, document first), but the message hides a misspelt profile.

## Special question

**Is there a way to refuse that the list lacks? Yes, 23 starts of 12 kinds.** The base start, `B/S`, is the smallest I know that the evaluator admits: one natural, one unary definition that reads its parameter. Each row is one change of it. The complete text is in `WAYS-STARTS.json` (for A05..A11 the change is in the arguments). No row writes a record, except A07. Both observers say the same.

| Way | Page | What | Change | Result | Message |
|---|---|---|---|---|---|
| A05 | PI:6 | odd number of hex digits | base as hex, last digit cut | exit 2 | Fatal error: exception Invalid_argument("argv[4]: unpaired hex digit at 978") |
| A06 | PI:6 | a character that is no hex digit | `zz` before the hex | exit 2 | Fatal error: exception Invalid_argument("argv[4]: invalid hex digit at 0") |
| A07 | PI:6 | hex argument with an underscore: 'a_' before the document | `a_` before the hex | **exit 0, admitted** |  |
| A08 | PI:12 | observer is neither of the two | second argument `other` | exit 2 | unknown observer other at argv[2] |
| A11 | PI:6,7 | a word other than program / program-stdin | third argument `programme` | exit 2 | Fatal error: exception Invalid_argument("argv[5]: missing argument") |
| B03 | PI:18 | byte under 0x20 in a string | `"program":"P<LF>"` | exit 2 | control byte in a string at byte 177 (/context/program) |
| B04 | PI:18 | escape sequence | `"program":"\u0050"` | exit 2 | escape sequences are not accepted at byte 176 (/context/program) |
| B05 | PI:18 | numeral with a leading zero | `"W":0400` | exit 2 | noncanonical natural at byte 326 (/grant/W) |
| B06 | PI:18 | numeral with a sign | `"W":-1` | exit 2 | unexpected byte at byte 325 (/grant/W) |
| B07 | PI:18 | numeral with a fraction | `"W":4.0` | exit 2 | expected ',' or '}' at byte 326 (/grant/W) |
| B08 | PI:18 | numeral with an exponent | `"W":4e2` | exit 2 | expected ',' or '}' at byte 326 (/grant/W) |
| B09 | PI:18 | the word true | `"W":true` | exit 2 | unexpected byte at byte 325 (/grant/W) |
| B11 | PI:18 | a member name written twice | `"W":400,"W":400` | exit 2 | repeated member W at byte 331 (/grant/W) |
| B16 | PI:18 | byte order mark before the document | bytes EF BB BF before `{` | exit 2 | unexpected byte at byte 0 (<document>) |
| C03a | PI:25 | a context label that is no string | `"build":7` | exit 2 | expected a string at /context/build |
| C03b | ED:11 | grant W that is null | `"W":null` | exit 2 | expected a natural at /grant/W |
| C03c | ED:11 | grant that is null | `"grant":null` | exit 2 | expected an object at /grant |
| C13a | ED:11 | builtin_pool that is no list | `"builtin_pool":{}` | exit 2 | expected an array at /builtin_pool |
| C15a | ED:15 PI:33 | definition with root and rules | d gets `"rules":[]` too | exit 2 | definition d has either a root site or a list of rules at /program/definitions/d/root and /program/definitions/d/rules |
| C15b | ED:15 PI:33 | definition with neither root nor rules | d without `root` | exit 2 | definition d has either a root site or a list of rules at /program/definitions/d/root and /program/definitions/d/rules |
| C18 | PI:32 | declaration that is no pair of a name and a natural | `"declarations":[["a","2"]]` | exit 2 | expected a natural at /declarations/0/1 |
| C18b | PI:32 | declarations null | `"declarations":null` | exit 2 | declarations is an object or a list of pairs at /declarations |
| F01 | ED:120 PI:137 | another schedule string | `"schedule":"other"` | exit 2 | this increment defines the schedule with no external interruption only at /context/schedule |

Named only in a row, never made concrete: 137 ways, each with its start, message and row in `ways.log`. Among them are all limits: 100,000 input visits are admitted and 100,001 refused; 100,000 reserved labels are admitted and 100,001 refused; 100,000 reserved grounds plus one offered give "100001 pre-entry faults", one more reserved ground gives the walk error (PI:68, confirmed). The 64 openers meet real programs: 28 nested constructors around a variable are read, 29 are refused.

**Second list, from the code.** `code_list.py` takes the message texts out of program.ml, json_in.ml and driver.ml: 238, of which 98 were met by my runs. I read the other 140 by hand. They are of four kinds: other profiles and modes (B8, B11, B13, guards), inner checks for states that admission excludes, two texts that the reader makes unreachable ("written twice" of a definition or label, since a repeated member is refused first), and texts that my matching missed though they ran. I found no E3 refusal in the code that no page names. This is reading, not proof.

**The reverse.** `pages.py` is a second decider written from the pages. `fuzz.py` compares it with the evaluator on changed starts: kind, whole report, count and B14 place, and for bytes the offset of the first impossible byte. Bound: 4 seeds, 16,000 starts (486 skipped: other profile or unreadable key) and 16,000 byte strings. Disagreements: 0. All 21 causes came up in every seed. So apart from F2 I found nothing that the evaluator accepts and the pages refuse, or the other way round. Two early disagreements were faults of my own decider (the two walks were added together, and it ignored the 64 openers); I corrected it.

One known difference that ED:11 states and allows: the evaluator takes 8,000,000 bytes, the image 7,999,999 and an LF.

## Its cases as real starts

`translate.py` turns the desk notation into E3 documents and builds the expected locus from the table ED:79-98. **All 38 pairs, 21 controls and 10 contrasts can be translated; none is left over.** 107 starts, both observers, 214 runs: kind, exit, cause, locus, extras and count agree every time. Admitted 119, document 38, one ground 43, B14 4, several 10. The document errors name the intended field.

**The four range causes** were left symbolic, and run without trouble: Report11, 12, 13 (root, by its three loci), 15 (constructor), 18 (branch) and 24 (pattern) of byte-cases.json give the exact line, exit 0. In all, the 26 reports agree byte for byte under the given observer; under the other one the line differs only in the observer's name, and the three selection causes give an ordinary run, as ED:102 says. The 12 interruptions end with the given projection line. No descriptor is checked by any of these runs.

## Recount (`counts.py`)

| Claim | Found |
|---|---|
| 232 nonblank lines, 125 keyword lines, 276 marks | same, at the pin; its keyword list is taken as given |
| 231 modal mentions on 88 lines | same |
| 38 pairs = 19 pre-entry + 17 document + 2 B14; 21; 10 | same |
| 107 and 214 | same count of decisions; see F4 for what they are worth |
| 17 of 21 causes in the pairs | same; missing are the four range causes |
| 14 causes in choices.py | same, all in the table, all raised in its code |
| 24 rows C, 9 rows S | same |
| hashes: 12 inputs, 24 outputs, 3 in HANDOFF; line hashes | all right |
| start, freeze and finish times | NOT CHECKED, nothing to check them against |

## Quotes and line references

Checked at the pin, all right as cited: ED 9, 11, 13, 15, 65, 75, 77, 81-112, 120; PI 10, 12, 14, 18, 24, 32, 34, 56-63, 68, 112-128, 150; calls.py 342-365 (E3 stopped); choices.py 78-147, 149-175, 177-207, 210-233, 235-253; CHOICE 40, 80, 84; ANALYSIS 19, 102-111; MATCH 40-50; CASE 75-90; GUARDS 3-13; OUTCOME 75-92; DISPATCH 3; QUESTIONS 3. SYMBOLIC S08 cites PI 217-225 and FREEZE C23 cites E3 19-71: NOT CHECKED, outside this question.

What 9485e68 changed: EDITION.md nothing. PROGRAM-INPUT.md got nine lines on `a3b-pair` after line 125, so its counts would now be 236, 129, 284, 233 on 90, and its references above PI 125 move by nine. calls.py no longer stops every E3 start, and choices.py now reads the whole document first. So its proposal "integrate document validation with the grounds" has partly been overtaken. That is no fault of 0231. I did not review that new code.

## Controls of my own checks

Five evaluators with one planted fault each (`plant.py`, `plant.log`): root descriptor not counted, scheduled visit zero taken, B14 not through a let, disconnected site taken, range one too high. The comparison with changed starts fails on all five, `translate.py` on three, `ways.py` on four, `byte_cases.py` on two. The reader comparison fails 9 times when my model gives a repeated member one byte later (`fuzz.log`).

My own error: I first expected 27 nested constructors as the limit. The evaluator was right with 28. The PROGRAM-INPUT.md line numbers in EXPECTED.md were counted by eye and most are wrong; the right ones stand in an erratum appended there. Its rules are unchanged since before I opened the result.

## NOT RUN

Image intake (exit 3 and 2 of ED:11), descriptor binding (ED:9), failed output (exits 3 to 5 of the driver), the Windows command-line length, the probe image, time and memory of very large documents, the author's scripts.

## Usable now

- Its table of 21 causes with loci and extras, and the 107 translated starts: usable by the compiler side as admission tests, with the evaluator's lines as expected answers.
- `ways.py`, `WAYS-STARTS.json`, `pages.py` and `fuzz.py` of this review: usable to test an E3 reader, for example choices.py `document`. PROPOSED, needs its own review.
- Not usable: 0231 as proof that the list is complete, and `desk_model.py` as a checker.
