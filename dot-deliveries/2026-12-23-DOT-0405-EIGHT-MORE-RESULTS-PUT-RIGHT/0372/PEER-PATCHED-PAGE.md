# Who wins? A strategy with proof

Try a game you can play with counters: three piles with 1, 2 and 3 counters.
Players take turns removing at least one counter from just one pile.
The player who takes the last counter wins. If it is your turn with nothing left, you lose.

Suppose you go first. I can always leave you a position in which the three piles XOR to zero.
XOR is binary addition with no carries. In binary, 1=01, 2=10, 3=11; each column has two ones.
So the starting piles are balanced: XOR=0. Changing one pile changes at least one column's parity.
If a position has nonzero XOR, take its highest nonzero bit and find a pile containing that bit.
XOR that pile with the total XOR; its highest changed bit goes from one to zero, so it gets smaller.
That legal move restores XOR=0. From a nonzero position the second player can do this every turn;
each move strictly reduces total counters, so eventually the first player has no move. Second wins.

For example you remove one from pile3, leaving (1,2,2). I remove the last counter from pile1,
leaving (0,2,2). If you empty one remaining pile, I empty the other. If you reduce it to one,
I reduce the other to one, then mirror the last pair of moves. Every possible legal first move
has a response, not only the one illustrated.

## Record the evidence, not the entire tree

Number every position in the finite game. List its legal moves and whose turn it is.
Mark end positions with a winner or draw. The checker also treats no available move as a loss.
For every position where a player can force a win, give its winner and a countdown number.
On that player's turn, supply one legal move to the same winner label with a smaller number.
On the other player's turn, *every* legal move must have that label and a smaller number.
End with zero. The positive countdown falls whichever move the opponent takes; it cannot fall forever.
So the winning strategy must reach the correct end. It is not enough to show one chosen play.

The Nim example has40 reachable positions and108 moves. The host independently checks binary parity.
The exact E3 model's verified answer is P2, with W65,540/C3,897 logical units. These are not seconds or RAM.
`GAMES.json` and `PANEL.json` contain the exact numbered positions and evidence; restore archive if needed.

## What if no one can win?

Imagine A (P1 to move) offers B or a terminal loss for P1. B (P2 to move) offers A or a terminal loss for P2.
P1 can always choose B and avoid losing; P2 can always choose A and avoid losing. Together they cycle.
Neither can *force* a win even if the other could make a mistake. This is a draw in our rules.
To verify draw, check a safe draw successor for the owner and that none of the owner's other choices
is a winning region for that owner. Then each player's nonloss strategy works against all opponents.
The independent reader checked this by hand, then ran it on Linux: `game.2(⟨⟩)` (draw).
Remove B→A and P1 wins; remove A→B and P2 wins. Both altered graph certificates ran as expected.
A false countdown around the cycle is impossible, because it must decrease both ways.

Tic-tac-toe also fits these rules: X or O wins on three in a line, full board without either line is draw.
The late game in our examples has a fork with only one move to block, so X can force a win.
The full empty board's exact reachable graph has 5,478 positions; its mathematical result is draw,
and the checker accepts it: W 11,644,290 / C 681,254, measured later by a reviewer with the reference evaluator.
That is above the 10-million-work limit of our own model runs, which stopped there.
The checker proves the value of the graph it is given. That this graph is tic-tac-toe is not checked in Loom.
The smaller complete subgames are measured separately in REPORT.md.

Only explicit `game.0` (first wins), `game.1` (second wins), `game.2` (draw) certify an answer.
A wrong certificate, missing result or physical cap is not evidence of the opposite outcome.
See REPLAY.md for exact bounded Linux runs; no Windows release or larger game solver promised.

SOURCE: Charles Bouton, *Nim, A Game with a Complete Mathematical Theory* (1901–02),
https://webdocs.cs.ualberta.ca/~hayward/cgt/asn/bouton1901.pdf, read 2026-12-23.
INFERENCE: XOR strategy and countdown proof above. PROPOSED: exact finite-graph certificate in E3.
