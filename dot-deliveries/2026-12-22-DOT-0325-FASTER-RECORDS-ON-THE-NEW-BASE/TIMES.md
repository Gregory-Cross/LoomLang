# SOURCE — timings on guarded production images

Elapsed native child wall time incl startup/pipe capture; no build/reference comparison time. Each cell shows exact-comparison repeats, median/range milliseconds, max child RSS (includes launch context). All arms interleaved within seven rounds. Both recipes have -O0; project additionally forbids inline/LTO with exact source flags.

| Recipe | Family | Arm | Exact/n | Median ms | min–max ms | Max RSS KiB | Median user ms |
|---|---|---|---:|---:|---:|---:|---:|
| plain-O0 | chain-512 | baseline | 7/7 | 23.250 | 22.083–35.431 | 20248 | 14.828 |
| plain-O0 | chain-512 | clean | 7/7 | 20.050 | 18.962–21.078 | 20248 | 18.228 |
| plain-O0 | chain-512 | literal | 7/7 | 21.312 | 19.957–35.068 | 20248 | 15.555 |
| plain-O0 | chain-512 | macro | 7/7 | 21.229 | 19.822–22.134 | 20248 | 18.429 |
| plain-O0 | chain-512 | clean-literal | 7/7 | 20.017 | 18.470–29.500 | 20248 | 14.031 |
| plain-O0 | chain-512 | clean-macro | 7/7 | 19.160 | 18.457–20.480 | 20248 | 13.636 |
| plain-O0 | wide-2048 | baseline | 7/7 | 5.316 | 5.204–6.095 | 20044 | 3.604 |
| plain-O0 | wide-2048 | clean | 7/7 | 5.418 | 5.278–18.617 | 20044 | 3.552 |
| plain-O0 | wide-2048 | literal | 7/7 | 5.198 | 5.134–6.074 | 20044 | 3.442 |
| plain-O0 | wide-2048 | macro | 7/7 | 5.275 | 5.066–5.640 | 20044 | 3.391 |
| plain-O0 | wide-2048 | clean-literal | 7/7 | 5.495 | 5.231–5.931 | 20044 | 3.689 |
| plain-O0 | wide-2048 | clean-macro | 7/7 | 5.438 | 5.078–8.494 | 20044 | 0.000 |
| plain-O0 | live-64 | baseline | 7/7 | 9.969 | 9.693–11.057 | 20044 | 4.115 |
| plain-O0 | live-64 | clean | 7/7 | 9.982 | 9.130–14.952 | 20044 | 7.230 |
| plain-O0 | live-64 | literal | 7/7 | 10.207 | 9.420–11.432 | 20044 | 7.934 |
| plain-O0 | live-64 | macro | 7/7 | 9.344 | 9.074–9.574 | 20044 | 3.838 |
| plain-O0 | live-64 | clean-literal | 7/7 | 9.020 | 8.415–9.736 | 20044 | 3.595 |
| plain-O0 | live-64 | clean-macro | 7/7 | 9.038 | 8.183–20.779 | 20044 | 6.561 |
| plain-O0 | equal-64 | baseline | 7/7 | 9.870 | 9.149–10.080 | 20044 | 3.901 |
| plain-O0 | equal-64 | clean | 7/7 | 9.540 | 8.957–10.916 | 20044 | 7.262 |
| plain-O0 | equal-64 | literal | 7/7 | 9.422 | 9.018–10.395 | 20044 | 4.216 |
| plain-O0 | equal-64 | macro | 7/7 | 9.160 | 8.700–10.167 | 20044 | 7.303 |
| plain-O0 | equal-64 | clean-literal | 7/7 | 8.688 | 7.741–11.353 | 20044 | 6.496 |
| plain-O0 | equal-64 | clean-macro | 7/7 | 8.694 | 8.235–9.254 | 20044 | 3.469 |
| plain-O0 | deep-32 | baseline | 7/7 | 6.428 | 6.253–6.961 | 20076 | 2.542 |
| plain-O0 | deep-32 | clean | 7/7 | 6.073 | 5.727–6.396 | 20076 | 2.328 |
| plain-O0 | deep-32 | literal | 7/7 | 6.460 | 5.743–7.009 | 20076 | 4.434 |
| plain-O0 | deep-32 | macro | 7/7 | 6.269 | 5.368–7.140 | 20076 | 3.002 |
| plain-O0 | deep-32 | clean-literal | 7/7 | 6.025 | 5.392–6.186 | 20076 | 0.000 |
| plain-O0 | deep-32 | clean-macro | 7/7 | 6.280 | 5.795–6.676 | 20076 | 2.225 |
| project | chain-512 | baseline | 7/7 | 24.619 | 21.571–28.504 | 20092 | 18.685 |
| project | chain-512 | clean | 7/7 | 19.556 | 18.933–22.563 | 20092 | 13.583 |
| project | chain-512 | literal | 7/7 | 21.553 | 20.457–23.317 | 20092 | 19.111 |
| project | chain-512 | macro | 7/7 | 21.650 | 20.319–24.725 | 20092 | 19.008 |
| project | chain-512 | clean-literal | 7/7 | 18.766 | 17.381–19.817 | 20092 | 14.518 |
| project | chain-512 | clean-macro | 7/7 | 18.494 | 16.501–19.494 | 20092 | 14.504 |
| project | wide-2048 | baseline | 7/7 | 5.617 | 5.009–6.868 | 20092 | 0.000 |
| project | wide-2048 | clean | 7/7 | 5.443 | 5.000–6.704 | 20092 | 3.708 |
| project | wide-2048 | literal | 7/7 | 5.460 | 4.922–6.655 | 20092 | 3.568 |
| project | wide-2048 | macro | 7/7 | 5.314 | 4.930–7.952 | 20092 | 3.494 |
| project | wide-2048 | clean-literal | 7/7 | 5.144 | 4.868–5.476 | 20092 | 3.438 |
| project | wide-2048 | clean-macro | 7/7 | 5.314 | 4.655–6.501 | 20092 | 3.643 |
| project | live-64 | baseline | 7/7 | 10.267 | 9.180–10.762 | 20092 | 7.836 |
| project | live-64 | clean | 7/7 | 9.221 | 8.617–9.815 | 20092 | 4.075 |
| project | live-64 | literal | 7/7 | 9.628 | 8.746–9.927 | 20092 | 3.780 |
| project | live-64 | macro | 7/7 | 9.406 | 8.748–11.145 | 20092 | 7.993 |
| project | live-64 | clean-literal | 7/7 | 8.780 | 8.425–9.852 | 20092 | 6.971 |
| project | live-64 | clean-macro | 7/7 | 9.176 | 8.047–12.421 | 20092 | 7.123 |
| project | equal-64 | baseline | 7/7 | 9.868 | 9.384–10.086 | 20092 | 7.965 |
| project | equal-64 | clean | 7/7 | 9.664 | 8.952–14.554 | 20092 | 4.062 |
| project | equal-64 | literal | 7/7 | 9.319 | 8.809–10.385 | 20092 | 3.825 |
| project | equal-64 | macro | 7/7 | 9.293 | 8.936–12.028 | 20092 | 3.880 |
| project | equal-64 | clean-literal | 7/7 | 8.465 | 7.869–9.089 | 20092 | 3.509 |
| project | equal-64 | clean-macro | 7/7 | 8.626 | 8.073–9.883 | 20092 | 3.602 |
| project | deep-32 | baseline | 7/7 | 6.606 | 6.352–8.103 | 20092 | 4.758 |
| project | deep-32 | clean | 7/7 | 6.531 | 5.849–9.464 | 20092 | 4.644 |
| project | deep-32 | literal | 7/7 | 6.312 | 6.082–7.030 | 20092 | 2.466 |
| project | deep-32 | macro | 7/7 | 6.314 | 6.182–9.265 | 20092 | 2.368 |
| project | deep-32 | clean-literal | 7/7 | 5.821 | 5.676–5.941 | 20092 | 4.004 |
| project | deep-32 | clean-macro | 7/7 | 5.885 | 5.725–11.908 | 20092 | 4.080 |

