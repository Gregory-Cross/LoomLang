# 4. The checks on the final tree

SOURCE, run here: Linux, four processors, 15 GB, Lean 4.34.0 (sha256 of the zip `5f14e0f3…e3adb4`), OCaml 4.14.1, gcc 13, clang 18. The tree with A, B and C is **`5b61745ffa5f52234dce1105a1cbdddc16573924`**. The long runs were made one step before it, at `5fc8d67a`; step 67 changes two pages and nothing that a check reads.

| | Result |
|---|---|
| **The script** ([fit.py](fit.py)): A, B, C, each two, all; and all six orders one after another | the same tree by 7 ways; 9 of 9 planted faults stop it ([script.txt](results/script.txt)) |
| **Digests**, as in behind-list ([checks/pins_linux.py](checks/pins_linux.py)) | 581 in code, **0 unknown**, 0 wrong. A digest planted in a folder of proofs is found. No old digest of a changed file is left anywhere ([pins.txt](results/pins.txt)) |
| **A**: `run_note_test.py`, `linux_compile_test.py` | all right; all passed |
| planted faults of A | **36 of 36**, the clean tree passes |
| six kept tests of the compiler, `a1_once.py --reference`, `same_text.py` | all pass; 13 profiles the same |
| the visitor pages, `examples/run_test.py`, 516 links with their headings | 746 as printed, 0 not; 0 wrong; 0 broken |
| **B**, `E4`: build and its ten checks | all pass: 76 files, 7,908 proofs, 154 fingerprints, 1,076 statements, 895 documents beside the frozen records |
| `E4-shelf` | 296 files, 13,551 proofs, 182 fingerprints, 0 moved |
| `needs.lean`: is a theorem on files true without the yes? | no, for all five; still proved |
| planted faults about files | `E4` 12 of 12, shelf 4 of 4 |
| **C** alone on main, `--texts` | 53 fingerprints, 0 moved; audit and `tool.py` pass |
| C with A and B, `--texts` | the same |
| planted faults of C | build 41 of 41, last step **10 of 10 with main's stricter judge**, `tool.py` 4 of 4, the heavy ones 23 of 23: **74 of 74** |

## What a join could have made idle

- **All 432 planted faults of the five folders of proofs still meet their text** ([checks/idle.py](checks/idle.py)): 0 idle. For 62 of them there is nothing to compare, as they add a file or exchange two operands.
- **Two of A's were idle** through my own step 45; they stand at their new place.
- **My own run was idle once:** Lean brings a `clang` along that has no C headers. With it first on the path `linux_compile_test.py` fails on the clean tree, and then every planted fault "is seen". The control on the clean tree showed it; the run was thrown away and made again.
- The ten faults of C that only the judge can notice were the ones to fear, since the judge under them is another now. Each is noticed for its own reason.

**NOT RUN:** Windows, macOS, `check_pins.py` itself (224 files outside the repository had a stand-in here), `a1_once`, `a1_offer`, `a4_ends` as builds, `test_a1_import.py`. The other planted faults of `E3`, `E3-shelf`, `E4` and `E4-shelf`, which speak of files that no step touches. The checks of `E3` and `E3-shelf`, for the same reason. B alone as a tree of its own: its two folders are byte for byte those of the tree that was checked.
