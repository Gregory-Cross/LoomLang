# 0311 EXPECTED, part one

Written 2026-12-23T05:18:55Z, before opening FIRST-PROGRAM.md, REPORT.md or any script. Seen so far: the file list of the delivery, the card, the title and last lines of EDITION.md.

## What a good first page must give a newcomer (programs a little, knows nothing of Loom)
1. In the first ten lines: what Loom is, what it is for, what the reader will have at the end, and the time and disk space it takes.
2. A list of what must be installed before (system, compiler, Python, git, unzip...), with a command that checks each.
3. A first result fast (under 5 minutes) and a second route if the build fails. If the build is long: say how long, and offer the browser playground first.
4. Commands that can be copied in order, each saying in which folder it runs, and what it should print.
5. A pinned version (commit) reachable by the public, so the page does not rot.
6. Each word of Loom (carrier, theory, grade, grant, handler, arm, occurrence, observer, price...) explained before or where it is first used.
7. The smallest program shown whole and explained line by line, incl. what surrounds it.
8. How to read the output; how a refused, a stopped and a returned run differ.
9. An exercise in which the reader changes something, the answer, and what the common mistakes print.
10. How prices come about, so that the reader could compute one.
11. No claim that a page cannot support (e.g. "proves", "always", "any machine").
12. Where to go next.

## What could be wrong (each will be tried)
| Id | Risk | Case that shows it | Prediction |
|---|---|---|---|
| E1 | The commit or branch isn't public, or the clone lacks a needed file | fresh clone, no credentials | the base commit is public; the page's own programs, being in an unmerged delivery, may NOT be in the clone |
| E2 | The build needs an unnamed package or a specific compiler | empty HOME, commands as printed | likely at least one unnamed need (m4, unzip, GMP) |
| E3 | The build only works on Windows or in PowerShell | run on Linux | likely extra steps |
| E4 | Printed output differs from the real output | compare text | same, perhaps shortened without saying |
| E5 | Prices wrong | own sums for hello, cut, list-add, search | right |
| E6 | Two observers differ where the page says they agree | both observers on 7 programs | same result; records differ in header |
| E7 | A checker that never fails | plant a wrong expectation | it fails |
| E8 | Mistakes give messages the page doesn't explain | missing comma, wrong label, wrong grant, wrong occurrence | most are unexplained |
| E9 | Words too late | the running log | several: grade, observer, occurrence, evidence |
| E10 | Playground is much faster to a first result | time both | playground: seconds; page: 5 to 30 minutes |
| E11 | The 7 programs don't run in the playground (options unsupported) | loom.js in node | most run; rules or import parts perhaps not |
| E12 | An overclaim ("proves", "exact" without stating the bound) | reading | one or two |

Verdict rule: RETURN if a newcomer can't reach the first result by the page's own commands plus one obvious repair, or if a central statement on Loom is false. NITS if small repairs do.

## Part two, appended 2026-12-23T05:21:58Z
After the first reading of the page, REPORT.md and EDITION.md; before opening replay.py, practice.py, check-page.py, EXPECTED.json or runs/, and before the first run of the evaluator. Own sums (prices.py) were already done and are the prediction.

| Program | Own prediction, from the rows of E3-b |
|---|---|
| hello | (2,0), 2 paid events, 2; selected debit (1,0), left (0,0) |
| cut | (1,0), 1 paid event, stop on work, short by 1; no result |
| list-add | (74,5) = 1 + 5+5+28/2 + 6+29/3; 12 events; 6 |
| rules, rules-fallback | (4,0) each; 2 and 0 |
| search | (406,30), 46 events, the pair (3, equal) |
| search-odd | (332,22), 40 events, none; its selected site f.check is never reached, so debit (0,0) and the final balance (168,28) |

Planned faults: result 99 for hello in a copy of EXPECTED.json (exit not 0); a price row off by one in prices.py must break agreement.
Planned mistakes: missing comma; wrong label; grant without C; grant as text; wrong occurrence in the selection; an unknown site name; the old output folder again.
Prediction: Loom's reader gives exit 2 with a message for the document mistakes; wrong occurrence gives an exit 0 "pre-entry" line in linked-exact only, which practice.py may not treat as a refusal. The page explains none of it.
Claims to test in the page: "a paid event" as the meaning of a site ("priced site"); "Three slot selections" 5+5+6; "Indices 0 and 1 have width one"; "The file ... no new-form name"; line 118 "two private-event lines have event_debit, committed_pair, and settled".
Already seen: the installer cannot finish here, as gmplib.org is not allowed by this machine's network. build.sh links neither GMP nor Zarith, so I predict the evaluator builds from any OCaml 4.14.1 alone.
