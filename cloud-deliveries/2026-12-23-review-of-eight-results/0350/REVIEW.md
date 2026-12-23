# Review 0350: a newcomer's table of the evaluator's messages

**Verdict: RETURN for the page as delivered. With `QUICK-ERRORS-corrected.patch` I would show it to strangers.**

Reviewed: `QUICK-ERRORS.md` (the page) and `PROPOSED-WORDS.md` (better wordings) in `dot-deliveries/2026-12-23-DOT-0350-WHAT-THE-MESSAGES-SAY/`, against the repository at 3240bc18. The page explains what the reference evaluator writes when a start document is faulty.

- Every message the page quotes is real: 24 runs, all as quoted.
- Its advice is wrong for four kinds of common slip, and most slips aren't on it. Of my 57 beginner mistakes, 15 have a row or note, 8 are partly covered, 5 are only named without advice, and 29 are missing.
- Of the 17 proposed wordings, two are worth a change to the evaluator, both in a different form. I add one correction of my own. The other 15 should stay out.

Unless marked otherwise, statements here are SOURCE: I ran them or read them in the file named.

## Findings

**1. Line 9 sends the reader down a wrong road.** "missing member … | Add the required member at that path". Misspell only the profile in the page's own healthy start (`a3a-pair` → `a3a`). The answer is `missing member fixture_key at /fixture_key`. Add that member, as the page says, and the next answer is `the family or edition of the fixture key is missing or inconsistent`. The cause is that an unknown profile is read by the rules of another profile. If the program adds or subtracts, the same slip says `unknown B8 primitive` (mistake 20). *Correction:* an exception in that row and a row for `unknown B8 primitive`.

**2. Line 25 blames the wrong field.** "unknown site d.n9 …; the wrong reference was in the root field". Leave out the site `n1` and keep `root` right: the message has the same form (`unknown site d.n1 at …/sites/n1`). The path shows the missing site, and any reference to it can be the wrong one. *Correction:* look at `root`, at rule bodies and at the other sites.

**3. Line 17 covers `unknown definition` only for `entry`.** A misspelt call gives `unknown definition duoble at /program/definitions/duoble`. That path doesn't exist in the document, and nothing says which call is meant. *Correction:* a second row.

**4. Line 13 gives one cause for two.** "The value ended and another member began without a separator." `"C":200.5` gives the same message. A comma there, as advised, gives a new refusal, `expected '"' at byte 333 (/grant)`. *Correction:* name the decimal point.

**5. Line 2, the place of a missing mark.** "The location can point just after the missing token." The reader first skips blanks, so the byte is where the token was expected. With the comma missing before a line break it is on the next line (byte 336, where the value ends at 332). *Correction:* say so.

**6. Counts (lines 4 and 19).** "All 15 distinct tool-error families". They are 15 mutations but 14 families: `missing member program` and `missing member parameters` are one message, and the page counts `parameters` both in its second row and among the "other" ones. The rest agrees with the author's own table: 200 = 150 refusals + 10 reports + 10 work stops + 30 returns. I didn't repeat those 200 runs. A reader gains nothing from the sentence, so the patch drops it.

**7. "the same pinned Linux evaluator" (line 4).** The repository pins a Windows build. The Linux one is a teaching build. "unknown root site" (line 19) is no message: the evaluator writes `unknown site d.n00`.

**8. The start isn't on the page.** "save the supplied healthy example" names no file. *Correction:* the page now contains the start, on `a3b-pair`, and the command. I ran both from the page's text in `sh`.

**9. Missing slips that beginners make.** They include a local written `p` for `d.p`, a branch binder by case number, `site … has two parents`, `unreachable site`, wrong argument counts, an undeclared choice (`the start has 2 pre-entry faults`, which names neither fault nor place), hexadecimal and byte-count slips, and a grant left out.

## My mistakes

Each is one change away from a start that returns 14 under both observers. Undoing the change is the repair. "Named only" means that the page lists the message with no advice but to compare with a working example. The last column is about the corrected page. The five that are still missing have a message with the exact path, or a cause that says what is wrong.

