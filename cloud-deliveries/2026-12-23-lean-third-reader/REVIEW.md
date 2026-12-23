# Parts 1 to 4 of the Lean text: third reader

Written 2026-12-23 17:44 UTC on main 93fdc265, which was the newest main then. SOURCE = seen in a file or a run here; INFERENCE = argued. I wrote no part of the four.

| Part | Verdict |
|---|---|
| 1 · proofs | **PASS**, as two readers said. I built it and used it, but didn't read it line by line again |
| 2 · corrections | **PASS.** One comment put right |
| 3 · reader of documents | **PASS.** One sentence of README.md said more than is proved; no check cut a file into lines |
| 4 · from the run to the body | **PASS.** The words forgot that no interruption is scheduled |

`ALL.patch` here is the four parts and my `parts/5-third-reader.patch` in one. **It can go in, and no further reader is needed for it** (reason in section 6).
SHA-256 9497fdc9c6db6a9559b02cbbe681c45851e65ce7efd323ff369e695b3efd6869.

## 1 · The statements, first without their comments

My sentence was formed from the statement with the comments cut out.

| Statement | What it says | The comment beside it |
|---|---|---|
| `runs_without_schedule` | An outcome under a schedule is an interruption, or the very same outcome is the one without a schedule | same |
| `Solves.any_run` | If P solves the task: for each input, allowance, schedule and outcome, either the allowance covers p and f a is returned with exactly p paid, or it doesn't and the run is refused, or the run is interrupted | same. Not said by either: that the interruption is the scheduled one |
| `exists_solves_iff` | Some price function fits exactly if there is an input, each is let in, and on each some allowance without a schedule makes the run return f a | same |
| `bodyStart` | The body with the input as its only binding, nothing waiting, one unit of work gone, one event written | same. For an allowance without work it is no state of a run; the theorems ask for a unit |
| `runs_iff_body` | With a unit of work and **no schedule** the program ends with o exactly if its body does from there | the schedule was missing, and THEOREMS.md says that a theorem holds for every schedule unless it says otherwise. Under one it is false: a stop at the entry. Put right |
| `finished_enters_body` | A finished run without a schedule had a unit of work, and is the body's run | same gap, put right |
| the first gcd example | For every a, b some allowance makes the uninterrupted run return gcd(a, b) | same |
| the second | For every a, b, allowance and schedule: the value is gcd(a, b), or the run is refused or interrupted; never failed or stuck | same. **Together they say what a person means**, but not that every larger allowance is enough too. The example `Returns Gcd.program …` above them says that |
| `documentOfBytes` | Bytes that are the UTF-8 form of a text go to the reader as that text, others are refused | same |
| `documentOfBytes_ok` | If a document comes out, the bytes were the UTF-8 form of the text that was read | same. It doesn't say that right bytes are taken; check 4 tests that |

The other examples of part 2 were read the same way; each says what the line above it says. `Solves`: "makes the task empty" could be taken for a task without inputs, which `Solves` excludes. Now: "leaves nothing to compute".
`Audit.lean`, `TEXTS`, `texts`, the three faults, `draw.py` and `both_sides.py` are right. My own seeds 31 and 32 gave 1,400 more drawn programs, 24,711 events, 0 differences.

## 2 · `byteLines`

SOURCE. PROGRAM-INPUT.md promises for one document: strict UTF-8, valid bytes kept, and space, tab, LF and CR skipped between tokens. `byteLines` cuts at LF only and takes one CR before it away. That changes no document, since a CR there is
white space. A CR inside a line stays. What follows the last LF is kept, and only truly empty lines are skipped.
`tools/lines.py` puts 28 files before `e3run` and asks the evaluator about each document in them: wrong and cut characters, no last LF, CR LF, CR alone, empty lines, two documents in a file and on one line, a byte order mark, NUL, U+2028, and lines
of 7,990,000 more bytes. **0 of 28 differ** (`logs/lines.txt`). With two planted faults it finds them (1 and 21 files).
The one difference from the evaluator is stated in CHOICES 17: a document over several lines. An empty file gives no answer; the evaluator refuses an empty document.

## 3 · Build and faults

- Lean 4.34.0, the release archive (SHA-256 caaa9835…46b, the one that the second reader names). `ALL.patch` from nothing on a clean clone: no warning, 1268 theorems, no axiom beyond Lean's three, kernel again 30 files, 132 documents without a difference (`logs/build-all.txt`).
- The folder's own faults: 37 of 37 before my patch, 40 of 40 after. (A kill of mine ended two in the first go; they were run again.)
- **Twelve faults of mine in parts 2 to 4** (`tools/twelve.py`), each with its proofs mended: **6 were noticed before my patch, 12 after.** Not noticed were: a CR alone ends a line; the CR of an empty line counts as a document; a byte order mark is dropped;
  `documentOfBytes_ok`, `runs_iff_body` and `finished_enters_body` weakened.

## 4 · The words

Each changed sentence of THEOREMS.md, README.md and CHOICES.md was set beside its statement. All hold but these, now put right:

| Where | It said | Now |
|---|---|---|
| THEOREMS.md, 1 | a program that calls itself for ever is refused with every allowance | "unless the host interrupts it before" |
| THEOREMS.md, back to the body | nothing about schedules | "Here too no interruption is scheduled" |
| README.md, only compared | proved is "that a document is read from its very bytes" | proved is only that the reader replaces no byte of the line it is given; the cutting is not proved |
| CHOICES.md 17 | one document per line | "ended by LF or CR LF" |

## 5 · My lines that nobody else has read

- **Words:** the four sentences above; the comments at `Solves`, `runs_iff_body`, `finished_enters_body` (`Rules.lean`) and `byteLines` (`Main.lean`).
- **Checks:** `Checks.lean`: an import and five examples that repeat five theorems word for word. `compare.py`: `cuts` and its call. `faults.py`: three faults.

## 6 · Why no further reader is needed

INFERENCE. No definition, theorem statement, proof or line of the program `e3run` is changed. The five examples and `cuts` can only make a check fail that passed before: they were seen to pass, and to fail on the faults for which they are there. The rest is words that take claims back.

NOT RUN: Windows and macOS; a proof checker other than Lean's.
