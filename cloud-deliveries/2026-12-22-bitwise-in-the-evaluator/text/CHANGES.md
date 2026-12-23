# From the second text to the third

**PROPOSED.** The second text is the delivery on the branch `claude/cloud-2026-12-22-multiplication-edition-second-text`, the 17 corrections are those of the branch `claude/cloud-2026-12-22-last-review-of-multiplication`. All 17 are in, word for word. Digests: [DIGESTS.txt](DIGESTS.txt), made by `digests.py`. Its report and the readers' records stay on its branch.

INFERENCE · How each was checked. *Records*: `check_changed_sentences.py` runs the smallest starts through both programs, for both observers. The bytes are equal, the members say what the sentence says, and records altered to another reading are refused.

| | Place | Checked by | Result |
|---|---|---|---|
| T1 | MEMBERS, failure of a rejected rule | records, the pattern at depth 0 and 1 | holds |
| T2 | MEMBERS, bare none | records, the chosen body as branch and as else | holds |
| T3 | MEMBERS, argument | records, chains of two and three bare analyses | holds |
| T4 | MEMBERS, lines of a run | records, a ruled call stopped at all three places | holds |
| T5 | EDITION, interruptions | records, a refused ruled call and a refused read in an open analysis | holds |
| T6 | MEMBERS, lines of a run | records | holds |
| T7 | EDITION, operands | records, a read twice (visits 3 and 4) and a sum twice (two names) | holds |
| T8 | EDITION, beginning | read; the linked list is there | no record can show it |
| T9 | CHANGED-SENTENCES | `pages/changes.py --check`; E2 and E3 name WRONG-KIND in their descriptors | no record can show it |
| T10, T11 | EDITION, digits read | records, factors 0·2, 2·0, 0·0, 1·2, 5·2; the C functions | holds; four record digests change |
| T12 | EDITION, digits read | words read are the words of the ranges in the three C builds that watch them (2,401,744 questions, prices included), now without the exception of the zero product; the subtraction 5 − 2^32 reads no digit | holds. That digits outside the ranges change no number is the review's result; NOT RUN again |
| B1 | BUILD-ORDER | counted: 112 files, 56 starts | right |
| B2 | BUILD-ORDER | Git knows 724fd4f1, not 724fd4f0 | right |
| B3 | BUILD-ORDER | read against E4-g | right, see addition 2 |
| B4 | BUILD-ORDER | the starts with definitions by rules, listed by script | right, see addition 1 |
| B5 | BUILD-ORDER | the four files plant failures of storage; `a1_release.py` tests the release | right |

**My additions, beyond the 17** (PROPOSED)
1. BUILD-ORDER: `ruled-call-refused` in step 3, `matched-rule` and `unmatched-after-division` in step 10, for the reference only, as the reason of B4 says.
2. BUILD-ORDER: step 12, the freeze, since B3 speaks of a step after 11.
3. CHANGED-SENTENCES 25 (MUL): it still said that each scan reads all digits, against T10. It now tells the end of the second scan.
4. `runtime/a4_nat.c`: the emission of a zero product reports digit 0 of each operand, two lines and a comment; `a4_nat.h`, its README and `check-c/` follow. The two C corrections of the review are **not** in: they are none of the 17.
5. Programs: `cases/rows.py`, `cases/check_random.py` and `second-evaluator/e4.mjs` follow T10; `cases/plant_faults.py` has two new faults, `check-c/plants.py` one. Paths fit the new folder. `check_against_draft.py` is left out, as the first draft is not here.

**Checks run again** (INFERENCE)
- `make_cases.py --check`, `render.py --check`, `changes.py --check`: pass. Of the 532 record digests (the review counts 534, but one start gives no record) only `mul-0-5-F` and `mul-5-0-F` change, for both observers; no other entry of `checks.json` does.
- `check_random.py`: 23,480 runs, every row of the member table met. `plant_faults.py`: 30 planted, 30 noticed, the unchanged text passes.
- The author's program against `e4.mjs`: 19,300 runs of five populations with new seeds, no difference.
- E3's forms against the reference evaluator (OCaml 4.14): 24,442 runs agree, 4 are refused by both, 46 have another pre-entry ground, as before.
- The C functions: seven builds, no difference; 88 faults planted, 86 noticed, 2 proved to change nothing.

**One remark.** E4-b says: "The ranges are those of the schedule that the price counts." For a zero factor the price still reserves the full second scan, as the review says; a sentence about steps reserved and not made would help there.

**NOT RUN:** any fresh blind reader of this text; the pinned Windows compiler; clang's address checker; any compiled Loom program; the checks of `division/`, whose files are unchanged but for the links; the review's own larger comparison with `e4.mjs`.
