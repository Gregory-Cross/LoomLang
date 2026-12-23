# SOURCE — instrumented combined patch function wall shares

Supplementary instrumentation (prior 0309 exact hooks), timing perturbation is not normal runtime. Self percentages use summed measured exclusive function time, not elapsed wall time. Inclusive fragment/context/pending times overlap other functions and must not be added to the self shares.

| Case | Healthy | Top functions (self share) | Fragment/context/pending inclusive ms |
|---|---|---|---|
| chain-512 | True | append 26.1%, put 17.2%, string 14.3%, integer 4.4%, a1_record 3.8% | context 47.256, fragments 28.493, pending 3.518 |
| deep-32 | True | append 27.3%, string 16.3%, put 15.9%, pending_site 9.0%, pending 5.4% | pending 14.208, context 2.666, fragments 2.987 |
| equal-128 | True | append 28.7%, put 14.0%, string 12.0%, integer 7.6%, completed 5.9% | context 5.869, fragments 5.095, pending 228.126 |
| live-128 | True | append 29.0%, put 13.5%, string 11.6%, integer 8.1%, completed 5.9% | context 5.568, fragments 5.144, pending 234.632 |
| wide-2048 | True | append 23.7%, a1_bit 14.6%, integer 9.4%, ref 8.6%, put 8.3% | context 0.082, fragments 1.557, pending 0.025 |
