# The fresh reader of the package, and what became of the findings

A subagent that had written nothing of it read all new files, built them in its own copy, ran the check, `--fresh` and `--faults`, and planted twelve faults of its own. SOURCE for the first two columns: its report. Verdict: **PASS WITH NITS**.

| | Finding | Done |
|---|---|---|
| 1 | `THEOREMS.md`: "a run gives back the values of the calls it made" is false; only the entry's value is given | sentence replaced |
| 2 | README: 06 and 08 aren't let in with every input | says now which inputs |
| 3 | `THEOREMS.md`: 09 and 10 lack "on an input of the documented form" | added |
| 4 | README: 08 also answers `truth.0` and none | sentence replaced |
| 5 | the tool: the equations don't settle a recursion without end; runs that don't return aren't covered | added in README and `Meaning.lean` |
| 6 | `@[implemented_by]` can show the audit another program than the theorems have (a hole older than this package) | the words `implemented_by`, `extern`, `csimp`, `unsafe` are refused; a planted fault for it |
| 7 | the audit checks names, not statements: a weakened `doubleRun` passed | the three statements on 06 and 08 stand in `Audit.lean`; a planted fault for it |
| 8 | header of `Audit.lean` inexact | replaced |
| 9 | `Reading.lean` doesn't say what `read` can't read | added |
| 10 | four unclear wordings | replaced |

It also saw that the check would compare one program twice in place of another; the check now asks for each of the four names.

Not mended: the statements on 09 and 10 aren't pinned in the audit in the same way (PROPOSED for the next change of that file). The reader didn't read the package a second time; the mended package passed the check and its 17 faults.
