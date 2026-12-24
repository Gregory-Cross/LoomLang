# Planted faults

A check counts here only since it was seen to fail.

| Check | Fault | Noticed |
|---|---|---|
| `cover.py`, records byte by byte | every sum one too large in the C text's arithmetic | 1 of 2 starts DIFFERENT; the other one ends before any sum (`results/cov-bad.jsonl`) |
| `qcheck.py`, last line and price | price of work one too high | 2 of 2 starts |
| the same | every sum one too large | 1 of 2, as above |
| `twins/check.py`, answers | one in each of the ten twins | 10 of 10 (run by the subagent, NOT RUN again by me) |
| `twins/opcheck.py`, same steps | none planted | so its "same" is only what it says |
