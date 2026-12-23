# 0361 simulated independent library reader

Read PAGE and LIBRARY only for arithmetic and construction guidance; see READING.md for the specific wire gap, page-only scope and exact transport hint. The page explicitly points to a full example elsewhere, so this is not a claim that the full set of public teaching resources lacks an envelope. Within the narrower requested reading boundary, I could make the graph and predict answers before the root supplied the envelope. The displayed CLI and extraction example were sufficient for their parts. The actual result is assisted-launch success, not fully page-only success.

I used extract.py for frac_read and its 16-definition transitive closure (no unnecessary whole-library harness), then wrote my own unary main(p)=frac_read(p). Predicted three carrier answers in EXPECTED.txt at 09:52:13 UTC, before any run; final wire inputs frozen at 09:52:21 UTC. All three runs 09:52:25 UTC on pinned workshop-base356/build/evaluator under shared flock, 1GiB AS, 5s timeout, 128MiB output cap; all exits 0, no stderr. Inputs, raw captures, log and hashes preserved.

| Input | Hand prediction | Observed |
|---|---|---|
| raw (-6,4) | reduce -3/2; qout.0(⟨zrow.1(2),2⟩) | exact match |
| raw (-6,0) | qout.1(⟨⟩) | exact match |
| raw natural 1, not pair | qout.2(⟨⟩) | exact match |

No exact price prediction was made. OBSERVED.txt gives actual committed counts and totals; this is bounded arithmetic evidence for these inputs. It neither proves general reduction/shape correctness nor shows a fresh installation or compiler agreement. No external examples or other tests were read.
