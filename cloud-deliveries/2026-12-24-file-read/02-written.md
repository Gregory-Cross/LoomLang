# 2. Written.lean against my rules

SOURCE unless marked: read and run here. My rules: [01-rules.md](01-rules.md), pushed before `Written.lean` was opened.

**Verdict.** Every rule that gives a meaning gives the page's meaning. I found no document that the page admits and that means another thing by the rules. **The other direction parts often: the rules give a start to many documents that the page forbids.** The file said so in half a sentence, without a list. One rule was also weaker than its own comment (the width, below).

## How I compared

1. By reading, rule by rule (the table).
2. By running. `right` and `one` prove that the rules mean what the Lean reader hands over. So the reader can stand for the rules, and I put it beside `checks/page.py`, my own program made from the page alone: every site, operand, scope position, value, the input, both allowances and the planned interruption.

| Documents | One meaning | Two meanings | Both refuse | Grounds or screen | Only my program takes it |
|---|---|---|---|---|---|
| 1,562 of the repository (edition 4's whole set and others) | 1,065 | **0** | 347 | 145 | 5 |
| 80,000 made by small changes, other member orders and blanks (`checks/fuzz.py`, seeds 1 to 8) | 17,932 | **0** | 58,676 | 3,392 | 0 |

The five are my omission: the page's bound of 100,000 on walks from the roots (E3-d) stands in no rule of 01. **The evaluator too:** on the 895 of the set and 5,000 of the others it refuses exactly what my program refuses, or what has several grounds or a screened operand; it answers all else ([results/evaluator.txt](results/evaluator.txt)). So the 46 left open in 01 are explained: 2 with several grounds, 44 with a screened operand (`a live operand is an analysis`). **The comparison can fail**: see [results/beside-faults.txt](results/beside-faults.txt).

## Rule by rule

| `Written.lean` | Mine | |
|---|---|---|
| `Blank`, `Plain`, `Text`, `Items`, `Members`, `File` | T2 to T10 | the same. UTF-8 is Lean's `toUTF8`, so strict; a byte order mark is a letter and no blank; `Text 64` counts the outermost; `Nodup` compares names as texts |
| – | T1 | **missing: 8,000,000 bytes** |
| `Has` | M7 | the same: the order of members means nothing |
| `Stands` | V1 to V3 | the same, but the width `w` was bound to nothing. **Mended** |
| – | V4 | missing: no two labels with one content |
| `Names.Choice` | V8 | the same: the only choice with the name |
| `Binds` | P8 | the same: exactly one place of the scope |
| `Says`: `loc`, `lit`, `letIn`, `call`, `tup`, `cas`, `caseOf`, `caseElse`, `prim`, `len`, `get` | P4, P5, P7, P8 | the same: a let isn't in scope in its own first part; a branch's binder has its written *position*, not its number; left stays left |
| – | P6, P9 | missing: one place for each site, none left over, as many arguments as parameters |
| `SaysPattern`, `SaysRule`, `SaysRules` | P7, P10, P11 | the same: a variable twice gives no meaning; parameters are hidden |
| `SaysDefinition` | P2 | both `root` and `rules`: the root counts. The page forbids it |
| `SaysChoices`, `SaysSchedule` | V8, M5 | the same; whether the place is there isn't asked |
| `SaysStart` | S1, V6, S3 | the same: `W` is work, `C` construction, both must be there. The profile counts only as "is it `a4-pair`" |

## Lines that I didn't believe at once

- `digits`: `s.toList = (Nat.toDigits 2 n).reverse`. Right: 6 is `011`, 0 is `0`, a high zero has no n. **But `w` stood free**: `["natural",7,"011"]` was 6, while the comment promised "how many there are".
- `num`: `Nat.toDigits 10 n`. Right: exactly one numeral for each number, so a leading zero is excluded without being named.
- `loc`: the parameters stand in the scope in written order, the lets in front of them. "The innermost first" is loose for parameters, but it is how `Run.lean` lays out its environment; 18,997 documents with their positions agree.
- `plain` has no premise that `rules` is missing, `ruled` has one that `root` is missing. So the two never overlap, but the first takes a document that has both.
- `caseOf` and `caseElse` could overlap at `null`. They don't: an expression is always the name of a site.
- `xs.Nodup` in `SaysRule`. A variable written twice is a *ground* on the page and no meaning here. That fits: such a document has no run.

## Documents for which rules and page part

`checks/part.py` writes them. For 02 to 13 it is **proved in Lean** that they say a start by the rules (`checks/part.lean`, no gap, also on the mended rules); for 01 only that its label stands for 6; 14 was seen, not proved. The page forbids each by the rule named, 12 by its grounds. The Lean reader and the evaluator both refuse all but the last.

| | Document | Page |
|---|---|---|
| 01 | a number of width 7 with three digits. *No longer after the mend* | V2 |
| 02 | one content under two labels | V4 |
| 03 | two arguments for one parameter | P9 |
| 04 | a site on no path, which names nothing | P6 |
| 05 | `guard_mode`, and a definition with `conditions` | M1, P12 |
| 06 | a definition with `root` and `rules` | P2 |
| 07 | the profile `b2-pair` | M3 |
| 08 | one site as two fields of a tuple | P6 |
| 09 | an entry with two parameters, the second called `entry` | P1, P3 |
| 10 | without `batch`, `start`, `selection`, `builtin_pool`, `export`, … | M1, M2 |
| 11 | a value in the pool that contains itself, unused | V3 |
| 12 | three grounds: an analysis under `a3a-pair`, a branch number too large, a case not covered | E3-d |
| 13 | a definition called `a.b`, a choice called `x.y` | P3, V8 |
| 14 | document 00 with blanks up to 8,000,001 bytes. **The Lean reader takes it; the evaluator refuses it** (`program: a start of more than 8000000 bytes`) | T1 |

**What this does to the theorems: nothing false.** All of them speak of a file that the reader has taken (`Admits`, `FileRuns`). `FileSays` alone is no praise of a document, and `Written.lean` now says so with the list. For 14 the theorems speak of a file that isn't a document of edition 4; what they say of it is still what stands in it.

**Why I didn't put the missing conditions in.** Those of 02 to 13 stand in the reader and in `Admission.lean` already. As rules they would be the reader's text once more, and the 182 lines are worth something because they are short and different. A theorem "whatever is allowed is taken" would need them; it is open. The bound of 14 needs a change of the reader itself: `if bytes.size > 8000000` in `documentOfBytes` of E3 or E4, one more premise in `admits` and `file_iff`. PROPOSED, not done, since the task was to show that the reader is the same as before.
