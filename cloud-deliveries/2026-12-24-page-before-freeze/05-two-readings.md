# 5 · Places that can be read in two ways

EDITION.md, MEMBERS.md and DIVISION-PRICE.md read once from the first to the last line, with eleven patches, by me and by two readers who had only these files. Listed is what gives other bytes, another exit or another verdict. "Settled" means that another sentence of the page or of edition 3 decides. Runs: [results/odd.txt](results/odd.txt), [odd2.txt](results/odd2.txt), [odd-image.txt](results/odd-image.txt), [ruled.txt](results/ruled.txt). The Lean text was looked at by reading only; it has no limits of a machine and no document errors by words.

## To be mended: patch 12

| | Place | Two readings | Start on which they differ | Evaluator, programs, judges, set |
|---|---|---|---|---|
| 1 | E4-e: "a lack of storage for the line of an event" | only the line / also the result | `d(x) = ⟨x⟩`, the tuple's block refused: `memory guard` allowed or not | our programs tell it; both judges say "incomplete"; the set has no such start, it needs a machine without room. [02](02-tables-after.md) |
| 2 | MEMBERS, "The lines of a run": a call "interrupted by the schedule" has no `rule-selection` line. And one stopped by the build? | has the line, since only the schedule is named / has none, since E4-e lets only a refused call have it | a call of a definition with rules while 64 are open: one line more or less | our programs write none (`stack guard` and `memory guard`, both run). **A program that follows the letter of MEMBERS is "different" for the runner, and `a1_compare.py` allows no such line** |

## Settled, no change needed

| | Place | Two readings | Smallest start | What decides, and what the programs do |
|---|---|---|---|---|
| 3 | E4-a, "No two labels hold equal contents" | the count of a case belongs to its contents or not | ⟨⟩, option.0(⟨⟩) with count 2 and with count 3 in the pool, both unused | it belongs to them: the count is a part of the written value. Evaluator and compiled program both run it, exit 0, 3 lines; the Rust evaluator compares the same by reading. **The set has no such start** |
| 4 | E4-a, `offered` holds a "handle", a name that `admissions` maps | not mapped: a document error, exit 2 / a ground, one line | `"admissions":{}` | the ground `unadmitted-handle`: E4-d keeps E3-d's table. Evaluator: ground. In the set |
| 5 | E4-a, "one of them or both are missing, that is a ground" | one ground / two | `"grant":{}` | one: E3-d, "Count absence of W, C or both once". Evaluator: one. Only the evaluator was asked |
| 6 | E4-d, the screen "gets exit 2 and no line" | before or after a single ground | no C, and an analysis as an operand of `mul` | after: "The screen of E4-d comes last". Evaluator: the ground, exit 0 |
| 7 | MEMBERS, `head_coverage`, a head (v, v) | covered or not | f(x,y) with the one head (v,v) | never in a record: it is the ground `duplicate-pattern-variable`. In the set |
| 8 | E4-a, empty `rules`; a head with too many patterns | runs or not | f with `"rules":[]` | grounds `empty-rule-definition`, `rule-head-arity`. In the set |
| 9 | E4-c, first rows: "any other value of the pool" against an unused empty tuple | its label / the builtin name | ⟨⟩ unused under "e", and a `compare` | the builtin name: the word "uses" is there for this. Evaluator: builtin |
| 10 | E4-a, "The written order of members is preserved" | the echo of `grant` too | grant with W before C | sorted: MEMBERS, "Sort the members of every object". The example shows it |
| 11 | E4-e, can the schedule choose the entry | yes / document error | `["d","entry",1]` | yes: an event is "the entry, …"; E3-e names it. Evaluator: stops there, exit 0 |
| 12 | E4-e, exit 2 and a line `refused:`, but lines on standard output, for a legal document | a refusal, so a difference / no answer, so incomplete | the right first line, then exit 2 | incomplete, if the bytes are right: a refusal has "nothing on standard output" (E4-f). The runner says so |
| 13 | E4-e, `stack guard` at an event that is no call | allowed / a difference | `stack guard` at a literal | a difference: "met only at a call". Both judges take it only at a call |
| 14 | the same at a self-call that jumps | allowed / a difference | a definition whose whole result is a call of itself | a difference by the page, as such a call tests no depth. The runner says "incomplete" at any call: it may claim less |
| 15 | E4-e, the build's own stop where the start orders a stop at `hold` | difference / incomplete | a stop ordered at `hold` of a `mul`, `memory guard` in its place | a difference by the page, since patch 11 fixes the order. Both judges say "incomplete": they may claim less |
| 16 | "stop of the build" (E4-f, MEMBERS), but an evaluator is a build too | an evaluator may write it / may not | `memory guard` from an evaluator | may not: E4-e says "of a compiled program", and EDITION.md goes before MEMBERS. A judge sees only bytes and says "incomplete" |
| 17 | "can be told" and "Then it writes" | may / must | 64 calls open, the program just breaks off | may: "breaks off without a word, it is incomplete all the same". The verdict is the same |
| 18 | MEMBERS: the projection is "the last line of every run that entered" | also of a run that meets a limit | a result too long for the build | not of that: E4-e, "no whole projection", and EDITION.md goes first |
| 19 | E4-f: the two comparers and "a run that ends in a stop" | refusals for W or C too, or not | W = 0 | a sentence about two tools, true either way: both give no agreement for a refusal either |

DIVISION-PRICE.md: no place found.
