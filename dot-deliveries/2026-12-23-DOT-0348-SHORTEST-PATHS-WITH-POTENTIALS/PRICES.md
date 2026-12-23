# Exact logical prices (primary and scale)

SOURCE: per-case model/native ledgers. Primary W/C/E are exact actual matches. Scale completed models not native unless MATCH. Cap supplies no actual paid count.

| Primary graph | Answer | W | C | E | Actual |
|---|---|---:|---:|---:|---|
| same-vertex | shortest.0(⟨0,0⟩) | 1727 | 110 | 441 | MATCH |
| negative-self | unbounded.0(⟨⟩) | 1782 | 124 | 503 | MATCH |
| parallel | shortest.0(⟨2,0⟩) | 4919 | 293 | 1150 | MATCH |
| zero-cycle | shortest.0(⟨0,0⟩) | 6679 | 386 | 1553 | MATCH |
| negative-edge | shortest.0(⟨3,0⟩) | 10311 | 623 | 2280 | MATCH |
| disconnected | no-path.0(⟨⟩) | 2858 | 179 | 714 | MATCH |
| cycle-not-reachable | shortest.0(⟨5,0⟩) | 9025 | 566 | 2052 | MATCH |
| cycle-cannot-target | shortest.0(⟨5,0⟩) | 9396 | 591 | 2107 | MATCH |
| relevant-negative-cycle | unbounded.0(⟨⟩) | 4256 | 277 | 1093 | MATCH |
| ladder8 | shortest.0(⟨0,1⟩) | 24035 | 1489 | 5044 | MATCH |

| Ladder n | Probe | Model W or required prefix | Model C | Model E | Actual status |
|---:|---|---:|---:|---:|---|
| 16 | grid | 53780 | 3551 | 10644 | MATCH |
| 32 | grid | 117778 | 8160 | 21808 | MATCH |
| 64 | grid | 252840 | 18375 | 44148 | CAP |
| 128 | grid | 538928 | 40811 | 88828 | CAP |
| 256 | grid | 1134324 | 89665 | 178212 | CAP |
| 512 | grid | 2373470 | 195298 | 356944 | CAP |
| 1024 | grid | 4950552 | 422441 | 714420 | CAP |
| 2048 | grid | 10000062 required prefix | — | 1399063 | NOT RUN |
| 1536 | binary | 7666916 | 665124 | 1071908 | NOT RUN (binary probe) |
| 1792 | binary | 9055957 | 786637 | 1250640 | NOT RUN (binary probe) |
| 1920 | binary | 9751218 | 847569 | 1340018 | NOT RUN (binary probe) |
| 1984 | binary | 10000013 required prefix | — | 1374852 | NOT RUN (binary probe) |
| 1952 | binary | 9924981 | 862797 | 1362352 | NOT RUN (binary probe) |
| 1968 | binary | 10000004 required prefix | — | 1372339 | NOT RUN (binary probe) |
| 1960 | binary | 9968474 | 866609 | 1367946 | NOT RUN (binary probe) |
| 1964 | binary | 9990120 | 868503 | 1370728 | NOT RUN (binary probe) |
| 1966 | binary | 10000036 required prefix | — | 1372028 | NOT RUN (binary probe) |
| 1965 | binary | 9995631 | 868989 | 1371437 | CAP |

Latest measured fitting ladder n1965 W9,995,631 C868,989 E1,371,437; n1966 required prefix10,000,036. Measured bracket, no global maximum. Actual completed scale n32. Exact wrong-control prices in JSONL streams.
