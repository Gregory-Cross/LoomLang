# The waiting patches, each read before its author's reasons

"Same bytes" means exit and record. SOURCE: read or run here, on 4f07c55f, unless marked. INFERENCE and PROPOSED are marked.

| Patch | Verdict | In the package |
|---|---|---|
| long-runs `1-ledger` | **PASS WITH NITS** | yes, with another comment |
| long-runs `2-text` | **RETURN** | yes, repaired and without its third part |
| long-runs `3-slots` | **PASS** | no: gains too little |
| long-runs `tools/repin.py` | **PASS WITH NITS** | written anew |
| long-runs `test/long_loop_test.py` | **PASS WITH NITS** | its evaluator half, in a form that runs on Windows |
| 0378 `TAKE.patch` | **PASS WITH NITS** | the half that looks sites up; the scopes stay out |
| 0378, eleven corners | **PASS** | yes, each with its answer |
| 0404 `FINAL.patch` | **RETURN** | two of its corrections, in other words |
| 0394 | a report, no patch. Its two findings are right | both are repaired |
| `RECOMMENDED.patch` | Its content: **PASS**. As a file: **RETURN**, it no longer applies | no: it isn't the evaluator |

## 1-ledger

- **Can a byte differ?** No. The list of payments has three readers. `prefix` and `latest_record` are called in `driver.ml` for the older starts, `records` in `program.ml` for the turn of a counted loop under reading A. Those accounts aren't strict; only edition 3 opens a strict one, and it refuses a `reading`.
- **Nit:** nothing said that a strict account now answers `prefix` and `records` with one entry. The comment does.

## 2-text: RETURN

No byte differs. I looked for one in the places you named: control characters, bytes above 127, empty texts, repeated names, and the ends of the limbs. 651,399 texts, lists of names and numbers give the same with the old and the new functions. What is wrong lies elsewhere:

1. **The source gate would fail on the PC.** `guard_tree.ml` knows `add_string`, `check_names`, `add_to_buffer` and `to_decimal` by the digest of their exact text, and `scope-rules.json` binds three rules to lines and digests of `json.ml` and `nat.ml`. Neither the patch nor its README says so. With OCaml 5.3 in place of 5.5.2 the gate gives **35 open guards and exit 1**. With the new digests: 0 and exit 0.
2. **A new compiler warning.** The new constructor `Written` isn't handled in `admission.ml:43`. No such value gets there, but our bar is "no new warning".
3. **`Written` gains about 4 %** (0.53 s → 0.51 s) for a constructor that every later reader of `Json.t` has to know. Left out, and with it the warning.

Kept: whole pieces of text, comparing names as texts, printing numbers below 2^60 directly. The largest number of two limbs is 2^60 - 1, so nothing can wrap. My version has no `unsafe_get` and no function of its own for the names.

## 3-slots: right, but left out

Positions are checked before the read, so the other exception for a wrong position can't show. The gain: none that I can measure up to 10,000 entries, 0.255 s → 0.219 s at 60,000 (200 turns). For that a stored value would get a field that changes when it is read. **Take it again** when a program loops over tuples of some 50,000 entries.

## TAKE.patch

| Half | Gain, 1,000 and 3,000 to 4,000 sites | Cost |
|---|---|---|
| sites | 0.12 → 0.06 s; 1.61 → 0.37 s | one table beside the list |
| scopes, on top | 0.08 → 0.05 s; 0.31 → 0.17 s, only for a chain of `let` that all read | a scope becomes a pair, seven read places and one compared place of the probe go, and the order of its lines changes |

- **No byte differs.** Names of sites are distinct, since the reader refuses a repeated member.
- **Its nit is cured.** As delivered it changes the bound lines of the probe in ten suites. In my version both read places keep their numbers and report the same, so all bound streams stay. Nothing has to be bound anew.
- **Take the scopes** when one definition has thousands of nested `let`.

## FINAL.patch of 0404: RETURN

1. **It breaks a suite.** `run.py` binds the words of `E3/Analysis-below-length`; with the patch suite `a3b` fails. The author didn't run it.
2. **The advice stands before the place:** "expected an array; use ordered elements in brackets at /pool". The place now seems to belong to the advice.
3. **Letters outside ASCII are garbled:** `%S` writes é as `\195\169`.
4. **It lists the profiles by name.** With the seven operations that list is wrong.
5. Some 40 messages get longer; most of them didn't mislead. `a1_compare.py` and `docs/start/MESSAGES.md` know several by their words: in a new recording `argument count at` and `two pool references hold one` would no longer be found.

**What did mislead, and is repaired:**

| Before | Now |
|---|---|
| `unknown B8 primitive at …`, `missing member fixture_key at …`, `unknown site form at …` after a slip in the profile | the same, then `; the profile "a3b-pari" is unknown, check its spelling` |
| `the walk of the admitted roots reached its bound of 100000 entries`, when faults were counted | `the reserved roots have more than 100000 faults, each counted as often as it is reached` |

- **The long name.** On OCaml 4.14 a name of 262,144 letters ends with a stack overflow and exit 2; now it runs. That is a limit of the machine and not an answer. With OCaml 5.3 the old evaluator runs it too, with the same record, so on the PC no exit should change (INFERENCE for 5.5.2).
- The bound of 100,000 entries keeps its words, since compiled programs say the same; the guide now explains them. For faults a compiled program still says "walk". **PROPOSED:** when a start with more than 100,000 faults is next recorded for `a1_compare.py`, its table needs a row for the new words.

## RECOMMENDED.patch

Found on `claude/cloud-2026-12-23-review-of-faster-records`. It changes `a1_records.c`, the writer inside **compiled programs**, and not the evaluator. Read line by line, no byte can change. Its third hunk fails on 4f07c55f, since a comment has come in there. Left out: it would make every compiled image and its receipts old, and its checks need the PC. It needs a package of its own.
