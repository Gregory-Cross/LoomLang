# Your first Loom program

Loom is an unfinished research language. A run is not just an answer:
it uses an exact work and construction allowance and gives a record that can be checked.
Work counts the logical effort prescribed by the rules; construction counts newly made logical cells.
These are not seconds or machine memory. A program stops when it cannot afford its next action.
An independent checker is a separate question: the evaluator's own report is evidence, not proof by itself.
Today you write a resolved JSON program, not a finished surface language.

## 1. Get the evaluator

You need the reference evaluator, the small program that implements the rules, not the native compiler.
This page and the programs beside it were tested on Linux x86-64 by Dot at the public
LoomLang base 724fd4f12a90571677c37e7b324894c4d02a4260.
If you already have a matching executable, skip the build and go to section 2.

**Linux.** The public [0302 workshop packet](https://github.com/Gregory-Cross/LoomLang/tree/dot/0302-a-workshop-on-your-machine/dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE)
has a reproducible, separate source-toolchain setup. Download that directory into a new working area
and obtain a bare Git copy of the public LoomLang repository that includes commit
9485e685588adab3aa95dece386ba0d9df7aff95 (the workshop's source pin).
You need Git, GCC, curl, Python 3.12 and the usual Linux source-build tools.
No existing checkout is changed. Read the workshop scripts before running them.

In the commands below PACKET means the path to that downloaded workshop directory;
REPO means the path to the bare Git copy; WORK means a new empty workshop directory.
Set those three shell variables to your own paths first.

```sh
bash "$PACKET/install-tools.sh" "$WORK"
python -B "$PACKET/evaluator/prepare.py" --git-dir "$REPO" --out "$WORK/prepared"
bash "$PACKET/evaluator/build.sh" "$WORK/prepared" "$WORK/prefix" "$WORK/build" "$WORK/build.lock"
```

Those are the workshop's source installation, preparation and regular evaluator build stages.
The first two ran in the 0302 workshop; for this page I repeated the last stage using that prepared tree and official toolchain.
It uses OCaml 4.14.1, a small Linux compatibility module and no changes to the sealed regular evaluator source.
My rebuilt executable had SHA-256 c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad
(the hash may differ on another toolchain or machine). The first toolchain build can take longer than half an hour;
the tutorial itself is short once the evaluator exists. If a tool or lock check fails, stop there.

**Windows (NOT RUN by Dot).** Follow [reference/ocaml/README.md at this base](https://github.com/Gregory-Cross/LoomLang/blob/724fd4f12a90571677c37e7b324894c4d02a4260/reference/ocaml/README.md#build-and-run).
It requires the recorded Windows x64 OCaml 5.5.2 / MinGW-w64 GCC 16.2.0 distribution,
not merely those version numbers. Set LOOM_OCAML_TOOLCHAIN to its directory, make a fresh output folder,
and use that page's build and run commands. I have not rebuilt Windows; the tutorial replay script below is Linux-only.
The public native compiler still has missing fresh-clone inputs. No part of this page promises full acceptance or portable builds.

## 2. The smallest start

A start document fixes one input and budget along with a program. Open [programs/hello.json](programs/hello.json):
```json
{
  "batch": "first",
  "start": "hello",
  "context": {"admission":"demo","admission_map":"map","build":"tutorial","descriptors":{"canonical":"E3","hash":"tutorial","profile":"a3a-pair"},"export":"b","program":"hello","schedule":"no-external-interruption","scope":"serial-root"},
  "pool": {"two":2},
  "admissions": {"offer":"two"},
  "offered": ["offer"],
  "grant": {"W":2,"C":0},
  "declarations": [],
  "program": {"entry":"d","definitions":{"d":{"parameters":["x"],"root":"read","sites":{"read":["local","d.x"]}}}},
  "selection": ["d","read",1],
  "builtin_pool": []
}
```

Line by line:
- batch and start identify this particular test; context labels the program, trial profile (the set of priced rules), serial scope and no interruption.
  The labels "tutorial" are not proof of a reviewed build or descriptor; this is a demonstration start.
- pool is the list of available values with names, here the natural number 2.
- admissions maps the offered handle (a name for an input) to its value. offered supplies that one handle.
- grant is the allowance: two units of work W, zero construction C.
- declarations lists additional choices (named alternatives); this program needs none.
- program defines one unary function d with parameter x and body site read.
  A site is a written expression. local reads the binding d.x, the value of x. It returns the input unchanged.
- selection asks the linked-exact observer (the run that purchases this extra measurement) to report on d.read, visit 1.
- builtin_pool lists other starting values to make available; empty is enough. Loom installs the standard constants itself.

## 3. Run and read its record

From this tutorial directory (where replay.py and programs/ live), set EVALUATOR to the path to your Linux executable
and LOCK to a lock file in your working directory (use the same lock as the workshop if sharing it).

```sh
python -B replay.py "$EVALUATOR" hello --lock "$LOCK" --out hello-run
```

The script reads the actual JSON file bytes, passes the purchase key first/hello, observer, program-stdin and exact byte count
to the evaluator, and runs both observers in turn. It compares the returned bytes with the published capture identities.
The ordinary projection (the part of the record a usual caller sees) and linked-exact projection below are from my Linux runs:

```text
hello ordinary: paid (2, 0); 2 commits; {"later_readable_state":{},"public_actions":[],"result":2}; MATCH
hello linked-exact: paid (2, 0); 2 commits; {"available":[0,0],"later_readable_state":{},"public_actions":[],"result":2,"selected_debit":[1,0]}; MATCH
```

The file hello-run/hello-linked-exact.jsonl contains the full record, one JSON object per line.
The first paid event enters d, charging (1,0). The second reads x, charging (1,0).
A Commit is the moment a paid event and its effect become part of the run.
The two private event lines have event_debit, committed_pair, and settled fields.
The final public projection gives the value 2. The linked-exact sample reports the second debit (1,0)
and balance immediately after it (0,0). The normal observer's final result does not include this meter sample.

## 4. Spend too little

Change only the granted W from 2 to 1 (the supplied [programs/cut.json](programs/cut.json) also changes the test labels to cut).
Keep C zero. Entry can pay, but the read cannot. Run:

```sh
python -B replay.py "$EVALUATOR" cut --lock "$LOCK" --out cut-run
```

```text
cut linked-exact: paid (1, 0); 1 commits; {"available":[0,0],"later_readable_state":{},"public_actions":[],"selected_debit":[0,0],"stop":{"axis":"work"}}; MATCH
```

There is no result. A stop for work is not a crash. The unpaid read left the committed prefix unchanged.
Look at cut-run/cut-linked-exact.jsonl: the read's event_debit is zero, with a work deficit of 1.
Grant zero would stop at entry instead.

## 5. Add three numbers

[programs/list-add.json](programs/list-add.json) is the complete input. Its input is the tuple (ordered list of three slots)
containing 1, 2, 3. It reads each slot using get with an index from zero.
Each add has two ordered operands: first 1+2, then that result+3.
This example is a fixed three-element list, not a general list-length loop.

```sh
python -B replay.py "$EVALUATOR" list-add --lock "$LOCK" --out list-run
```

```text
list-add linked-exact: paid (74, 5); 12 commits; {"available":[0,0],"later_readable_state":{},"public_actions":[],"result":6,"selected_debit":[29,3]}; MATCH
```

The entry costs one, the three slot reads cost 5, 5, 6 work including their child reads,
and the adds cost 28 and 29 work. They construct values of widths two and three bits.
The budget is chosen to cover exactly this run.

## 6. A function by rules

[programs/rules.json](programs/rules.json) calls f with option.1 holding 2.
A choice is a named family of alternatives; option has cases 0 and 1.
A rule is a pattern (what a value must look like) and a body. The evaluator tries heads in order.
The first head unpacks option.1 and returns its held value; the second accepts any value and returns zero.
The profile is now a3b-pair, which adds rule selection without an extra event charge.

```sh
python -B replay.py "$EVALUATOR" rules --lock "$LOCK" --out rules-run
python -B replay.py "$EVALUATOR" rules-fallback --lock "$LOCK" --out fallback-run
```

```text
rules ordinary: paid (4, 0); 4 commits; {"later_readable_state":{},"public_actions":[],"result":2}; MATCH
rules-fallback ordinary: paid (4, 0); 4 commits; {"later_readable_state":{},"public_actions":[],"result":0}; MATCH
```

The second file [programs/rules-fallback.json](programs/rules-fallback.json) offers option.0(empty).
The rule-selection line between call and body identifies which head succeeded.
Entry, argument read, call and body read account for the four work units.

## 7. A small search with its own check

[programs/search.json](programs/search.json) seeks a nonnegative n such that n+n=6.
It starts n at zero. compare returns a case of order: 0 less, 1 equal, 2 greater.
case_of picks the written branch matching that case.
If smaller, call f with n+1 and the same target. If larger, return none.
If equal, return the tuple (n, compare(n+n,target)), with an independently reached comparison in that branch.
The result therefore carries a check of the candidate. It is not an independent theorem prover.
Checking minimality uses monotonicity of n+n and the trace; the last equality alone does not prove it.

```sh
python -B replay.py "$EVALUATOR" search --lock "$LOCK" --out search-run
python -B replay.py "$EVALUATOR" search-odd --lock "$LOCK" --out odd-run
```

```text
search ordinary: paid (406, 30); 46 commits; {"later_readable_state":{},"public_actions":[],"result":"⟨3,order.1(⟨⟩)⟩"}; MATCH
search-odd ordinary: paid (332, 22); 40 commits; {"later_readable_state":{},"public_actions":[],"result":"option.0(⟨⟩)"}; MATCH
```

[programs/search-odd.json](programs/search-odd.json) changes the target to 5. It passes from 4 to 6 and reports none.
The grant is finite (500,50), not an instruction to search without limit. The exact work here is the measured logical price, not laptop speed.

## 8. Replay the evidence

```sh
python -B replay.py "$EVALUATOR" all --lock "$LOCK" --out all-run
```

All seven files run in both observers. EXPECTED.json records the full expected projection, costs and raw SHA-256
of each capture. The script checks these exact identities and summaries and exits nonzero on a mismatch.
It preserves fresh streams in the new output directory. A timeout, stream limit or diagnostic is not a match.
Do not overwrite an earlier output directory. The script checks equality to these captured records, not universal correctness.

Formed value names are about to change. No new-form name is printed in this page.
The full files in runs/ and their expected hashes may change as that rule changes; the answers and charges here are separate.
For further reading, use the [program input format](https://github.com/Gregory-Cross/LoomLang/blob/724fd4f12a90571677c37e7b324894c4d02a4260/reference/ocaml/PROGRAM-INPUT.md).
The [ten first tasks](https://github.com/Gregory-Cross/LoomLang/tree/dot/0300-ten-tasks-for-newcomers/dot-deliveries/2026-12-22-DOT-0300-TEN-TASKS-FOR-NEWCOMERS) are draft ideas if you want to contribute.
