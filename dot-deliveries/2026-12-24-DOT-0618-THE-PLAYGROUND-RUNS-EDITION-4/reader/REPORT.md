# Visitor reader — PASS WITH NITS (Node fallback only)

I read the provided VISITOR.md and its five static files as needed; the packet checksum verified all six named files. The actual Chromium executable is unavailable as reported by the coordinator. Actual browser launch, rendering, button clicks, keyboard navigation and visual/accessibility checks are NOT RUN. No deployment or installation attempted.

I froze a page-content-based forecast in EXPECTED.md (SHA-256 `366165ce6729512dc65326eae8936458a86beade995292c5f17b5988f46381b3`) and a separate source-derived exact work forecast in PAGE-FORECAST.md (SHA-256 `fd204cc912ada1a80fec178bc3a4c8ca444e86178569681cd3b2ae0ec25042ea`) before executing. The visitor fallback uses the same public entry points as the page: readStart, admit ordinary, next until terminal and show. It edits exclusively the single specified number using string replacement, as one would with the JSON text editor. The edition and paid totals use the same formatting logic as app.js, not an actual DOM. No raw internal records exported.

Node v24.24.0. First invocation with a 1 GiB virtual address limit exited 133 before executing due to V8 CodeRange reservation; retry used 4 GiB virtual-address limit, 256 MiB JS max-old-space, 15s timeout, at most 100 engine steps per run, core dump disabled; exit 0. All four forecast comparisons matched.

| Example and input | Computed result | Static page edition text | Total W,C paid | W,C left | Last step W,C |
|---|---|---|---|---|---|
| 2: 5+2 | 7 | Edition 3 (a3a-pair) | 36,3 | 4,2 | 33,3 |
| 2: 6+2 | 8 | Edition 3 (a3a-pair) | 36,4 | 4,1 | 33,4 |
| 18: 17/5 | ⟨3,2⟩ | Edition 4 (a4-pair) | 98,7 | 202,33 | 95,7 |
| 18: 23/5 | ⟨4,3⟩ | Edition 4 (a4-pair) | 98,8 | 202,32 | 95,8 |

All four runs have four paid steps: program entry, two reads, arithmetic. The surprising pedagogical point is that an edited result can consume more construction, even when work is unchanged. The initial grant and final remaining allowance are not the price of the arithmetic step alone; the three other work units are entry and operand reads. Source-derived numerical price forecasts check internal consistency of these static files, not independent specification correctness.

Nits from static inspection: VISITOR.md doesn't specify which number to change for example 2; "five" is a key referenced by the admission, so the novice must edit its number rather than rename the key. The example text explains the construction debit for addition but not its exact 33-work formula (the page's per-step display has component prices). On E4 the visitor text says "work pays for digit steps" but gives neither the 95-work tariff nor its width dependence; a reader might not anticipate that 17→23 leaves work unchanged. The app intentionally switches edited examples to "Your own document."; the original mathematical explanation is thereby lost, although the edition indicator remains. The guide says this is not a canonical record emitter; that boundary is appropriate. I cannot testify that colors, layout, text rendering or controls are actually usable in a real browser.

Reproduce: `(ulimit -c 0; ulimit -v 4194304; timeout 15s node --max-old-space-size=256 q0618/reader/visitor.cjs)`.
