# A test set for the seven operations of Loom

PROPOSED. For the edition after edition 3, profile `a4-pair`: `mul`, `divmod`, `shl`, `shr`, `and`, `or`, `xor`. The set decides whether a program follows the page. The program may be an evaluator or a compiled one, in any language. You need no other file of this repository to run it.

A *start document* is one line of JSON with a small program, its input and its allowance of work and construction. A *record* is what a run writes: one line of JSON for each event, and a last line with the answer. The *page* is the text that fixes both: `dot-deliveries/2026-12-23-DOT-0430-THE-PAGE-OF-SEVEN-CORRECTED/page/` on branch `dot/0430-the-page-of-seven-corrected`, with `page/PAGE.patch` of branch `claude/cloud-2026-12-23-page-and-design`.

## Use it

```sh
python3 run.py --cmd "./my-evaluator --observer {observer}"                # the small set
python3 run.py --cmd "./my-evaluator --observer {observer}" --set large
```

Your program gets one document on standard input, ended by one line feed. It is started anew for each run. Each document is run twice, once for each *observer*, `ordinary` and `linked-exact`.

| In the command | becomes |
|---|---|
| `{observer}` | `ordinary` or `linked-exact` |
| `{key}` | the batch, a slash, the name of the start |
| `{bytes}` | the length of the input in bytes, the line feed included |
| `{file}` | the path of a file with the same bytes, if you would rather read a file |

The reference evaluator, for example: `--cmd "./evaluator {key} {observer} program-stdin {bytes}"`.

**What your program must do**

| The document | Standard output | Exit |
|---|---|---|
| is right | the record, byte for byte: members in the order of their bytes, no spaces, one line feed after each line | 0 |
| is refused by the page | nothing | 2 |

What you write to standard error is yours. The runner shows it and never judges it, so a refusal may use any words in any language.

**What the runner says**

| Word | Meaning |
|---|---|
| match | the same bytes and the same exit |
| different | your program came to an end of its own and says something else. The runner names the first line and the members that differ, and the page's sentence for which the document is here |
| incomplete | your program met a limit, crashed, was too slow, or was withheld by some gate. **That is a failed run and never a match** |

The runner ends with exit 0 only if every run is a match. Useful besides: `--only NAME,NAME`, `--jobs 4`, `--seconds 60`, `--show 50`, `--out FILE`.

## Without this runner

Take a line of `starts.jsonl` as it is, line feed included. Run it for both observers. Compare the exit, the length and the SHA-256 of the output with `expected.tsv`. For exit 2 the output is empty.

## The files

| File | What it holds |
|---|---|
| `starts.jsonl` | the documents, one on each line |
| `SET.tsv` | for each document: small or large, where it comes from, the key in `../list/LIST.md`, the place and the sentence of the page for which it is here, and how many keys it shows |
| `expected.tsv` | exit, length and SHA-256 of both records |
| `records.jsonl.xz` | the records in full: each line is `[name, observer, text]` |
| `run.py` | the runner. Python 3.8, no other package |

**Small and large.** The small set is part of the large one. The small one is for a yes or no: many of its documents hold dozens of operations. The large one is for finding a fault, since most of its documents hold one operation.

To see one record: `python3 -c "import lzma,json;[print(t) for n,o,t in map(json.loads,lzma.open('records.jsonl.xz','rt')) if n=='NAME' and o=='ordinary']"`

## Before you trust a pass

- The set is evidence, no proof. `../REPORT.md` says which planted faults it finds and which it can't.
- It needs numbers of up to 300 binary digits, and prices above 2^64. It never needs a result longer than 1,300 digits.
- It holds only a few starts for the operations that were there before. Run the set of edition 3 for those.
- It can't show what a program does when storage runs out, nor how long it takes. `../list/LIST.md`, part X, lists what no start can show.

## When the owner decides otherwise

Two things in these records aren't decided yet: the price of `and`, `or`, `xor` (here R+1), and the order in which a division names its three values (here quotient, remainder, tuple). A third, what a division without room says, is in no record. Each has one place, `../tools/choices.json`.

```sh
cd ../tools
python3 make.py again --steps "2(m+1)" --out /tmp/new-set                        # says which documents change, and writes the new set
python3 make.py again --names tuple,quotient,remainder --out /tmp/other-set
```

A document that is paid to the last unit gets a new grant, so that it still is. A third formula needs one line, `STEPS` in `../tools/writer.py`.

**Where the answers come from.** `../tools/writer.py` was written from the page alone and shares no code with the evaluator. Its records and those of the patched reference evaluator are the same bytes for every document here.

## Proposed boundary supplement

The original 508 documents and their expected records stay byte-for-byte unchanged.
The citation table is corrected separately where a mismatch was identified; this is
not a proof that every cited key is tested. A granted single admission ground gives a
report and exit 0; several grounds or a document error can give exit 2 and no record.
A return with a refusal/stop is not an abort; judge exact expected exit and output
together. A crash, timeout, unavailable build or incomplete prefix never passes.
The supplement contains 20 new documents with digest-only expected records:
\`python3 supplement-run.py './evaluator {key} {observer} program-stdin {bytes}'\`.
Both observers are required. This checker compares records, not a proof of semantic
correctness. A build may report resource limits distinct from semantic allowance.
The old small set's 174 documents are unchanged; a provisional expanded small set
runs those plus these 20 (194). No minimality assertion.
