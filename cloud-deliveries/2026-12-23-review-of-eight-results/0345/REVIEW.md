# 0345 · Running it on Linux in ten minutes

**Verdict: PASS WITH NITS.** Take it into `reference/ocaml/` with `add-linux-quickstart.patch`, which carries the corrected page and script as two new files. The author's version works, but one command on it fails on a new machine.

## The walk (SOURCE)

Ubuntu 24.04.5, no OCaml package installed before; the author had tried Debian 13 only, with compilers already present. I typed the page's commands in order. `WALK.log` has each command, its exit code and its time.

| Step | Outcome | Seconds |
|---|---|---:|
| `sudo apt-get install … ocaml …` as written | **fails, exit 100**: `Unable to locate package ocaml` | 0.1 |
| `sudo apt-get update` (not on the page) | works | 5.4 |
| the same install again (I added `-y`) | works, OCaml 4.14.1 | 13.9 |
| clone and checkout | works | 4.8 |
| `build` | works | 2.8 |
| `one` | returns 5, as promised | 0.1 |
| `suites` | 13 PASS, 904 runs, every length and SHA-256 as bound in `run.py` | 3.8 |

So the evaluator stands after about 31 s of machine time on this fast cloud line. Ten minutes is a fair promise for a person who reads along. The clone stayed unchanged.

## Findings

1. **One command fails.** On a machine whose package lists are empty or old, the install line stops with exit 100. Smallest example: a fresh Ubuntu image, first command. Correction: `sudo apt-get update` before it.
2. **The script ties itself to one commit.** `linux-quickstart.py` refuses every `run.py` except the one with digest `00c306f1…`. INFERENCE: once it is in the repository, the next change to `run.py` (8 commits have touched it so far) would break the page, and checking out the old commit would remove the page itself. The source locks and the 13 record digests in `run.py` already do the work. Correction: the script lies in the clone, uses its own clone's `run.py`, and needs no download and no checkout.
3. **The visitor can't run anything of their own.** The page offers one fixed example. The pages 0350, 0340 and 0346 all need a start of one's own, and 0346 and 0350 each give a different shell line for it. Correction: `run START.json`, which prints the last record, keeps all of them and passes the evaluator's message and exit code on.
4. **The repository already holds a Linux build, and the author doesn't mention it.** `playground/test/build_reference.py` compiles the same sources and checks the same 13 digests, but only with a new OCaml: with Ubuntu's 4.14.1 it stops at `List.find_index` (SOURCE, run here). The reader of 0343 built it with 5.5.2 and all suites passed. So 0345 adds two real things: it works with the OCaml that a distribution ships, and it runs a start. PROPOSED: keep 0345 as the visitor's way, leave the playground's script for its own test, and later let that test call the one script.
5. Nit: the page asks for `libzarith-ocaml-dev` and says that it isn't used. `ldd` shows only libc and libm. Dropped.
6. Nit: "raw and staged source locks" and "regular (non-probe) OCaml expressions" say nothing to a newcomer. Reworded.

## What holds

- **The difference from the pinned Windows build is said clearly**, at the top of the page and in the script's first output line. The corrected page adds the reason: another compiler makes another executable, and only the records are compared.
- **The comparison is real.** Planted faults, each seen to fail:
  - one changed space in `core.ml`: `raw source mismatch`, exit 1;
  - an evaluator that misspells one record kind: digest mismatch at the first suite, exit 1;
  - one start with work 3 for work 2: digest mismatch at `b3`, exit 1.
- Two of my plants were not caught, and rightly: a trailing blank in a starts file, and a changed pool value that a cut run never reads. Neither changes a record.
- A second `build` into the same folder, and `one` before `build`, stop with a clear message.

## The patch

`add-linux-quickstart.patch` applies to 3240bc18 and adds `LINUX-QUICKSTART.md` and `linux-quickstart.py` (73 lines). Tested in a fresh clone: `build`, `one`, all 13 suites, `run` with a right start under both observers, with a misspelt member (exit 2, message shown) and with broken JSON (exit 2).

## NOT RUN

Another distribution; OCaml 5.x (the author reports 5.2.1); a machine without root rights; ARM; the pinned Windows build. `compiler/check_pins.py` answers INCOMPLETE on Linux with and without the patch, so it says nothing here. The patch puts no digest into code.
