# Two installs, second reading

Written 2026-12-24T03:54:13Z, after everything else here was pushed. Series and pages are for `875e89adacfd5bb1d9f25c46ac66f5e5d81348d2`, today's `main`.

| Unread piece | Verdict |
|---|---|
| Program 14 and its line in `examples/run.py` | **May go in, with this change:** its page names the limits (patch 5). Right for every input that the page allows, by proof and in 300 trials; the prices are right |
| `public.py` | **May go in, with this change:** its page names three conditions (patch 5) |
| `playground.js`, the changed tests | **May go in** |
| The loop page | **May go in, with this change:** two clearer places (patch 5). Three new readers were right on the first run |
| Old patch 4, front pages | **May not go in.** Main has done all but one sentence. The new patch 4 is that sentence |
| Patch `5-tree` | **May go in.** No difference in 5,000 drawn starts nor in any other trial |
| Patch `6-kept` | **May go in, with this change:** patch 7. A fault that runs a program which has to be refused passed every test we have |
| `pin.py` | **May go in** as a tool of the install, if the second build is never left out |
| Both old install pages | **May not go in.** They could have put a private mail address into public commits. New pages here |

**To install**, in either order:

| Package | Page | Commits | Tree on `875e89ad` |
|---|---|---|---|
| shelf and pages | [shelf/INSTALL.md](shelf/INSTALL.md) | 5 | `2c639294782fe4636b3af1c8cd4d8f9e542b436e` |
| faster evaluator | [evaluator/INSTALL.md](evaluator/INSTALL.md) | 1, of 7 patches | `bd7f225706f16ed2b25038cfef0acb47db2afd71` before its pins |
| both | | | `348e5c56c5039c70a287d362ada0f9ca6a04de65` before the pins |

Mine are [shelf/4-front-pages.patch](shelf/4-front-pages.patch) (one sentence), [shelf/5-limits.patch](shelf/5-limits.patch) (sentences of four pages), [evaluator/7-missing-site.patch](evaluator/7-missing-site.patch) (one test), the message of the evaluator's commit and both pages. All other patches have the bytes of their deliveries.

## Still open

1. **Windows and PowerShell 5.1: NOT RUN.** Neither the pages nor the images nor `check_pins.py` to its end. Every line of both pages ran in PowerShell 7.7 on Linux; for the evaluator, the native build, the suites' runner and `check_pins.py` had stand-ins.
2. **For the owner:** the 2,971 rows of the source gate, 0 open guards. I got the same numbers. The advice of the first reader was to accept them; I didn't judge the rows.
3. **Nobody has read what is mine:** some ten sentences, one test, two pages.
4. Not repeated: the column "compares positions" of program 14 (that program isn't in this repository; its page now says so) and the 43,195 work of the loop with a tuple. Not tried: human readers, macOS, compiled programs.
5. With edition 4 already in, neither page is meant. The evaluator's page stops there by itself.

## What the ten questions gave

- **1 to 5:** [SHELF.md](SHELF.md). Program 14 with 130 changes and 130 reads gets `No answer`, since the record passes 64 MiB, and with 500 of each `Nothing compared`. Never a wrong number.
- **6 to 9:** [EVALUATOR.md](EVALUATOR.md). Patch 5 rests on one thing: the tree is made anew from the list whenever the list changes, and names in it are distinct. Both hold. Up to four times faster for many sites in one definition, about a quarter less time for long loops and 7 MB in place of 23; the rest as before, nothing slower.
- **10:** [PS51.md](PS51.md). The check with `git diff` still says what it promises.

[tools](tools) has my programs (`SCRATCH` stands for a folder of your own), [logs](logs) what they printed. Statements are SOURCE unless marked.

Lessons: a clone made for safety forgets the name and address set in the repository, so a page that commits in a clone must set and show them; and a test for "not found" needs a missing name before all others and one after all others.
New ideas: PROPOSED (1) `git config --global user.useConfigOnly true` on the PC, so that Git refuses to commit where no address was set for the repository (owner); (2) a look at the addresses of all new commits before each push to the public repository (the push tool); (3) stand-ins in a rehearsal are programs on the path, never PowerShell functions, which swallow `--` (`tools/reh.py`); (4) `run.py` of the shelf could count a long record in place of keeping it, as `stream-loop.py` does, and program 14 would then reach its whole table (examples).
