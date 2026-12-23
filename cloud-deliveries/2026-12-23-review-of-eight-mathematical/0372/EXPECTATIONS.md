# 0372: expectations before opening the proofs and checks

Written 2026-12-23T12:08:20Z. Read so far: the task, the file list and the price sheet. Not read: program, proofs, page, checks.

What must hold
1. Soundness: accepted (rows, cert, start, claim) implies the claimed value is the value of start, infinite play counted as a draw.
2. Completeness: each well-formed game and each true claim has an accepted certificate.
3. Malformed input ends in a refusal, never in acceptance and never in a stuck run.

Where a gap is likely
- A winner's choice must be a listed move, to a row with the same label and a strictly smaller rank.
- A loser's position needs every move to go to the winner's label with a smaller rank. A list of no moves passes such a loop by itself.
- A draw position needs both: no move into the mover's own win, and one move (or an end that is a draw) that stays in draw.
- A row with an end and moves: which one counts must be said.
- Rank compare with a field that is no number gives none; none must not pass as "less".
- start equal to the number of rows; a move target equal to it; a certificate longer or shorter than the rows.
- Extra fields in a row, and a label outside 0, 1, 2.
- Only reachable rows checked, or all: then a bad unreachable row may refuse a true claim.
- A price bound for "all accepted inputs" must have the bits of ranks in it, since ranks are free numbers.
