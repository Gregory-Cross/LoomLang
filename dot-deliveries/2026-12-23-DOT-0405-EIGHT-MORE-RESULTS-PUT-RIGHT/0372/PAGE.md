# Who wins? Check the evidence in three minutes

**Try two tic-tac-toe boards.** X moves next; a dot is empty.

```
A           B
X O X       X O X
O X O       X O O
O X .       O X .
```

On A, X must play bottom right and wins the diagonal. On B, the same move fills
the board with no line of three, so it's a draw. These are two separate games,
each just two numbered positions, 0 before the move and 1 afterwards.

What Loom checks is the **graph, not that the graph really describes tic-tac-toe**.
We translated the boards to their exact graphs by hand. A row is
`[whose turn, end label, list of successor indices]`. Players X and O are 1 and 2;
end label 0 means still playing, 1 means X wins, 2 O wins, 3 draw.
The supplied graph includes every position and every legal move. The checker
also treats a nonterminal player with no move as losing.

A certificate row is `[value, countdown, choice]`. In A, the graph rows are
`[[1,0,[1]],[2,1,[]]]` and certificate rows are `[[1,1,0],[1,0,2]]`.
On the winning player's turn choose one legal edge to the same value with lower
countdown; on the opponent's turn every move must have that value and lower
countdown. The countdown reaches a correct end. At an end it is zero and choice
is n (here 2), a sentinel. A draw has countdown zero and a legal draw successor
unless already terminal; no move may lead to a win for the owner. In B substitute
end label 3 and certificate `[[3,0,0],[3,0,2]]`.

**Copy this command in this folder** (Python 3 on Linux, no installation):
```sh
(ulimit -v 1048576; timeout 60 python -B replay-model.py VISITOR-INPUTS.jsonl)
```
The first two lines return `game.0(⟨⟩)` and `game.2(⟨⟩)` with model
W/C of 2253/145 and 2371/150. The next two show refused false end label and
false claim. These are exact logical prices in the resolved old E3 program's
paper model, **not** today's reference evaluator. The latter was NOT RUN:
its source lock differs in three files. See REPLAY.md for the boundary.
A refusal or unfinished computation tells you nothing about who wins.

The full empty board has 5,478 reachable positions and 16,167 legal moves.
Earlier author modeling stopped at the 10M-work cap; the peer reviewer later
reported a reference return of draw with W11,644,290/C681,254 and a 6.5GB record.
That is historical peer evidence, not a rerun here; don't use it as a first run.
The rules can cover cycles because infinite play counts as draw.

SOURCE: 0372 PROGRAM.json, original PROOFS.md; peer 0372 REVIEW.md.
INFERENCE: the two boards and their graph translation.
PROPOSED: a small visit to the certificate model, without a new language claim.
