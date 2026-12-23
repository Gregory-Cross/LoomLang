# 0471 independent prediction vs author-reported runs

Frozen prediction report SHA-256: `47f133f96dcdc3e154bb307bffb73788f566ac446fc471d58e5d12fd165eb8a0`. After freezing, consulted only OBSERVED.json (digest/count/class and stderr). I did not change predictions, run the compiler or decode private event records.

| # | Reported actual (public outcome class and stderr) | Comparison |
|---|---|---|
| 1 | exit 0, pre-entry, stderr empty | Match predicted refusal/output and no new diagnostic; numeric exit not predicted. Edition and refusal name not independently visible in supplied summary. |
| 2 | exit 0, pre-entry, stderr empty | Match predicted pre-entry and no new diagnostic; edition not independently visible in supplied summary. |
| 3 | exit 3, partial/resource-stop stream; `loom limit: quote capacity; site=d.r; visit=1`, followed by `m1 child: quote capacity` | Matches limit-path, visit and line-shape prediction. "quote capacity" resolves previously unspecified resource string; child line is separate, and prediction did not forbid unrelated diagnostics. |
| 4 | exit 0, public projection, stderr empty | Matches ordinary completion and no diagnostic for corrected input funded-r1 (author notes initial offer had duplicate value; label reuse corrected). Return value not independently visible in summary. |
| 5 | exit 3, partial/resource-stop stream; `loom limit: record bytes; site=d.r; visit=2`, followed by `m1 child: record bytes` | Matches exact reason, site-role and visit prediction; additional child line was not ruled out. |

Five reported classes and all five newly added diagnostic presence/absence predictions agree; the two concrete resource cases confirm visit 1 and visit 2 respectively. This is a comparison against author-supplied summary, not an independent execution or byte-level raw output audit. Cases 1, 2 and 4's precise payload fields require additional public evidence beyond digest/count/class for verification. Cases 3 and 5's numeric exit code was intentionally left unknown in frozen predictions.

## Observed summary binding
d5677ff3408349587143fd794a5b0d76685268458223da98741ab2fa07ed8de1  q0471/reader/OBSERVED.json
