# The two formulas, side by side

SOURCE: 0526 PROOFS.md §C, bound commit 2291338e466ffc689a6b5d27f337d511cecd296a; cloud 2-STEPS.md §(i)–(iv) and change 2, bound commit 1a017e3799a175d8cdc7741e05871c8c74d0be94. For canonical widths a=bits(n), b=bits(d), a≥b≥1 and d>0, B=b+1, K=a−b+1, R=K+b+3=a+4.

| Schedule | Arithmetic size/emit pass | Two-pass γ or one-pass+copy γ |
|---|---|---|
| Old restoring | B+K(3B+1)+b | 2B+2K(3B+1)+2b+3 |
| 0526 A unmerged | 2B+K(B+1)+b (reserve includes potentially skipped correction B) | 4B+2K(B+1)+2b+3 |
| 0526 C merged B | 2B+K(B+1) | 4B+2K(B+1)+3 |
| Cloud merged b | B+K(B+1)+b | 2B+2K(B+1)+2b+3 |
| 0526 C merged B, kept q (derived, not prior 0526 B) | 2B+K(B+1) | 2B+K(B+1)+R |
| Cloud kept q | B+K(B+1)+b | B+K(B+1)+b+R |

INFERENCE (kernel formula_difference): C−cloud=2B−2b=2 independent of input widths, not the same. Only final correction's sign place is saved in each pass; old top may remain stale and is not part of r. Both formulas are correct for their stated schedules; cloud wins by 2 scheduled visits, not a claim of global optimality. Retained comparison saves one more visit in cloud vs retained C. Old restoring minus cloud is 4KB.

SOURCE cloud 2-STEPS §crux: its original load order with strict "one digit of n OR d" prefetch adds one action/pass; total cloud strict variant = cloud+2. SOURCE 0526 PROOFS.md A: reorder the fixed-zero b−1 load to the end and preload there, then preload next x in preceding quotient action; still B load actions, no extra visits. Under the card's per-operand unit (one n and one d), no preload needed. Thus a strict cloud count with its original load order equals C's numerical count but for a different reason. PROPOSED: choose and state one reading before fixing a tariff.

INFERENCE n=0,d=1 (a=b=1,K=1,B=2,R=5,p=4): old γ23; A 19; C17; cloud15; retained cloud11. The corresponding cloud γ15 plus α=2,R5,T34 yields W=56,C=5 under the draft price convention. Retention γ11,T35 yields W=53,C=5; not adopted, not an actual funded Loom run. If signed top included after low correction, r would incorrectly read as −2; exclude that place.
