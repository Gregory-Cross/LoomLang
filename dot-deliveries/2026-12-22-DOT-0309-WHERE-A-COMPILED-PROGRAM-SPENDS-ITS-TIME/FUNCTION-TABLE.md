# SOURCE — supplementary function-level instrumentation (perturbed wall time)

All ten runs completed, all five file runs exactly matched the corresponding reference bytes. Per-function JSON files give all symbols, calls, measured exclusive/inclusive wall ns and self shares. Shares refer only to the instrumented function-time denominator, not uninstrumented CPU. Startup and profile dumping are in whole wall overhead but outside that denominator. The gprof table remains separate.

| Largest program | Sink | Wall ms | Baseline median ms | Overhead | Measured self ms | Hot self shares (instrumented) |
|---|---|---:|---:|---:|---:|---|
| chain-512 | file | 265.433 | 23.820 | 11.14× | 141.293 | append 26.9%, put 24.7%, string 18.7%, integer 3.1%, a1_record 2.8%, amount 2.3% |
| chain-512 | null | 252.697 | 20.397 | 12.39× | 133.706 | append 27.1%, put 25.6%, string 19.1%, integer 3.3%, a1_record 2.7%, amount 2.3% |
| wide-2048 | file | 22.457 | 5.415 | 4.15× | 11.618 | append 29.8%, put 17.5%, a1_bit 16.6%, integer 6.2%, WriteFile 5.2%, string 4.1% |
| wide-2048 | null | 17.498 | 4.976 | 3.52× | 7.694 | append 23.4%, put 23.3%, a1_bit 14.0%, integer 8.3%, m1_nat_decimal 6.1%, string 5.5% |
| live-128 | file | 374.854 | 29.242 | 12.82× | 201.780 | put 27.2%, append 24.7%, string 13.3%, integer 5.3%, loc 4.3%, completed 4.0% |
| live-128 | null | 373.362 | 24.992 | 14.94× | 193.942 | put 27.7%, append 25.8%, string 13.8%, integer 5.7%, completed 4.4%, loc 4.2% |
| equal-128 | file | 378.685 | 28.090 | 13.48× | 201.250 | put 27.4%, append 24.7%, string 13.5%, integer 5.2%, WriteFile 4.2%, completed 4.2% |
| equal-128 | null | 377.359 | 25.550 | 14.77× | 199.414 | put 28.6%, append 25.2%, string 13.4%, loc 6.0%, integer 5.5%, completed 4.0% |
| deep-32 | file | 43.111 | 6.332 | 6.81× | 21.108 | append 26.7%, put 26.2%, string 19.6%, pending_site 6.0%, pending 3.4%, integer 3.3% |
| deep-32 | null | 44.538 | 6.203 | 7.18× | 22.682 | put 28.5%, append 26.5%, string 18.1%, pending_site 6.1%, pending 3.8%, integer 3.0% |
