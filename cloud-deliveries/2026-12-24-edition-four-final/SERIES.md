# The series

Eight patches in [series](series), one form, without the member `L`. SOURCE: cut from one tested tree by `tools/series.py`, which puts each repair into the patch where its file belongs. After the eighth patch the tree is that one, byte for byte.

**Base:** main `c6ef29ca` with the eleven commits of `three-installs` (all but 04).

| Patch | The patch of `edition-four-last`, and besides |
|---|---|
| `1-evaluator` | older profiles keep `L` in their divisions (`mend/1`); a document of more than 8,000,000 bytes is refused in words, where the evaluator ended like a crash; a wrong command ends with 1 and `command: ...`, no longer like a refusal |
| `2-edition` | the rule for a refusal (E4-e, E4-f), in the runner too, with 13 tests more; what a judge may leave out (E4-f); 278 documents more, 843 in all |
| `3-compiler` | an image says `refused:` when it refuses the document; the writer refuses malformed documents in words, with the test `writer_refusal.py`; `a4_texts.py`; the counts of `plan_runs.py` |
| `4-judges` | the rule in both comparers; after a program's own stop every byte is compared (`mend/2-and-3`); more tests; `a4_storage.py` and two starts in `a4_ends.py` |
| `5-last-place` | one check of drivers and calls ([DRIVERS.md](DRIVERS.md)) with the tests of both |
| `6-design` | one sentence in the fourth rule on judging |
| `7-lean` | digests and counts |
| `8-old-gaps` | new: `e3-gaps.patch` as it was, a kept test of edition 3 outside its frozen folder |

**Not in the series:** [e3-words.patch](e3-words.patch), the writer's part for edition 3, for main alone. Patch 3 holds all of it. If it is on main first, [3-after-e3-words.patch](3-after-e3-words.patch) takes the place of patch 3. SOURCE: the end is the same tree.

## If the patch for image parts comes on top

It touches `a1.h`, `calls.py` and `a1_emit.py`. What of this delivery stands near it:

| File | What changed here against `edition-four-last` |
|---|---|
| `runtime/a1.h` | nothing |
| `machine/calls.py` | one expression each in `_read` (the root may be missing) and `check_profile` (the list of parameters) |
| `machine/a1_emit.py` | new: `loads`, `shaped`. Changed: `decode`, `start`, `prepare`, `read`, `uses_calls`. The checks of the document stand in `start`, those of the parts of the offer in `prepare` |

Not in those files, but an input check may meet them: `m1_program_run` in `runtime/a1_runtime.c` sets `refused` where the document is at fault, by the new `faulty`, and `integration/child.c` says `refused:` for an envelope that it can't read. **An input check that refuses a document in an image of edition 4 must set `REFUSED(true)`, or its run counts as no answer.** One that finds the image itself at fault must not. `a2_subject.py` checks more too. INFERENCE: the patch isn't public, so nothing was tried.
