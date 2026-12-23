# Your first Loom program

Loom is an unfinished research language. A run is not just an answer:
it uses an exact work and construction allowance and gives a record that can be checked.
Work counts the logical effort prescribed by the rules; construction counts newly made logical cells.
These are not seconds or machine memory. A program stops when it cannot afford its next action.
An independent checker is a separate question: the evaluator's own report is evidence, not proof by itself.
Today you write a resolved JSON program, not a finished surface language.

## 1. Get the evaluator

You need the reference evaluator, the small program that implements the rules, not the native compiler.
Keep replay.py, practice.py, EXPECTED.json and programs/ together with this page.
Download ZIP of [this tutorial branch](https://github.com/Gregory-Cross/LoomLang/tree/dot/0311-your-first-loom-program) and extract it.
Set TUTORIAL in your shell to the absolute path ending in dot-deliveries/2026-12-22-DOT-0311-YOUR-FIRST-LOOM-PROGRAM.

**Linux.** These examples were run on Linux x86-64 by Dot at the public
LoomLang base 724fd4f12a90571677c37e7b324894c4d02a4260.
The regular evaluator source tree is identical to the earlier workshop's pin
9485e685588adab3aa95dece386ba0d9df7aff95. The example profiles are a3a-pair and a3b-pair.
If you already have the matching regular (not probe) evaluator, set EVALUATOR to its absolute file path
and LOCK to a shared lock file in your own working area; skip to section 2.

For a fresh build, check that Git, GCC, curl, Python 3.12, Bash, make, tar and normal Linux source-build tools are installed and you have free disk space and time.
The public [0302 workshop packet](https://github.com/Gregory-Cross/LoomLang/tree/dot/0302-a-workshop-on-your-machine/dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE)
has a source-toolchain setup. In a new empty working area, retrieve the public repository and extract the
exact workshop packet into that area. These acquisition steps were run on my Linux machine:

```sh
git clone --bare https://github.com/Gregory-Cross/LoomLang.git loom-public.git
REPO="$PWD/loom-public.git"
PACKETREL=dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE
git --git-dir="$REPO" archive 53f1845667a9658a2554350943732c97b142c5a7 "$PACKETREL" | tar -xf -
PACKET="$PWD/$PACKETREL"
WORK="$PWD/loom-workshop"
```

Read the packet's scripts before executing. Build the toolchain into the new WORK directory
(never into an existing source checkout), stage the pinned sources, then build the evaluator:

```sh
bash "$PACKET/install-tools.sh" "$WORK"
python -B "$PACKET/evaluator/prepare.py" --git-dir "$REPO" --out "$WORK/prepared"
bash "$PACKET/evaluator/build.sh" "$WORK/prepared" "$WORK/prefix" "$WORK/build" "$WORK/build.lock"
EVALUATOR="$WORK/build/evaluator"
LOCK="$WORK/build.lock"
```

The coordinator ran that exact public installer again in a fresh cloud folder in this session; I re-ran
preparation and the regular build with the official OCaml 4.14.1 toolchain and a small Linux compatibility module.
The sealed regular evaluator sources are unchanged. My rebuilt executable had SHA-256
c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad (a different host may produce a different executable).
A fresh toolchain installation may exceed half an hour; this tutorial is short once it exists.
Cloud scratch/tool installations are not guaranteed to survive later sessions. If a tool or lock check fails, stop there.

**Windows (NOT RUN by Dot).** Follow [reference/ocaml/README.md at this base](https://github.com/Gregory-Cross/LoomLang/blob/724fd4f12a90571677c37e7b324894c4d02a4260/reference/ocaml/README.md#build-and-run).
It requires the recorded Windows x64 OCaml 5.5.2 / MinGW-w64 GCC 16.2.0 distribution,
not merely those version numbers. Set LOOM_OCAML_TOOLCHAIN to its directory, make a fresh output folder,
and use that page's build and run commands. I have not rebuilt or replayed this tutorial on Windows. The remaining walkthrough is Linux-only, not a supported Windows path.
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
- batch and start are free labels identifying this test; context repeats labels for the program and admission.
  The fixed profile a3a-pair selects its priced rules; export b, serial-root and no-external-interruption are the prescribed settings here.
  "tutorial" labels do not prove a reviewed build or descriptor.
- pool is a JSON object mapping names to values, here the natural number 2.
- admissions maps the offered handle (a name for an input) to a pool reference.
  The route is offered[0] = offer, admissions.offer = two, pool.two = 2.
- grant is the allowance: two units of work W, zero construction C.
- declarations lists additional choices (named alternatives); this program needs none.
- program defines one unary function d with parameter x and body site read.
  A site is a written expression. local reads the binding d.x, the value of x. It returns the input unchanged.
- selection names d.read, visit 1 (the first ready attempt at that priced site, even if refused).
  Linked-exact adds its actual paid debit and available balance, not the requested charge, to the ordinary observation.
- builtin_pool lists other starting values to make available; empty is enough. Loom installs the standard constants itself.

## 3. Run and read its record

Return to the tutorial directory after the build, keeping or reassigning EVALUATOR and LOCK as in section 1.
The output folders named below must not already exist.

```sh
cd "$TUTORIAL"
python -B replay.py "$EVALUATOR" hello --lock "$LOCK" --out hello-run
```

The script reads the actual JSON file bytes and passes the purchase key (batch/start = first/hello),
the observer name, program-stdin and exact byte count to the evaluator, and runs both observers in turn. It compares the returned bytes with the published capture identities.
The ordinary projection (the part of the record a usual caller sees) and linked-exact projection below are from my Linux runs:

```text
hello ordinary: paid (2, 0); 2 commits; {"later_readable_state":{},"public_actions":[],"result":2}; MATCH
hello linked-exact: paid (2, 0); 2 commits; {"available":[0,0],"later_readable_state":{},"public_actions":[],"result":2,"selected_debit":[1,0]}; MATCH
```

The file hello-run/hello-linked-exact.jsonl contains the full record, one JSON object per line.
The first paid event enters d, charging (1,0). The second reads x, charging (1,0).
A Commit is the moment a paid event and its effect become part of the run.
The two private-event lines have event_debit, committed_pair, and settled fields.
These three members are extracted from the read event (kind private-event, event local): {"event_debit":[1,0],"committed_pair":[2,0],"settled":[0,0]}.
The final public projection gives the value 2. The linked-exact sample reports the second debit (1,0)
and balance after it (0,0). The ordinary result lacks this sample. Both observers paid the same pair in these captures.

## 4. Spend too little

The supplied [programs/cut.json](programs/cut.json) changes granted W from 2 to 1 and labels the test cut.
Keep the supplied fixtures intact: replay compares their exact bytes. Entry can pay, but the read cannot. Run:

```sh
python -B replay.py "$EVALUATOR" cut --lock "$LOCK" --out cut-run
```

```text
cut linked-exact: paid (1, 0); 1 commits; {"available":[0,0],"later_readable_state":{},"public_actions":[],"selected_debit":[0,0],"stop":{"axis":"work"}}; MATCH
```

There is no result. A stop for work is not a crash. The unpaid read left the committed prefix unchanged.
Look at cut-run/cut-linked-exact.jsonl: the unpaid read has event_debit [0,0] and deficits [1,0].
To make the edit yourself, copy the hello file (do not edit the shipped fixtures):

```sh
cp programs/hello.json hello-edit.json
```

Open hello-edit.json in your editor and change only "W":2 to "W":1, leaving the other labels alone.
Then use the practice script, which has no frozen hash to compare with:

```sh
python -B practice.py "$EVALUATOR" hello-edit.json --lock "$LOCK" --out practice-run
```

```text
{"available":[0,0],"later_readable_state":{},"public_actions":[],"selected_debit":[0,0],"stop":{"axis":"work"}}
Practice result only (no expected hash comparison).
```

## 5. Add three numbers

[programs/list-add.json](programs/list-add.json) is the complete input. Its input is the tuple (ordered list of three slots)
containing 1, 2, 3. It reads each slot using get with an index from zero.
Each add has two ordered operand sites: ["prim","add",["get0","get1"]] is the first 1+2.
The pool input ["tuple",["one","two","three"]] is already supplied; the run does not construct that tuple.
This example is a fixed three-element list, not a general list-length loop.

```sh
python -B replay.py "$EVALUATOR" list-add --lock "$LOCK" --out list-run
```

```text
list-add linked-exact: paid (74, 5); 12 commits; {"available":[0,0],"later_readable_state":{},"public_actions":[],"result":6,"selected_debit":[29,3]}; MATCH
```

The budget covers these debits exactly:
| Part | Work | Construction |
|---|---:|---:|
| Entry | 1 | 0 |
| Three slot selections, incl. two child reads each | 5+5+6 | 0 |
| Add 1+2 | 28 | 2 |
| Add 3+3 | 29 | 3 |
| Total | 74 | 5 |
Indices 0 and 1 have width one, index 2 width two, so get costs 2+width(index) before child reads.
The two addition quotes depend on operand widths; result widths are two and three binary digits.
These are edition-specific prices, not timing results.

## 6. A function by rules

[programs/rules.json](programs/rules.json) calls f with option.1 holding 2.
A choice is a named family of alternatives; option has cases 0 and 1. The pool value ["case","option",2,1,"two"] is case 1 of a two-case choice, with payload 2.
A rule consists of a pattern (what a value must look like) and its body. Heads are tried in order.
The first head is ["con","option",1,[["var","y"]]]: unpack option.1 and bind y. Its body reads y.
The second head ["var","z"] accepts any value and its body returns zero.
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
The rule-selection line between call and body has selected.rule 0 for rules, 1 for rules-fallback.
Entry, argument read, call and body read account for the four work units.

## 7. A small search with its own check

[programs/search.json](programs/search.json) seeks a nonnegative n such that n+n=6.
It starts n at zero. compare(n+n,target), in that operand order, returns order 0 less, 1 equal, 2 greater.
case_of picks the written branch matching that case.
If smaller, call f with n+1 and the same target. If larger, return none.
If equal, return the tuple (n, compare(n+n,target)), with an independently reached comparison in that branch.
The result contract for this toy is a success tuple containing n and its check, or the constant none when the search passes the target.
It is not a general option-returning function, and the check is not an independent theorem prover.
Checking minimality uses monotonicity of n+n and the trace; the last equality alone does not prove it.

```sh
python -B replay.py "$EVALUATOR" search --lock "$LOCK" --out search-run
python -B replay.py "$EVALUATOR" search-odd --lock "$LOCK" --out odd-run
```

```text
search ordinary: paid (406, 30); 46 commits; {"later_readable_state":{},"public_actions":[],"result":"⟨3,order.1(⟨⟩)⟩"}; MATCH
search-odd ordinary: paid (332, 22); 40 commits; {"later_readable_state":{},"public_actions":[],"result":"option.0(⟨⟩)"}; MATCH
```

[programs/search-odd.json](programs/search-odd.json) supplies pool.target=5 instead of 6. It passes from 4 to 6 and reports none, displayed option.0(⟨⟩).
The grant is finite (500,50), not an instruction to search without limit. The exact work here is the measured logical price, not laptop speed.

## 8. Replay the evidence

```sh
python -B replay.py "$EVALUATOR" all --lock "$LOCK" --out all-run
```

All seven files run in both observers. EXPECTED.json records the full expected projection, costs and raw SHA-256
of each capture. The script checks these exact identities and summaries and exits nonzero on a mismatch.
It prints DIFF for a named case/observer on mismatch; compare its summary.json and raw stream with EXPECTED.json. A timeout, stream limit or diagnostic is not a match.
Do not overwrite an earlier output directory. The script checks equality to these captured records, not universal correctness.

Formed value names are about to change. No new-form name is printed in this page.
Names occur only in full raw captures for list-add, search and search-odd (both observers), not in page outputs.
The immutable packet hashes bind this older edition's data. A future edition must get separate captures and hashes;
do not silently replace these. The answers and charges here are separate from naming.
For further reading, use the [program input format](https://github.com/Gregory-Cross/LoomLang/blob/724fd4f12a90571677c37e7b324894c4d02a4260/reference/ocaml/PROGRAM-INPUT.md).
The [ten first tasks](https://github.com/Gregory-Cross/LoomLang/tree/dot/0300-ten-tasks-for-newcomers/dot-deliveries/2026-12-22-DOT-0300-TEN-TASKS-FOR-NEWCOMERS) are draft ideas if you want to contribute.
