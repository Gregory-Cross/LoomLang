# The test of the limits, reviewed

**To be read by somebody else before it goes in: all 162 lines of `reference/ocaml/tests/limits.py` in [limits.patch](limits.patch), and the two changed lines of [width-on-edition-3.patch](width-on-edition-3.patch).** I wrote them, so my own runs are only author's evidence.

| What | Verdict |
|---|---|
| `E3-LIMIT-TWIN.patch` on main | **RETURN.** It applies and passes (27 cases, 2.7 s), but it can't run on Windows, misses two limits of the evaluator, and goes green under `python -O` whatever is wrong |
| `E4-LIMIT-TWIN.patch` on the whole tree of edition 4 | **RETURN.** It applies and **fails**, exit 1, at `reserved-grounds-25` |
| [limits.patch](limits.patch), mine, in place of both | one file for both editions, 13 KB in place of twice 22. Passes on both trees. Needs its reader |
| [width-on-edition-3.patch](width-on-edition-3.patch), mine, only with edition 4 | one case more in the existing `a4_limit.py`. Needs its reader |

**Still open**

1. **Don't install `edition-four-last/without-L`.** It isn't about this test, but the kept tests show it: that evaluator leaves the member `L` out of the older suite `b8` too. 38 of its 102 records differ from the bound ones, 1,177,942 bytes in place of 1,178,170. E4-g says older records stay as they are. `with-L` passes all 13 suites. So does the later series on `claude/cloud-2026-12-24-edition-four-final`, which I built only for this question. Take that one.
2. The reader for the two patches.
3. Windows: NOT RUN. [WINDOWS.md](WINDOWS.md) has the page for the PC.

## The exit 2 in the logs of PATCH-FINAL-APPLY

There is none. SOURCE: both `.exit` files hold `0` and a line feed, which is **2 bytes**, and both logs are empty. INFERENCE: somebody read the size in a listing as the exit. Both patches apply to the whole tree, on main and on edition 4; I did it. They are the same bytes, and they only add files.

Edition 4 itself doesn't apply to `c6ef29ca` alone. It needs the commits of `three-installs` first, without number 04. With them all seven patches apply.

## 1. The numbers

[LIMITS-REVIEWED.md](LIMITS-REVIEWED.md) has my list and the comparison. Missing in the author's: the 200,000 visits and the 128 levels of an admission, both bare numbers in `admission.ml`; the faults of reserved values on the older route; the 63-bit requirement; and all limits of `run.py` and `linux-quickstart.py`. It also doesn't say that edition 4 already has a test of the width, `a4_limit.py`, with 23 cases.

## 2. What is due, what comes

In the runs I made, every refusal, `CAPPED` and incomplete run is told as such. No limit of the build is told as a rule. Two small things: the message for 65 containers says "reader tool limit", also where E4-a makes it a rule; and the four counters that end at 2^62−1 end with exit 5 without a word, where E4-e wants the limit named. No run gets that far.

11 of the 13 limits also hold at their real numbers, just below, at and just above ([real4.txt](evidence/real4.txt)).

## 3. How the copy is made

| Question | The author's form | `limits.py` |
|---|---|---|
| Green although a small number never arrived? | No for the six numbers it cuts: I left each one out, and each time a case fails. **Yes under `python -O`** or with `PYTHONOPTIMIZE` set: every check is an `assert`. The run that fails on edition 4 ends with exit 0 there | No: seven cuts, each left out once, each time FAILED. It uses no `assert` |
| A line has moved | It is passed over silently, and a case fails later with other words | It stops: `FAILED json_in.ml has 0 times: let depth_bound = 64` |
| Touches the official build? | No. It never sees it, and compares with a build of its own | It only reads BUILD and refuses a new folder inside it. The 53 files of each build have the same digests before and after |
| Leaves something? | Without `-B`, a `__pycache__` in the repository. No later build reads it | The new folder that you named, nothing else |

## 4. On the whole tree

Ubuntu 24.04, OCaml 4.14.1, builds of `linux-quickstart.py`. The pinned Windows image is NOT RUN.

