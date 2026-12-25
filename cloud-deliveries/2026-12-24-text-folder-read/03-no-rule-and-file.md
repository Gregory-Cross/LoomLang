# 3. Rules that match nothing, and the join with the file reader

Written 2026-12-25T04:04Z. SOURCE unless marked. A subagent built and planted; I read every changed line of `no-rule.patch` and the statements of `FromFile.lean`.

| | Proof | Into main now? |
|---|---|---|
| `no-rule.patch` | **sound** | **No.** The compiler of main and of the whole list writes no such text, and the folder's own check breaks. It goes in with the compiler's patch and the edits below |
| `FromFile.lean` | **sound, two comments too strong** | **No.** It needs patch 20 of file-to-program, which isn't in the whole list |

## no-rule.patch

**What it says.** A definition by rules needs at least one rule; that one of them takes every call is no longer asked. New supposition `r_unmatched`: on the row of the rules, with all parameters full and no head that fits, `a1_match` gives a number below 0, and either a limit is met or the run has this end: the failure of the row's definition with these values, balances and events unchanged. `Right` keeps its words.

**Where it could cheat, and doesn't**

| Suspicion ([01](01-before.md)) | Found |
|---|---|
| a premise already says that nothing matches | No. `found_first` proves both ends: the language's first match is C's, or neither has one |
| the failure of the language's own run is supposed | No. `Doing.beside` proves it by `run_stop` from `firstMatch = none`. `unfit` is computed from the table and the cells and names no run |
| the supposition contradicts another | No. The example machine meets it; `r_match` needs a head that fits |
| the wrong definition is named | No. The new check `numbered` refuses two definitions of one name (tried) |
| false of the runtime of today | Empty, not false: `valid_rules` refuses such an image, exit 2 (RAN). With the compiler's patch: exit 0 and the failure in the last line (RAN) |
| it widens another in silence | `r_projectStop` now covers the failure's last line too, with the same formula. The author says so |

Five faults planted in its statements: all stop the build. Axioms: Lean's three.

**"This patch may go in before the compiler's" (its page, Open) holds of the proof, not of the folder.** Needed with it:

1. `checks/texts.py` ends with a `ValueError` at `gap.json` on both bases (RAN, by me too). It is the first step of `check.py`.
2. `checks/Audit.lean` still demands that a program without a covering rule be refused; now it is accepted, so the audit stops. "Eight programs" becomes seven.
3. `checks/faults.py`, "a definition that may not match passes": its old words are gone.
4. `fingerprints.txt`: `Gap.accepted` and `Gap.right` are missing, and nearly all move.
5. README and THEOREMS: 30 suppositions (27 and 3; 23 about the runtime), nineteen texts, `r_unmatched`, "the value, the stop or the failure", and the sentence that such a definition has no text.

It applies without a change after my series (RAN: `git apply`; not built there).

## FromFile.lean

**What it says.** `joined`: the text is accepted for p; the computer has the suppositions; the bytes are a document that edition 4's reader takes; the language admits p; and `same`: program, input, allowance and plan that the image is given are what the bytes say. Then exit 0 means a report, or a record that is that of the one run of these bytes. `Doc.joined` proves the last three premises for one document of 579 bytes.

Do both sides speak of one program? Yes, and of one input, allowance and plan. Not of the rest:

1. "**For one document nothing stands between**" is too strong. The start is a value in Lean; that the image was given these bytes stays supposed. The author's page says so in its table, the file doesn't.
2. "**And the text carries the digest of this document's subject**" stands in no theorem. A wrong digest or handle in `Doc.start` still builds (RAN), and then the half about a run is empty.
3. The page speaks of one open premise. There are two: `same`, and that the language admits the program.

**Remedy for 2**, built by the subagent: [later/doc-happens.lean](later/doc-happens.lean), theorem `Doc.happens`. The example computer runs this very start with exit 0 and closes a run, so `Doc.joined` isn't empty. PROPOSED: take it in with `FromFile`, and all four theorems into the list of fingerprints.

When it comes: `shelf-bare.json` has no C text beside it, so `texts.py` fails; it must stand in another folder. And `check.py` refuses a file that neither `Text.lean` nor `Texts.lean` imports.

Three faults planted in it stop the build.

**NOT RUN:** the whole `check.py` with either; the author's 1,320 runs of images without cover; that the two cheats of point 2 stop at `Doc.happens`.