| # | One change | Exit | Message (stderr) or report | On the page? | Its advice | Named place | Corrected page |
|---|---|---|---|---|---|---|---|
| 01 | missing site | 2 | `unknown site main.nought at /program/definitions/main/sites/nought` | partly | wrong: blames `root`, which is right | names the missing site, not who asks for it | yes |
| 02 | call with two arguments | 2 | `argument count at main.dbl at /program/definitions/main/sites/dbl/2` | no | - | right | yes |
| 03 | unknown definition called | 2 | `unknown definition duoble at /program/definitions/duoble` | partly | wrong: sends you to `entry` | a path that doesn't exist | yes |
| 04 | local without the definition's name | 2 | `unbound local p at main.s at /program/definitions/main/sites/s/1` | no | - | right | yes |
| 05 | branch binder by case number, not position | 2 | `unbound local main.look.b1 at main.x at /program/definitions/main/sites/x/1` | no | - | right | yes |
| 06 | catalogue cycle | 2 | `pool reference y7 holds itself at /pool/y7/4` | no | - | right | yes |
| 07 | site cycle | 2 | `site main.look has two parents at /program/definitions/main/sites/look` | no | - | the analysis; "two parents" hides that it is a cycle | yes |
| 08 | grant W a string | 2 | `expected a natural at /grant/W` | yes | right | right | yes |
| 09 | grant negative | 2 | `start document: unexpected byte at byte 101 (/grant/W)` | yes | right | right | yes |
| 10 | grant W left out | 0 | report `missing-required-grant` | no | - | right (no path, the cause names no W) | yes |
| 11 | grant too small | 0 | `{"stop": {"axis": "work"}}` | yes | right | right | yes |
| 12 | literal names no catalogue entry | 2 | `literal outside the pool at main.nought at /program/definitions/main/sites/nought/1` | yes | right | right | yes |
| 13 | literal written as a number | 2 | `expected a string at /program/definitions/main/sites/nought/1` | no | - | right | yes |
| 14 | admission names no catalogue entry | 2 | `admission to an unknown pool reference y8 at /admissions/h0` | no | - | right | yes |
| 15 | offered handle not admitted | 0 | report `unadmitted-handle` | yes | right | right | yes |
| 16 | unknown operation in prim | 2 | `unknown E3 primitive at /program/definitions/double/sites/sum/1` | named only | only "compare" | right | yes |
| 17 | add without prim | 2 | `unknown site form at /program/definitions/double/sites/sum/0` | named only | only "compare" | right | yes |
| 18 | prim operands not in a list | 2 | `expected 3 elements, found 4 at /program/definitions/double/sites/sum/3` | no | - | right | yes |
| 19 | unknown node word | 2 | `unknown site form at /program/definitions/double/sites/sum/0` | named only | only "compare" | right | yes |
| 20 | profile misspelt | 2 | `unknown B8 primitive at /program/definitions/double/sites/sum/1` | no | - | **wrong**: blames `prim`, the slip is in `context` | yes |
| 21 | schedule misspelt | 2 | `this increment defines the schedule with no external interruption only at /context/schedule` | no | - | right | no |
| 22 | member name misspelt | 2 | `unknown member offerd at /offerd` | yes | right | right | yes |
| 23 | builtin_pool left out | 2 | `expected reserved roots at /builtin_pool` | no | - | right, "reserved roots" isn't the member's name | yes |
| 24 | admission_mode added | 2 | `field outside a3b-pair at /admission_mode` | no | - | right | yes |
| 25 | choice not declared | 2 | `the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined` | no | - | **none given** | yes |
| 26 | case number out of range in the pool | 0 | report `root-case-number-out-of-range` | no | - | right | no |
| 27 | one value under two names | 2 | `two pool references hold one natural: the pool is interned by content at /pool/naught` | no | - | right | yes |
| 28 | a site used twice | 2 | `site double.l has two parents at /program/definitions/double/sites/l` | no | - | right | yes |
| 29 | a site nobody uses | 2 | `unreachable site in main at /program/definitions/main/sites/spare` | no | - | right | yes |
| 30 | tuple of numbers in the pool | 2 | `expected a string at /pool/pair/1/0` | no | - | right | yes |
| 31 | branch missing and no else | 2 | `unreachable site in main at /program/definitions/main/sites/nought` | no | - | the orphan site, not the missing `else` | yes |
| 32 | option declared again | 0 | report `built-in-choice-redeclared` | no | - | right | no |
| 33 | selection of an unknown site, linked-exact | 0 | report `unknown-occurrence` | yes | right | right | yes |
| 34 | selection of the case_of, linked-exact | 0 | report `structural-selection` | partly | right | right | yes |
| 35 | selection without visit | 2 | `expected 3 elements, found 2 at /selection/2` | no | - | right | yes |
| 36 | trailing comma | 2 | `start document: expected '"' at byte 865 (<document>)` | named only | only "compare" | right object, byte after the comma | yes |
| 37 | duplicate key | 2 | `start document: repeated member zero at byte 179 (/pool/zero)` | yes | right | right | yes |
| 38 | single quotes | 2 | `start document: expected '"' at byte 1 (<document>)` | named only | wrong: no comma is extra | right | yes |
| 39 | missing comma | 2 | `start document: expected ',' or '}' at byte 164 (/pool/seven)` | yes | right | right | yes |
| 40 | last brace forgotten | 2 | `start document: expected ',' or '}' at byte 864 (/program)` | yes | right | right | yes |
| 41 | a comment | 2 | `start document: unexpected byte at byte 0 (<document>)` | partly | "inspect the byte" | right | yes |
| 42 | byte-order mark | 2 | `start document: unexpected byte at byte 0 (<document>)` | partly | "inspect the byte" | right, the byte is invisible | yes |
| 43 | leading zero | 2 | `start document: noncanonical natural at byte 102 (/grant/W)` | yes | right | right | yes |
| 44 | decimal point | 2 | `start document: expected ',' or '}' at byte 104 (/grant/W)` | yes | **wrong**: a comma gives a new refusal | right | yes |
| 45 | key differs from batch/start | 2 | `the key differs from the document's batch and start at argv[1]` | yes | right | right | yes |
| 46 | observer misspelt | 2 | `unknown observer linked_exact at argv[2]` | no | - | right | yes |
| 47 | odd hex | 2 | `Invalid_argument("argv[4]: unpaired hex digit at 1728")` | no | - | right | yes |
| 48 | plain JSON in place of hex | 2 | `Invalid_argument("argv[4]: unpaired hex digit at 864")` | no | - | misleading: "unpaired hex digit" | yes |
| 49 | byte count one short | 2 | `Invalid_argument("argv[4]: standard input goes on after the stated byte count")` | partly | right | right | yes |
| 50 | byte count one over | 2 | `Invalid_argument("argv[4]: standard input ends before the stated byte count")` | partly | right | right | yes |
| 51 | two offered handles | 2 | `a handle is offered twice at /offered/1` | no | - | right | no |
| 52 | entry misspelt | 2 | `unknown definition mian at /program/entry` | yes | right | right | yes |
| 53 | root left out | 2 | `definition main has either a root site or a list of rules at /program/definitions/main/root and /program/definitions/main/rules` | yes | right | right | yes |
| 54 | export misspelt | 2 | `this increment defines export b only at /context/export` | no | - | right | no |
| 55 | true in the document | 2 | `start document: unexpected byte at byte 172 (/pool/zero)` | partly | "inspect the byte" | right | yes |
| 56 | no parameter | 2 | `unbound local main.p at main.s at /program/definitions/main/sites/s/1` | no | - | the use, not the empty parameter list | yes |
| 57 | choice misspelt in case_of | 0 | report `undeclared-analysis-choice` | no | - | right | yes |

