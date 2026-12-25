An initial unsplit MainMore24 compilation reached the 150 s wall bound
(exit 124, no output), not a pass. The split yielded checked
MainNone24, MainNoneCaps24, WholeNone24, BestPrices24, and the best
shape and local price cap modules. Its input source is retained as
attempts/MainMore24-timeout.lean.txt. The first MainBestPass24 attempt
had a tactic branch-focus problem ("unsolved goals"); its source and
log are in attempts. The R1 retry fixes the tactic nesting, not the
bound, actual source, expected answers or grant.

The graph-binding.log contains the failed attempted rfl proof,
including a sorryAx diagnostic caused by compilation failure.
That module was not accepted. The final GraphBinding24 is a runtime
complete repr equality check, whose output is graph-check.log.
No proof in the accepted closure uses the failed rfl.
Initial proof hashes are as frozen; some changed during proof
development, so PROOF-FREEZE and best-final-freeze are initial attempt
records, not the final file manifest. The final source hashes are in
CHECKED-MODULES.json and the output bindings. PANEL-FREEZE SHA remains
unchanged; its paths are relative to the original scratch layout.

Final bounded attempt: MainBestPass24-R1 reached 150 s wall limit with
exit124, no compiler output. WholeBest24 and FinalBest24 then exited
1 on the missing MainBestPass24 import. They are NOT PROVED, not
negative mathematical findings. The exact attempted text is retained
with .txt suffix in attempts; there was no additional retry. The
unclosed obligation is the actual optimum main normal branch
composition (point false, goal row false, refutes false/true) with
all helpers correct and correctly shaped; its final price bound and
wrong-shape branches are already checked. No changes to the grant.
