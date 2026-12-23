# SOURCE — gprof overhead and sampling adequacy

| Largest program | Sink | Runs | Normal median ms | Profile median ms | Wall overhead ratio | Sample seconds | Highest sampled symbols (self) |
|---|---|---:|---:|---:|---:|---:|---|
| chain-512 | file | 10 | 23.820 | 43.609 | 1.83× | 0.04 | append 50%, string 50% |
| chain-512 | null | 10 | 20.397 | 42.097 | 2.06× | 0.07 | put 29%, string 29%, append 14%, integer 14%, _init 14% |
| wide-2048 | file | 10 | 5.415 | 7.013 | 1.30× | 0.00 | NONE — no sampled time |
| wide-2048 | null | 10 | 4.976 | 6.087 | 1.22× | 0.00 | NONE — no sampled time |
| live-128 | file | 7 | 29.242 | 61.177 | 2.09× | 0.10 | append 30%, _init 30%, put 10%, string 10%, a1_full 10%, contributions 10% |
| live-128 | null | 10 | 24.992 | 57.569 | 2.30× | 0.10 | append 30%, a1_full 30%, integer 10%, loc 10%, pending_site 10%, WriteFile 10% |
| equal-128 | file | 10 | 28.090 | 57.049 | 2.03× | 0.06 | supplier 33%, append 17%, put 17%, integer 17%, string 17% |
| equal-128 | null | 8 | 25.550 | 56.202 | 2.20× | 0.10 | integer 20%, WriteFile 20%, _init 20%, append 10%, string 10%, paid 10%, a1_full 10% |
| deep-32 | file | 10 | 6.332 | 10.021 | 1.58× | 0.00 | NONE — no sampled time |
| deep-32 | null | 10 | 6.203 | 9.189 | 1.48× | 0.00 | NONE — no sampled time |
