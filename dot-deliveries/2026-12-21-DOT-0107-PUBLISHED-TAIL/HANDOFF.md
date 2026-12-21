# 0107 handoff · Published record versus accepted tail

**Author result:** 44 synthetic output cases matched. The independent-review slot is unfilled here. No native run, OS reproduction, installation, protocol edit, or compiler acceptance is claimed.

Start with [REPORT.md](REPORT.md). [TAILS.json](TAILS.json) retains the labelled one-byte duplicate outcomes, per-call accounting, and the four-record TP1 controls. [PREDICTIONS.md](PREDICTIONS.md), [RUN.log](RUN.log) and [SOURCE-CHECK.log](SOURCE-CHECK.log) record predictions and executed checks. [check_tails.py](check_tails.py) reproduces the ledger; [crosscheck_tails.py](crosscheck_tails.py) checks its formulas and exact bytes by a second author method.

Lessons: Publication and a paid Commit can precede any accepted output; equal byte and LF counts do not imply a matching prefix.

New ideas: For an outside check, use the smallest two-chunk line and the one-byte earlier-line edit as independent separators, without the author scripts or any live replay. The first distinguishes a strict tail check; the second distinguishes LF count from evidence of prefix equality.