## The proposed wordings

*Premise.* The author's premise is that a separate help page is cheaper than a change to the evaluator, because frozen texts would move. For most rows that holds. It isn't derived: `PROPOSED-WORDS.md` gives no count. Here is what really moves.

*Fixed price, paid once for each evaluator edition, however many messages change.* The source digests in `run.py`, the staged digests, both image digests, and `RUNNER_SHA256` in `compiler/m2/development/stream_reference.py`. For `program.ml` also the byte positions in `program-sites.json` and `guard-sites.json` and their digests (1,573 of them stand after the first message helpers, 1,107 after the definition check). `json_in.ml` has no such positions. Then a build and a replay of 13 suites on both images, and a review.

*What doesn't move.* No suite start is refused with exit 2: 904 of 904 runs exit 0 with an empty stderr. A reworded refusal therefore changes no bound record. Frozen files under `compiler/m2/frozen` show an older image and stay as they are. They cost something at the next replay, where a difference has to be explained, and `compiler/m2/a1_compare.py` matches the old words by pattern.

*What does.* The causes in reports are record bytes. With one letter of `unadmitted-handle` changed, 8 of 13 suites differ.

| Current message | Change? | What would move beyond the fixed price, and why |
|---|---|---|
| `expected '"'` (extra comma) | **Yes**, as `expected a member name in double quotes` | Nothing frozen. The pattern `start document: expected .+` still matches. The author says the scanner needs more context. It doesn't: this check can only fail at a member name. The advice "remove an extra comma" should stay out, because single quotes give the same message. |
| `unknown site` at the missing site | **Yes**, same words, but the path of the reference | 2 frozen stderr files (one start, two observers). The pattern still matches. The present path names a place that isn't in the document. The author's two-path wording needs a new form of location: no. |
| `unknown definition` in a call (not on the author's list) | **Yes**, same words, path of the call | No frozen file. The same defect as above. |
| unknown entry definition | No | The path is already `/program/entry`. |
| unknown member | No | "Did you mean" needs a rule for ties. The path is exact. Two scripts carry the words. |
| missing member | No | The path is exact. "Supply the resolved program object" fits one member only. |
| expected a natural | No | 2 frozen stderr files and a pattern. "2000" as an example is wrong for a case number. |
| unexpected byte | No | Nothing frozen, but the scanner would need the context. The path and the page do it. |
| noncanonical natural | No | 4 frozen stderr files and a pattern. The page explains the word. |
| expected ',' or '}' | No | "Before the next member" is false for a decimal point and for a document cut short. |
| repeated member | No | 4 frozen stderr files and a pattern. The message is already clear. |
| unknown pool entry form | No | Nothing frozen. The permitted forms depend on the profile, so they belong on the page. |
| literal outside the pool | No | 4 frozen stderr files and a pattern. The path leads to the word itself. |
| unknown site form, unknown E3 primitive | No | 7 frozen stderr files for the first, a pattern for both. The path leads to the word itself. |
| `unadmitted-handle` | No | Record bytes: 8 suite digests, 32 frozen files, the C runtimes, two edition descriptors and the playground. |
| `visit-zero`, `unknown-occurrence` | No | Record bytes: the C runtime, the E3 descriptor and byte cases, 2 frozen files each and the playground. One suite record has `unknown-occurrence`, none has `visit-zero`. |
| visit 2, zero work | No | These aren't messages. The page says it. |

**When.** PROPOSED: apply the three "yes" rows with the next evaluator edition that is opened for another reason, not on their own. The fixed price is then paid anyway, and until then the page covers the gap. If they are applied, three rows of the page change with them.

The author's INFERENCE at line 24, that an entry-only hint must not be applied to every `unknown definition`, is right. The page itself doesn't follow it (finding 3).

**An open point for the owner.** `the start has 2 pre-entry faults` names nothing. The pages fix no order, and that is the reason given, but an unordered list would claim no order. This text stands in the C runtime and in 33 frozen files, so it is a design question and not a wording.

## Patches

All three apply with `git apply` on a copy, together, and were tested there.

- `QUICK-ERRORS-corrected.patch` changes the delivered page. If the delivery folder must stay as it is, use the next one alone.
- `QUICK-ERRORS-into-repository.patch` adds the same page as the new file `reference/ocaml/QUICK-ERRORS.md`. No other page links to it yet.
- `PROPOSED-three-messages.patch` shows the three "yes" rows in `program.ml` and `json_in.ml` at 3240bc18. **Don't apply it as it stands:** it doesn't renew the digests or the site tables. Staged and built on Linux, it changes exactly 4 of my 57 mistakes (1, 3, 36, 38), a rule body with a missing site is named at `/rules/1/body`, and all 904 records keep their digests.

## What holds, and how I checked it

- `mistakes.py`: 57 mistakes and 2 healthy runs. Fixed and run before I opened the author's tables. Mistake 57 was added later, for a cause that the corrected page names.
- `page_rows.py`: 34 runs from the author's healthy start: 24 for the rows and notes of the page, 10 for other slips with the same messages. The fault planted (two expectations swapped) was caught. My first byte offsets were typed by hand and wrong by one. The script now computes them.
- `check_page.py`: 41 checks of the corrected page: each quoted message was heard, each cause was reported, and the page's own start and command work. Names and paths in messages are compared loosely. Three planted faults were caught.
- `replay_suites.py`: 904 runs, 13 suites, all digests as bound. A planted change of one cause was caught in 8 suites.
- `frozen_census.py`: searches 9,273 files for 19 texts. A search finds candidates. It doesn't prove that nothing else depends on a text.
- The notes on observers hold: `ordinary` ignores visit 0 and an unknown site, `linked-exact` reports them, and visit 2 gives a debit of [0,0].

`RESULTS.txt` has the short log.

## NOT RUN

The probe image and the pinned Windows build. The author's 200 + 40 + 17 runs and scripts. Their Linux build has another digest than mine (`c2712bb7…` against `0324e185…`). Every message I compared was the same. The author's list of 379 source lines, beyond the messages above. Whether every message of the evaluator can be reached. The effect on frozen files by replay (I searched for texts only). Any test with a human newcomer.
