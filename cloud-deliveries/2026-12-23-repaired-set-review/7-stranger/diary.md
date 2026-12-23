# Diary of the stranger

Times come from the clock of the machine (UTC), written by the scripts. The work was done by a model, so the minutes say little about a person's minutes; the order of the steps does.

What I had read before I wrote a line: EDITION.md, the contract and the other parts of descriptor.json, BYTE-CASES.md, PROGRAM-INPUT.md, the README of the set. No evaluator source, no folder of the author or of the first review. One warning about my fairness: while I looked at the form of expected.jsonl I saw the stored words of one refusal (an argument count) before I wrote my own.

## Steps

1. **A program that can do nothing** (exit 3 always). Run over the whole set: 1 s, 1,710 lines, 117 kB, exit 1, all 288 failed. The README had said how it is called, so this worked at the first try. The output isn't usable as a first look: too long, in the order of names, four lines or more for each document.
2. **Stuck: what does a record look like?** The page says which bytes, prices and names, and for the members it points to line numbers of the reference evaluator, which a stranger may not open. The README says nothing about it. The way out was `run.py show` and the file records-decided.jsonl.gz. `show` with json.tool gives 5,602 lines for one document (prices-of-compare), so I wrote three small scripts that show one example of each kind of event. This took most of the time before the code. One trap: a stored line holds U+2028 or a like character (records-write-every-character-but-two-literally), so Python's `splitlines` cuts it; split at LF only.
3. **The evaluator in one go**: reader, document, grounds, screen, run, also analysis and rules (they are only nine kinds of lines more). First build failed twice: my own go.mod asked for Go 1.20 and I used `min`.
4. **Rounds**, table below.
5. **All words of refusals read**, then 12 wrong ones planted by a script without telling me which.
6. **Ten and more faults planted** in the evaluator. Three plants didn't compile at first (my mistake) and were made again.
7. **Wrapper, digest, python versions, commands of the README, damaged copies.**
8. **Beyond the set**: my evaluator against the built reference on changed and newly grown documents (tools/fuzz.py).

## Rounds

| Round | Clock | What was corrected | Failed of 288 | Exit | Did the message tell me the fault? |
|---|---|---|---|---|---|
| 0 | 10:04 | nothing written yet | 288 | 1 | - |
| 1 | 10:10:04 | first whole version | 140 | 1 | |
| 2 | 10:10:14 | `start_context` taken out of the last line | 35 | 1 | Yes, at once: `line 8 (public-projection at -): /start_context is too much`. My own display script had hidden that member, so I believed that it is there. One mistake failed 105 documents. |
| 3 | 10:10:19 | what a call returns is named after the call, not after the last event of its body | 4 | 1 | Yes: `/source/operands/0/paid_event/activation: expected 1, found 2`. The page says so for call arguments, and for fields it says "producing origin", which I had read as the event in the body. |
| 4 | 10:10:30 | the same for a bare none that a call returns; the possible width of sub with a < b is an interval | 0 | 3 | Yes for the first: `/source/operands/0/origin is too much`. Yes for the second: `expected "interval", found "set"`. The page writes {1} in braces there, like the sets of add, so it misleads. |
| renamed | 10:10:34 | - | 0 | 3 | - |
| tidied | 10:27:22 | code only | 0 | 3 | - |

After round 1 no refusal and no report was wrong: all 123 documents with a refusal and all 32 with a report under at least one observer agreed at the first run, so the page is enough for these.

## Where I was stuck or misled

| What | Tried first | What the runner or page said | Did it help? |
|---|---|---|---|
| Members of a record | the page, the contract, PROGRAM-INPUT.md | line numbers of the reference evaluator | No. Only the stored records did. |
| `python3 -B sentences.py EDITION.md` as the README writes it, in the folder of the set | as written | `FileNotFoundError: 'EDITION.md'` with a traceback | It must be `../EDITION.md`. |
| `evaluator PROGRAM - decided` without `--own-words` | as the README's list of commands for "the reference evaluator" | 123 documents "refused for another reason" | Yes, the message shows both reasons. |
| Output into `head` | `... \| head -4` | a BrokenPipeError traceback after the four lines | Harmless, but ugly. |
| `json.tool` on a document | reader-no-control-byte and five others | json.tool refuses the file | They aren't JSON. The README doesn't say so. |
| Tests of the runner, `cases.py` | waited 2 minutes | nothing is printed when it goes into `tail` | 83 cases, 0 wrong, after 4 min 19 s on the shared machine. The README gives no time. |
| Reference evaluator with key `x/x` | my own comparison | `the key differs from the document's batch and start at argv[1]` | Only the reference checks the key. The README says a stranger may ignore it. |

## Refusals read as a person would

123 entries under READ, 244 refusals (two of them under linked-exact only). I read all of them: 17 s by the clock for me, and by my guess 15 to 25 minutes for a person (INFERENCE). Then a script swapped 12 of my messages for others, with the name of the right site put in. Reading the list again without knowing which, I named 12 documents, and these were the 12. The swaps were coarse; a reason that is nearly right would be harder to see.
