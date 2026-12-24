# The test set of edition 4

Does your program run Loom as edition 4 says? This folder decides it, for an evaluator in any language or a compiled program. You need Python 3.8 or newer and nothing else, neither the rest of the repository nor the network.

```sh
python3 run.py --cmd "./my-evaluator --observer {observer}"                # the small set, 509 documents
python3 run.py --cmd "./my-evaluator --observer {observer}" --set large    # all 895
```

On Windows write `py -3` for `python3`, and slashes in the paths of `--cmd`. The last line says `Every run is a match`, and the exit is 0, only if your program follows the page in all of them.

**What your program gets:** one *start document* on standard input. That is one line of JSON with a small program, its input and its allowance of work and construction. It is started anew for each run, and each document is run for two *observers*, `ordinary` and `linked-exact`.

**What it must do**

| The document | Standard output | Exit |
|---|---|---|
| is right | the *record*, byte for byte: one pre-entry report if there is one ground, otherwise the events with their intervening lines and the final projection. Members in the order of their bytes, no spaces, one line feed after each line | 0 |
| is refused by the page | nothing. On standard error a line that begins with `refused:` (E4-e). What follows is yours | 2 |

The page is `EDITION.md`, one folder up, with `MEMBERS.md`, which lists every member of every line. It is read together with the page of edition 3. What you write to standard error is yours, and the runner shows it. It judges one thing there: exit 2 is a refusal only if a line begins with `refused:`, `program:`, `document:` or `reader:`. The last three are older: the evaluator of this repository begins each refusal with `program:`, and the one in `contrib/evaluator-rust`, which knows edition 3 alone, begins most of its own with `document:` or `reader:`. For a live analysis operand no particular words are needed. The runner neither looks for “analysis as a live primitive operand” nor counts its absence. An exit 2 without such a line is no refusal, whatever else stands there: a program that ran out of storage, crashed or was called wrongly can end so too.

**What the runner says of a run**

| Word | Meaning |
|---|---|
| match | the same bytes and exit for a whole answer, and where a refusal is due, exit 2, no output and its line on standard error |
| different | your program came to an end of its own and says something else, or it broke off and what it wrote isn't the beginning of the record. The runner names the first line and the members that differ, the section of the page, and what the right run shows |
| incomplete | your program met a limit, crashed, was too slow, ended with exit 2 without the line of a refusal, refused the document with another exit than 2, or wrote the whole right record and ended with another exit than 0. Also a compiled program that stopped for lack of room and says so in the record, with the cause `stack guard` or `memory guard`, also if it broke off in that line or after it (E4-e). **That is a failed run and never a match** |

| In `--cmd` | becomes |
|---|---|
| `{observer}` | `ordinary` or `linked-exact` |
| `{key}` | the batch, a slash, the name of the start |
| `{bytes}` | the length of the input in bytes, the line feed included |
| `{file}` | the path of a file with the same bytes, if you would rather read a file |

The reference evaluator, for example: `--cmd "./evaluator {key} {observer} program-stdin {bytes}"`. Useful besides: `--only NAME,NAME`, `--jobs 4`, `--seconds 60`, `--show 50`, `--out FILE`. With `--renamed` every document gets a fresh batch and name, so a program can't know them.

**Without this runner:** take a line of `starts.jsonl` as it is, line feed included, run it for both observers, and compare exit, length and SHA-256 of the output with `expected.tsv`. With exit 2 a line on standard error must begin with `refused:` or one of the three other words.

## Is the set whole?

`python3 run.py --check` says so, and each run asks it first. A document that is missing, one too many or changed is named, and then nothing is run. `python3 run_test.py` tests the runner itself.

## The files

| File | What it holds |
|---|---|
| `starts.jsonl` | the documents, one on each line |
| `expected.tsv` | exit, length and SHA-256 of both records |
| `records.jsonl.xz` | the records in full: each line is `[name, observer, text]` |
| `SET.tsv` | for each document: small or large, where it comes from, the key for which it is here, the section of the page, the fact that its run shows, how many keys it shows, and the SHA-256 of its line |
| `KEYS.tsv` | the full table: every key that each document shows |
| `run.py`, `run_test.py` | the runner and its tests |
| `SHA256SUMS` | the digests of the seven files above and of this page |

To see one record: `python3 -c "import lzma,json;[print(t) for n,o,t in map(json.loads,lzma.open('records.jsonl.xz','rt',encoding='utf-8')) if n=='NAME' and o=='ordinary']"`

**A key** is one thing that a set for the seven operations has to show, such as `P.mul.w.at`, a product paid to the last unit of work. The first letter says of what it speaks:

| | | | |
|---|---|---|---|
| O | what an operation gives | R | digits read |
| K | wrong kinds | N | names of values |
| P | prices, paid exactly or missed by one | I | interruptions |
| Q | what a quote uses | E | the operation inside a program |
| H | phases and refusals | B | before entry |
| S, D | the possible constructions and what is lacking | G | widths and numbers at the edges of machine words |
| Z | the certified stop of `shl` | T | what the reader takes |
| F | two faults that no other key found | M | what the older documents don't see: one key for each of the newer ones, with its reason in its fact |

**The fact** beside a key was taken from the stored record by a script, so it is true of the run. The section is where the page gives the rule for it.

**Small and large.** The small set shows all 1054 keys. 489 documents would be enough: some of the older ones stay although a newer one shows their keys too. It is for a yes or no: many of its documents hold dozens of operations. The large one is for finding a fault, since most of its documents hold one operation.

## Before you trust a pass

- The set is evidence, no proof.
- It needs numbers of up to 300 binary digits, and prices above 2^64. No result in it is longer than 1,300 digits.
- It has each priced row of edition 3 with each ending that the row can have, but few numbers for them. Run the set in `compiler/m2/editions/E3/tests` too.
- Some things no start can show: what happens when storage runs out, how long a run takes, which digits a program really reads, and which steps a division really makes.
- A document whose text isn't JSON, such as one with the number 05, can't stand in `starts.jsonl`. `compiler/m2/development/a4_texts.py` makes such texts and holds your program against them, with the same `--cmd`.

**Where the answers come from.** The records were written by a program made from the page alone. It shares no code with the reference evaluator.
