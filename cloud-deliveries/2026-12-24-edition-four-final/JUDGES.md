# How a run is judged: the repairs, read and completed

| Repair, read by me as its second reader | Verdict |
|---|---|
| `mend/1-older-division` | **PASS**, taken as it is. The mark that decides exists for a4-pair alone (SOURCE: `B8.price` and its one caller). Without it the older suite `b8` fails, with it all 13 pass |
| `mend/last-series/2-and-3` | **PASS WITH ONE CHANGE**: exit 2 with any words that aren't white space still counted as a refusal in `stream_compare`. The rule below takes its place |
| finding 4a, and the same in `dot/0552` | mended by a rule, not by the list `BROKE` |

## The rule

**Exit 2 is a refusal only if a line on standard error begins with `refused:`, `program:`, `document:` or `reader:`.** Any other exit 2 is no answer. It stands in E4-e, and E4-f and the set's README point to it.

**What programs say when they refuse** (SOURCE, `results/words.txt`: 836 documents, 179 refused by our evaluator):

| Program | Its words | Counts |
|---|---|---|
| our evaluator | always `program: ... at /place` | yes |
| the evaluator in Rust, `contrib/evaluator-rust` | always `document: ...` or `reader: ...` | yes |
| the playground | its messages begin with the place, such as `pool "x": ...`. It is a page and no command: it has no exit and no error stream | whoever wraps it puts `refused:` before |
| compiled programs | `m1 child: ...`, **also for a fault of their own**, such as `retain overflow`, with the same exit 2 | new: they say `refused: ...` first, only where the document is at fault |
| OCaml, Go, Python without room, or called wrongly | `Fatal error: exception Out_of_memory`, `fatal error: runtime: out of memory`, `can't open file` | no |

No program says "refuse" by itself. So a judge can't read the claim from free words, and the page has to fix it.

**Its premise:** a runtime that breaks down never begins a line with one of the four words. The smallest case against it is a C program whose file is called `program` and that ends with exit 2 after `program: out of memory`. Nobody here has one.

**Other answers, and why not** (PROPOSED to nobody, set aside):
1. A list of the words of breakdowns (`BROKE`). It has to know every language, and Python's "can't open file" already slipped through it.
2. `refused:` alone. Cleaner. But then our evaluator must say it for a document that it can't read, where it can't know the edition, and that changes the words that three kept comparisons of edition 3 read. The page would also turn away an evaluator that nnevess wrote before there was a rule.
3. The claim as a line of JSON, or another exit than 2. Each breaks every program there is, for the same gain.
4. Refuse to judge: count each exit 2 as no answer. Then no program could ever pass a refusal.

**Found on the way.** Our own evaluator broke the rule: more than 8,000,000 bytes ended with `Fatal error: exception Invalid_argument(...)`. The page wants a refusal there, so it says `program: a start of more than 8000000 bytes` now. `a4_texts.py` saw it. And with a wrong key or observer in the command it said `program: ...` with exit 2, so a refusal passed under a wrong command. Now it says `command: ...` and ends with 1. The independent reader saw that; `a4_ends.py --reference` tests it.

## The table of 18

SOURCE: `checks/judges.py`, the reviewer's program with the new words and more silent and crashing ends; made-up runs in all rows but 18, two seeds on the final tree ([results/judges.txt](results/judges.txt)).

| No | Written | Ended | Due | The runner of the set | `a1_compare` | `stream_compare` |
|---|---|---|---|---|---|---|
| 1 | the record | 0 | match | right | right | right |
| 2 | the record | not 0 | no answer | right | right | right |
| 3 | a beginning or nothing | 0 | difference | right | right | right |
| 4 | a beginning | not 0 | no answer | right | right | right |
| 5 | nothing | 2, with the line | difference | right | right | right |
| 6 | nothing | 2, silent or other words | no answer | right | right | right |
| 7 | nothing | other | no answer | right | right | right |
| 8 | other bytes, or more | any | difference | right | right | right |
| 9 | its own stop, whole | any | no answer | right | right | right |
| 10 | its own stop, cut | any | no answer | right | right | right |
| 11 | its own stop with a fault | any | difference | right | right | right |
| 12 | an ordered stop with the build's word | 0 | match | right | never asked | says no answer |
| 13 | refusal due: nothing | 2, with the line | match | right | right | never asked |
| 14 | the same | 2, silent or other words | no answer | right | right | never asked |
| 15 | the same | 0 | difference | right | right | never asked |
| 16 | the same | other | no answer | right | right | never asked |
| 17 | the same, but something written | any | difference | right | right | never asked |
| 18 | a missing or foreign file | – | doesn't count | its own check | its receipts | its receipts |

**Why "never asked" is no fault.** E4-f now says it: a judge may claim less than the section, never more. The two comparers never call a run that ends in a stop an agreement, whoever ordered it; that is older than edition 4 (`CONFORMANCE.md`: a match of two cuts "passes only the fuel claim", the comparison stays incomplete). No row of `a1_compare` can be made for an ordered stop, and `stream_compare` compares streams, which a refused document doesn't have.

**One more place where a judge claimed more than the page.** `a1_compare` wants our images to give the right reason for a refusal. If the claim is there and the reason is another, it said "difference"; the page leaves the words free. Now it says incomplete, and our row still doesn't pass.

**The same with words beside a right record.** With the whole right record, exit 0 and any line on standard error the runner says match, since E4-f compares output and exit. `a1_compare` said "difference"; now it says incomplete.

**An independent reader** went through the rule, the C text, the evaluator and the comparers after me: 22 cases of its own, 15 of them written down from the page before it read the code. What it found is mended: the wrong command, the words beside a record, a wire in `stream_compare` that no test saw, and what ends a line (LF alone).

**My own faults, each seen by a kept test:** any word counts as a refusal, in each of the three judges; the new words asked of older editions; an image that says `refused:` for each exit 2 (`a1_hand`); an image that never says it (`a4_set`); an image that says it for the offer of another start; the lines after an own stop without the open analyses, with `stack guard` at any event, without what the selected event cost, or with that wire cut. The last two, and the offer of another start, passed every test at first, so those tests are new.
