# R1 results — all six families exact model

Widths grid2,880 rows and finite schedule counts: [{'op': 'and', 'checked': 65536, 'width_cells': 64}, {'op': 'or', 'checked': 65536, 'width_cells': 64}, {'op': 'xor', 'checked': 65536, 'width_cells': 64}, {'op': 'shl', 'checked': 32768, 'width_cells': 56}, {'op': 'shr', 'checked': 65536, 'width_cells': 64}, {'short_checked': 21844, 'all_exact': True}]

2040 distinct inputs ×2 arms ×5 modes =20,400 model executions: all correct values/same C/E; historical three W match archive.

| task | draft | tight | simple | reviewer | reviewer+short-half |
|---|---:|---:|---:|---:|---:|
| sets | 91392 | 72399 | 87007 | 80924 | 80924 |
| parity | 593367 | 586333 | 590871 | 589617 | 587452 |
| reachability | 699483 | 536883 | 637663 | 635047 | 635047 |
| sieve | 1237416 | 887341 | 1058429 | 1009938 | 1009938 |
| pack | 136699 | 107420 | 123374 | 121411 | 121411 |
| scale | 692067 | 687530 | 690889 | 692067 | 692067 |
| total full | 3450424 | 2877906 | 3188233 | 3129004 | 3126839 |
| total none | 167183479 | 167183479 | 167183479 | 167183479 | 166444879 |

Reviewer reduction9.32%; half9.38%; none saves738600 by short half, not Boolean. Tight/simple16.59/7.60%. New cut traces NOT RUN. Five0373 checkers exact inputs/operand traces/graphs not bound0401, no numeric estimate. Need exact source graph+inputs or reached divmod(width) traces.
