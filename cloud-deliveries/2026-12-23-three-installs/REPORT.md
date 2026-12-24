# Three installs as one

Written 2026-12-24T04:56:02Z, after everything else here was pushed. SOURCE unless marked: run or read here on Linux.

| Question | Verdict |
|---|---|
| Can all three go in, one after another? | **Yes, with three small mends of mine.** Page: [INSTALL.md](INSTALL.md), twelve commits |
| Do the patches apply? | All 18, unchanged, in all six orders, always to the same tree |
| Do the proofs still fit the shelf? | **Yes.** Programs 09 and 10 are the same bytes, Lean says so, 8 of 8 planted faults noticed |
| Were the packages right as delivered? | **No.** The shelf would have made `check_pins.py` fail on `main`, and the evaluator broke a test of the Rust comparison |
| What the last reader wrote | True, except one sentence on program 14. The new test does see its fault |

## Still open

1. **Windows and PowerShell 5.1: NOT RUN.** The whole page ran from top to bottom in PowerShell 7.5 on Linux with the argument passing of 5.1. Stand-ins there: the two native images, the 26 runs of the suites' runner, and in `check_pins.py` the files outside the repository. Step 8 is the first run of its programs on Windows.
2. **For the owner, before the install:** the new folder `reference/lean/E3-shelf`; the sentence on the front page (commit 12, can be left out); the 2,971 rows of the source gate, 0 open guards. I got the same numbers and judged no row.
3. **Nobody has reviewed my three mends** and the changed messages 02 and 06, except that one fresh reader (a model) read the first two mends and message 02. The mend to the Rust comparison came after that.
4. **The page commits in a clone and pushes from there** (PROPOSED). If the team wants its manifest tool instead, stop after step 10.
5. **Two scripts of the Rust comparison, `edition.py` and `exact_grant.py`, stop at once, on `main` too** (`TypeError: unhashable type: 'dict'` in `starts.py`). Not from these packages; left alone.

## 1. Orders, and what I mended

SOURCE: [logs/orders.txt](logs/orders.txt). Shelf and proofs both change `README.md` and `examples/README.md`, in different places; no count of one is made wrong by another. I found no other sentence that the combination makes false.

| Mend | In commit | Why |
|---|---|---|
| [02-x-mend.patch](p/02-x-mend.patch), `compiler/check_pins.py` | 02 | `contrib/second-set/run.py` holds a digest that this check doesn't know. It would end with `DIFFERENT`, exit 1, from this commit on |
| the same patch, `README.md` | 02 | The front page calls all of `contrib` outside contributions, except `record-diff`. The second set isn't one either (INFERENCE from its commit message) |
| [05-x-mend.patch](p/05-x-mend.patch), page of program 14 | 05 | "100 changes and 100 reads still work" holds for 256 places. With 1024 places they already end in `No answer` |
| [06-8-rust-compare.patch](p/06-8-rust-compare.patch) | 06 | The evaluator's new message lacks the word "walk", by which `small_cases.py` knew the refusal: 3 of 105 cases failed. Now 0, with the old evaluator too |

The 18 patches and `pin.py` have the bytes of their deliveries. Messages 02 and 06 have a sentence more.

## 2. The proofs on the final tree

[logs/lean-shelf.txt](logs/lean-shelf.txt), [logs/lean-e3.txt](logs/lean-e3.txt), one thread. The new folder: 636 theorems on Lean's three axioms, 46 files read again by the kernel. E3: 1,374 theorems, 152 quotations, 132 documents without a difference, 43 of 43 planted faults noticed. NOT RUN: a Lean build after each single commit from 07 to 10.

## 3. What the reader wrote

- **`7-missing-site`:** I planted the fault "a missing site is read as the nearest name before it". The frozen set, the second set and the kept test without this patch let it pass; with the patch it fails ([logs/patch7.txt](logs/patch7.txt)).
- **`4-front-pages`:** the heading is as it says. **`5-limits`:** each sentence tried ([logs/p14.txt](logs/p14.txt)); one was wrong, see above.
- **Messages:** no false sentence found. NOT RUN: the carry lost at digit 128, the price of the older search tree, the three new readers of the loop page.
- **Both install pages:** neither runs `check_pins.py` right after the shelf. With the shelf first, the evaluator's page would have stopped at that check. They set the address from the last commit; that is beaten by `GIT_AUTHOR_EMAIL` or `author.email` on the computer, and a signature can hold an address too. The new page closes all three, and the rehearsal had all three set against it.

## 4. Tests, `main` against the final tree

[logs/tests-main.txt](logs/tests-main.txt), [logs/tests-final.txt](logs/tests-final.txt), [logs/tests-rust.txt](logs/tests-rust.txt).

| | |
|---|---|
| New | the kept test: PASS; second set: 140 of 140; its runner: 15 tests; playground on it: 140 answers |
| More | shelf 26 to 28 lines, visitor pages 85 to 96 as printed |
| Gone | none |
| Same, passing | 13 suites, frozen set in four forms and on the probe image, its 168 cases, compiled programs (421 of 434 documents, 13 not run by design; the tree's digest is the same), source gate and its self-test, playground, record-diff, the Python tests of `compiler/m2`, the other Rust scripts |
| Same, not passing | `test_a1_import.py` (needs Windows), the two Rust scripts above, `check_pins.py` by itself (stops at `gcc.exe`) |

The tests ran on the tree before the mend to the Rust comparison; `small_cases.py` was repeated after it.

## 5. Digests, commit by commit

- **`check_pins.py`:** with stand-ins for outside files it runs to its end here. All 209 pins of files in the repository, 210 with the mend, are right after commits 01 to 05 ([logs/pins.txt](logs/pins.txt)).
- **Commit 06** makes one go stale, that of `run.py` in `stream_reference.py`. `pin.py` renews it, and the two images, in the same commit. With that step done, the check passed in the rehearsal at commits 05, 06 and 12.
- **No package mends a digest that another one breaks.** Other old digests stay on purpose: FREEZE.md, and the records of the written order, which didn't fit `main` before either.
- After each of commits 01 to 06 the shelf, and from 02 on the second set, pass with the evaluator of that commit ([logs/each-commit.txt](logs/each-commit.txt)).

## 6 and 7. The page, and the time

- A fresh reader (a model) had 13 findings, among them advice after a failed step that would have pushed the evaluator that failed, and the signed commit. All but the slot commands are mended: this repository doesn't say how the slots are taken. The repairs for a wrong address, a push that is refused and a repeated step ran afterwards ([logs/recover.txt](logs/recover.txt)); blocks B and C were NOT RUN.
- Taking back works for each package alone, and for all it gives the tree of `main`.
- **Time on a PC:** about half an hour (INFERENCE; here 6 minutes from the first to the last line). The regular and the probe image are built twice. Only Lean may run beside the tests of steps 7 and 8; it saves some five minutes and the page advises against it when tired.

Tools are in [tools](tools), with `SCRATCH` for a folder of your own; [logs/page.txt](logs/page.txt) is the rehearsal.

Lessons: a package that passes alone can still break a check that reads the whole repository, or a test that reads another program's wording, so run every test after each commit and not only the package's own.
New ideas: PROPOSED (1) let `check_pins.py` judge the repository's own pins on any system and report outside files as not looked at, since `tools/pins.py` shows that it can and would have caught this in the cloud (compiler); (2) let `starts.py` skip files whose `start` isn't a name, so that the two Rust scripts run again (contrib); (3) `commit.gpgsign false` and `author.email` in every clone that makes public commits (push tool).
