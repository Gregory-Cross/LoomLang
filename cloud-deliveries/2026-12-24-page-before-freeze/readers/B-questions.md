"Judge" means the judge of E4-f: match, difference, or incomplete. "Legal" means that the page allows the document.
1. A compiled program has reached the FullHold of a `mul` and finds no storage for the digits of the product. May it say so in the record? If yes: which cause, which form, which `route`, which exit?
2. A compiled program finds, after the WorkHold of a `mul` and before its size pass, no storage for the digits that it wants to keep. May it say so in the record? What does the record hold, and what is the exit?
3. The same as 1, but the build is an evaluator and not a compiled program.
4. A compiled program has room for 64 open calls, all taken. The next call is refused for work. What does the record show, and which exit?
5. As 4, but there is work enough and the start orders a stop at `hold` of that call with the cause "late".
6. As 5, but the stop is ordered at `commit`.
7. Exit 2, nothing on standard output, standard error is one line `Error: refused: bad start`. The document is legal. Judge?
8. As 7, but standard error is two lines, `starting` and `refused: bad start`. Judge?
9. Exit 0, the first three lines of the record are right, then nothing; five are due. Judge?
10. Exit 3 and the whole right record. Judge?
11. Exit 3, three right lines and half of the right fourth line. Judge?
12. Exit 5, the second line has a wrong number, then nothing. Judge?
13. Exit 0, and the record ends in a right stop of a full call stack (`stack guard`) with all lines that follow it, at a call where the expected record goes on. Judge?
14. The document must be refused. The program writes nothing and ends with exit 7. Judge?
15. The start orders a stop at `commit` of the last event of the run. What has the projection, for `linked-exact`, if that event is the selected one?
16. The start orders a stop at `commit` of a call that no rule fits. Is there a `rule-selection` line? Has the projection a `failure`?
17. A result would be too long for the build, and C is too small for it as well. What ends the run, and with which exit?
18. A result is too long for the build, the allowances suffice, and the start orders a stop at `commit` of that event. What does the record show of the event, and which exit?
19. A compiled program finds no storage for the last line, the projection, after all events have committed. May it write a `memory guard` stop?
20. The start orders a stop before the quote of a `shl` whose stop would be certified. What do `fragments` and `requested` say?
