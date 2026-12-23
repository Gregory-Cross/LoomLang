# What has actually been checked in observed time bands

Evaluator-only historical, single observations (0436 and 0444). These are not predictions or a frontier. All compiled times and maxima NOT RUN. No extrapolation or inferred speedup. Wrong-certificate controls are successful computations returning false, not compiler errors.

| observed elapsed band | complete certificates (0436) | complete constants/library/checks (0444) | compiled |
|---|---|---|---|
| Within one second | factor150-wrong, color12-wrong, color60-wrong, color12, matrix2-wrong, matrix2, color60, poly31, poly31-wrong, matrix8-wrong, matrix8 | check_sqrt23, check_sqrt23003, check_sqrt23004, library0, check_sqrt225, sqrt225, pi25, log225, e25, phi25, check_phi25, check_sqrt2100, check_sqrt2200 | NOT RUN |
| One second to one minute | poly63, poly63-wrong, prime50, prime50-wrong, prime100, prime100-wrong, factor150 | sqrt2100, pi100, log2100, e100, phi100 | NOT RUN |
| One minute to ten minutes | None observed | None observed | NOT RUN |

The old prime200 attempt ended at 250s with no terminal and prime200-wrong at 5.647s (aggregate budget remaining); both were killed under the stated prior limits, not mathematical refusals. Matrix32 and matrix64 pairs were not executed. Native constant producers at 50/200 places were not executed; do not treat model times as runtime. No largest size ending within ten minutes has been established.

The peer reviewer reports compiled image limits (“record bytes”, “account capacity”, other resource caps) on separate starts; these are peer observations, not reproduced by this card. In particular the peer record-byte case is 1 shifted left by 1,536,006; the peer account-capacity case is 0 shifted left twice by 2^61 with W=2^80. Neither is asserted to be global minimal.