Size-only prior 128 cases (not run):
- plain-O0 live-128: {'root': 6368} — root frame reaches stack probe boundary
- plain-O0 equal-128: {'root': 6368} — root frame reaches stack probe boundary
- project live-128: {'root': 6368} — root frame reaches stack probe boundary
- project equal-128: {'root': 6368} — root frame reaches stack probe boundary

## Paired baseline vs preferred combined macro (percentage reduction, positive faster)

| Recipe | Family | Median paired % | Min–max paired % | Ratio of median reduction % |
|---|---|---:|---:|---:|
| plain-O0 | chain-512 | 20.6 | 12.5–42.2 | 17.6 |
| plain-O0 | wide-2048 | -2.9 | -39.4–9.0 | -2.3 |
| plain-O0 | live-64 | 13.9 | -108.5–17.2 | 9.3 |
| plain-O0 | equal-64 | 10.6 | 5.0–17.7 | 11.9 |
| plain-O0 | deep-32 | 1.9 | -3.2–16.7 | 2.3 |
| project | chain-512 | 29.3 | 9.6–40.1 | 24.9 |
| project | wide-2048 | 2.8 | -6.1–17.1 | 5.4 |
| project | live-64 | 9.2 | -35.3–25.2 | 10.6 |
| project | equal-64 | 13.0 | -3.8–19.5 | 12.6 |
| project | deep-32 | 9.6 | -80.3–27.4 | 10.9 |