| | Main | Edition 4, `edition-four-last/without-L` |
|---|---|---|
| Author's test | 27 cases, exit 0 | exit 1. After 11 cases a sentence differs that `three-installs` has mended: "more than 24 faults". With that one check loosened it passes |
| 13 suites, before and after | PASS, the same | 12 PASS, `b8` differs, the same before and after |
| Set of edition 3 | PASS | PASS |
| `kept.py`; large set of edition 4 | not there yet | PASS; 1,130 of 1,130 runs match |
| `limits.py` | 13 limits, 78 runs, PASS, 3 s | the same |

`limits.py` passes on the later series too.

## 5. Twenty faults of my own

17 at the limits that `limits.py` meets, 3 at the width, which only edition 4 has. SOURCE: `evidence/plants-*.txt`.

| Fault | Author's | `limits.py` |
|---|---|---|
| The input may have one byte more | seen | seen |
| The limit on the input holds for `ordinary` only | **not seen** | seen |
| Too long an input is cut off, and other words come | **not seen** | seen |
| An empty array isn't counted as a container | seen | seen |
| An object isn't counted | **not seen** | **not seen** |
| Input and literals have a limit each | **not seen** | seen |
| Reserved values go on with the count of the others | seen | seen |
| One reserved fault more | seen | seen |
| No limit on faults, older route | **not seen** | seen |
| One entry more, older route | seen | seen |
| The message names another number | **not seen** | seen |
| No limit on places, `b8-pair` | seen | seen |
| No limit on contexts | seen | seen |
| One event more | seen | seen |
| `CAPPED` told as undecided | seen | seen |
| Visits of an admission aren't counted | **not seen** | seen |
| An admission may be one level less deep | **not seen** | seen |
| The width ends with exit 2 | seen | no, but `a4_limit.py` sees it |
| The message names one digit less | seen | no, but `a4_limit.py` sees it |
| The limit on the width holds for edition 3 too | **not seen** | no, and `a4_limit.py` sees it only with `width-on-edition-3.patch` |

The author's form misses nine. For edition 4 I measured it with its one failing check loosened. The object is harmless: no start that the evaluator accepts has an object deeper than five containers, so only the words of a refusal would change. The author's own 15 faults ran in the author's runs; I didn't repeat them.

## 6. Windows

The author's form begins with `import resource`, which Windows doesn't have. [WINDOWS.md](WINDOWS.md) says what else, how I read `limits.py`, and gives six steps for the PC.

## 7. Shorter

The author's two patches are one text, twice. On edition 4, 54 of its 81 cases concern the width, which `a4_limit.py` tests already. Three of its files are first tries, whose wrong cases the runner filters out again. So `limits.py` leaves the width where it is and works the same way as `a4_limit.py`: it takes a finished BUILD, changes seven numbers in a copy and links that again. One file serves both editions, since nothing in it depends on the edition.

I asked whether the copy is needed at all, since 11 limits can be met at their real numbers. That takes 35 s, and some runs write 440 MB, so the copy stays.

## 8. Where it goes

- `git apply limits.patch` on main or on edition 4, before or after it. It adds `reference/ocaml/tests/limits.py` and a short paragraph in `reference/ocaml/README.md`, beside the two limits that it names first.
- The repository has no list of tests. PROPOSED: in the page of edition 4 for the PC, one line after `a4_limit.py`: `Py reference/ocaml/tests/limits.py "$W/regular2" "$N/limits"; $BAD += $LASTEXITCODE`.
- `width-on-edition-3.patch` only after edition 4. That page then expects 24 cases of `a4_limit.py`, not 23.

Lessons: a test of a patch series counts only on the whole tree: on a part of it the author's test passed, and on the whole tree one mended sentence broke it; and a runner that stops at the first bad suite hides how the other twelve stand.
New ideas: (1) `linux-quickstart.py suites` could run all suites and then name those that differ; (2) the two bare numbers in `admission.ml` could get names and say in their message which one was met, as the others do; (3) `check_pins.py` or the gate could refuse a kept test that checks with `assert`, since `python -O` turns it off.
