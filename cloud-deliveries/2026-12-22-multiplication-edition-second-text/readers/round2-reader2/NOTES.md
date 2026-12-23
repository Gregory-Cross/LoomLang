# Notes of the second reader

Method: every event, amount, name and member was decided from EDITION.md and MEMBERS.md. A small helper only filled constant members, sorted keys and printed. Consulted besides: E3-EDITION, MATCH, UNMATCHED, and parts of SHIFT (searches), DIVISION-PRICE, EXAMPLE.

## Places that left a choice

1. **`activation` in the line `rule-selection`** (unmatched-after-division, line 6). MEMBERS, private-structure: "`activation` (the running one)". Private-event: "each call takes the next number when it commits". MATCH.md: heads are tried "in the new callee activation". Reading A: 1, the caller, because the line has a separate member `callee_activation`. Reading B: 2, because the call has committed and its activation runs. Literally B is at least as good. Taken: A. **Different bytes are really possible.**
2. **`definition`, `occurrence`, `site` in `rule-selection`**. Only listed as common, with no value. Reading A: the site of the call (d, n0). Reading B: the ruled definition f, which has no occurrence to name. Taken: A, supported by "`visit`: of the call" and by `target`. Different bytes possible, but unlikely. For the analysis lines too the common site is never said to be that of the analysis; only `visit` says so.
3. **`expression` in `symbolic_deficit`** (shr-5-4-W, certified-small-2). "`max(0,E-C)` with E of the operation". E is replaced, C stays a letter? Reading B puts the number for C too. Taken: letter C, since `C` is its own member and the work expression keeps `W`. No example shows a refused WorkCheck. Small risk of different bytes.
4. **Far row of `shr` when WorkCheck is refused** (shr-5-4-W). MEMBERS titles the table "WorkCheck, refused, for a row with size pass", but the far row "has no SizePass" (E4-b), so by MEMBERS alone it takes the short table `affordable`, `phase`. E4-b says "also a refused WorkCheck with its `width_evidence`", which decides for the long table. `size_pass` and `symbolic_deficit` come only by implication. Same tension for `requested` ("a row with a size pass"), where both readings give [24,1]. Careful readers agree if they read E4-b; the title in MEMBERS should say "sized row".
5. **Order of `pending_primitives`** (member-yes, member-stopped). The rule "outermost first" stands under `pending_arguments`; "The same holds for ..." can be read to cover only the last sentence (frames of callers) or all. Taken: all, outermost first. Low risk.
6. **`completed` inside an outer frame**. In member-yes the frame of `and` keeps [n6] while `shl` is evaluated. Clear from "children already obtained".
7. **`child_sites` of a call**. The name says sites, the value says "the occurrences of the arguments". Taken: `["n1"]`, not `["d.n1"]`. No real risk.
8. **Certified stop with C = 0**. D "is the same expression with C added to `minus`. This holds also if C = 0", so D equals S, `minimum` is the expression, `exact_*` are null, `deficits` is [null,null]. Clear, but unusual enough to deserve an example.
9. **`private_projection_accesses` of a failure**. "`[]` for a stop"; a failure is no stop, so the whole argument is read, each item with `failure_argument`. Clear from the item's table.
10. **Installed none** (without-constants). Its slot is `["builtin","empty-tuple"]`, though value 1 of the run is also an empty tuple. This needs the installed none to be built over the installed empty tuple; E4-c only gives both names and never states the slot. No other reading is reasonable.

## Text against example and old pages

- EXAMPLE.md agrees with the text at every place I used. Its division is the same as in divmod-stop-commit; after writing, my lines 1 to 4 differed from it only in the start's name, the schedule and `terminal.stop`.
- EXAMPLE.md was not needed to decide any value. It has no refusal, structure line, `pending_construction`, `pending_arguments` item, wrong kind or failure.
- Old pages were needed for no value; for item 1 I looked at them and they lean to the reading I did not take.
- E3-c (hits, `interned`, reuse of a formed value) contradicts E4-c; the opening rule "this text holds for E4" settles it.
- E3-d/B14 and the grounds: none of the ten starts has a ground or a direct analysis operand.
- EDITION.md refers to files not given to me (`runtime/a4_nat.h`, `cases/`, `compiler/m2/...`). None was needed.

## Amounts used

| Start | Selected priced event | What was left | Ending |
|---|---|---|---|
| shr-5-4-W | (24,1), R 1, T 16, gamma 1 | [23,1] | work, [1,0] |
| divmod-7-8-WC | (68,7), R 7, T 40, gamma 14 | [67,6] | work, both short, [1,1] |
| divmod-stop-commit | (100,6) | [100,6] | timer after Commit |
| equal-values | add (29,3) twice, tuple (13,4) | | returns, paid [77,10] |
| member-yes | shl (30,3), and (37,3), compare (24,2) | | returns 1, paid [97,8] |
| member-stopped | shl (30,3), and (37,3) | | timer after Commit, paid [71,6] |
| shl-0-9-F | (66,1), R 16, T 24, gamma 21 | [66,1] | returns 0 |
| certified-small-2 | certified, b = 3 = bits(1)+2 | [1,0] | work |
| unmatched-after-division | divmod (100,6), call (1,0) | | failure of f, paid [104,6] |
| without-constants | empty tuple (1,1), xor wrong kind (6,0) | | returns none, paid [9,1] |
