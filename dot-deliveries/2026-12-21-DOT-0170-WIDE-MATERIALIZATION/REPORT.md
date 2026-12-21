# SEALED — Both actual-operand rows checked at the 32-bit boundary

**INFERENCE (bounded author evidence).** The exact-funded descriptor paid **4,295,360,517**, called back once, and added one canonical value for the fully materialized product 2^131072. The one-less descriptor kept its debit at zero and never called back. Both had one distinct argument node before quotation. All 240 selector comparisons and both unchanged controls reconciled; six altered models were rejected. No native execution or performance claim.

## What the pinned source establishes

**SOURCE.** The eight files in [INPUT_BINDINGS.json](INPUT_BINDINGS.json) were inspected as text at LoomLang commit `0f6015e48b41d4b4fd397a8b2576f6c147934bb1`. Exact [fixture lines 71–72](https://github.com/Gregory-Cross/LoomLang/blob/0f6015e48b41d4b4fd397a8b2576f6c147934bb1/compiler/fixtures/meter/cases.jsonl#L71-L72) each request a single `mul,2^65536,2^65536`; the first funds it exactly, the second one less. There is no fault flag or shorter funding prefix on either. The nearby logical-width rows are different: `meter_probe.ml:69–71` passes measured widths to `natural_bits` with a no-op construction. Neither logical-width fixture is included here.

| SOURCE | Boundary used |
|---|---|
| `compiler/src/meter_probe.ml:32–41,45–57,75–101` | `2^` uses exponent halving, squaring, and doubling when odd. Each operand is offered to the fresh store during preparation. The store count and starting balance are then sampled, quotation must not change them, and the callback observes the committed balance **before** it multiplies and interns the result. The two preparation operands are identical, so the model does not need to specify OCaml's order between those bindings. |
| `compiler/METER.md:7–26,28–40`; `compiler/src/meter.ml:32–45,64–97,121–148`; `meter.mli:32–44` | The provisional multiplication row uses two operand parts, a result bound, zero temporary parts, and the product of operand widths as work. Width measures the two obtained values separately even if their node is shared. A shortfall latches the original invoice, step and zero failed-operation debit; no callback is run. A successful reservation commits before constructing. |
| `compiler/src/natural.ml:1–27,31–38,82–93,133–166,168–195` | Normalized little-endian base-2^30 digits. Source multiplication normalizes its result, width uses the top occupied limb, and decimal divides by 10^9 and prints the first group without padding, later groups with nine digits. The source's explicit 63-bit host-integer premise is not replaced by the fixture's name. |
| `compiler/src/value.ml:23–39,50–69,88–114` | The local number header is `N` plus canonical decimal and LF. Fingerprint, candidate ID and content are separate; an equal fingerprint is not enough to conclude equality. The store starts with none and increments its node count only when it inserts a new content. |
| `compiler/meter_oracle.py:14–42,67–100,110–166`; `compiler/src/meter_probe.ml:103–127` | The test-side reader selects the same production price components by name and may regenerate requests using those components. The raw meter answer contains quote, effective bill and location, failure debit, accounting, callback count and balance, and insertion delta; it does **not** serialize numerical result contents or local headers. |

The reviewed prices are provisional, not adopted (`METER.md:3`, `meter.ml:32–33`).

## Exact arithmetic and store witness

**INFERENCE.** Let B=2^30 and x=y=2^65536. Since 65536=30·2184+16, each nonzero input has precisely one occupied digit, 65,536 at little-endian index 2,184. In the independently computed schoolbook columns, the product contributes only 65,536²=2^32 at index 4,368. That carries 4 into index 4,369 and leaves zero at 4,368; 131072=30·4369+2. The quotient-and-remainder argument specifies the expected support independently of both ordinary integer multiplication and the column loop. Computing the actual maintained array has a bounded demonstration here, not a native-capacity conclusion.

| INFERENCE, measured desk artifact | Either operand | Product |
|---|---:|---:|
| Bit width | 65,537 | 131,073 |
| Normalized limbs; first / last pair | 2,185; `[0,0]` / `[0,65536]` | 4,370; `[0,0]` / `[0,4]` |
| Decimal bytes; base-10^9 groups | 19,729; 2,193 | 39,457; 4,385 |
| First three groups (high to low) | `2 003529930 406846464` | `4 014132182 036063039` |
| Last three groups (high to low) | `072339445 587895905 719156736` | `261850665 812318570 934173696` |
| Local header bytes | 19,731 | 39,459 |
| Decimal SHA-256 | `64829919027d6b545f931768c171c25c3022620a646a692116639aecb45f0ba8` | `001b2e9029b8c8ebd435e5a5a7d6fa320d213c8d7db479754324dd13752121e9` |
| Local header SHA-256 | `9d1fb43781a814292fedf3839f57c7f72115c16317c2081591820c4878fad480` | `0c1784609bf2db75941703e212f439cfd6cd539c007f9bc077da59618236823e` |

**INFERENCE, independently checked.** Both prepared integers were computed by the squaring/doubling recurrence and compared to the mathematical power. The distinct operand pair's product was verified with ordinary integer multiplication and all **4,774,225** base-2^30 column pairs. Decimal bytes agreed between repeated binary-limb long divisions by 10^9 and Horner conversion into decimal chunks; the separate packet audit obtained the digests by whole-integer divisions into small chunks. Only small integers were individually formatted as decimal. Sliced decimal groups reconstruct each actual integer. The counts and the forward versus inverse checks are in [PRODUCTS.json](PRODUCTS.json), without saving either long decimal.

**INFERENCE.** Width is exponent plus one here. The invoice is therefore
`(65,537+65,537, 65,537+65,537, 0, 65,537×65,537)` =
`(131,074, 131,074, 0, 4,295,098,369)`.
The total is **4,295,360,517**, and below-exact is **4,295,360,516**. Both the work component and full total exceed 2^32. The reserved product width is one greater than the actual product width; the saved charge is not recomputed after the callback.

**INFERENCE, internal model.** Starting count 1 contains none. The first identical argument offer inserts node 1, and the second offers candidate 2 but returns node 1 by equal normalized content. The reused candidate does not consume an ID. The argument/product model fingerprints are 482,999,282 and 256,434,902, obtained by the pinned local-byte recurrence; the equal-argument decision also checks exact limbs. The product content differs (different normalized width and support); after a paid callback it takes node 2. The stop keeps count 2 and has no product result or new node, despite the separate mathematical reference available to validate a paid run. Paid callback comparison uses the verified arithmetic only for this exact operand pair, and each paid subject projection materializes the integer product before its own store decision.

| Descriptor | Budget | Used / remaining | Status and effective step | Callbacks | Nodes before / after |
|---|---:|---|---|---:|---|
| exact | 4,295,360,517 | 4,295,360,517 / 0 | paid at 0; callback sees this balance | 1 | 2 / 3 |
| one-less | 4,295,360,516 | 0 / 4,295,360,516 | fuel.insufficient at 0; same quoted invoice; failed debit 0 | 0 | 2 / 2 |

## Forty selectors, two descriptors, three paths

**INFERENCE.** Each of the four columns of each source row was independently changed to One if Zero, otherwise Zero. Only the multiplication row is selected in this two-fixture panel. Its A and R changes each subtract 131,074; W subtracts 4,295,098,369; T adds one. The experimental comparisons used the frozen documented price against the changed subject at original funding (**fixed**), the changed reader's quote and funding against the changed subject (**joint**), and that same changed expectation against the original subject (**reader-only**).

| Active change | Altered total | Fixed subject exact / one-less | Joint subject exact / one-less | Reader-only subject exact / one-less |
|---|---:|---|---|---|
| A to Zero | 4,295,229,443 | paid / paid | paid / stop | stop / stop |
| R to Zero | 4,295,229,443 | paid / paid | paid / stop | stop / stop |
| T to One | 4,295,360,518 | stop / stop | paid / stop | paid / paid |
| W to Zero | 262,148 | paid / paid | paid / stop | stop / stop |
| Other nine rows | 4,295,360,517 | paid / stop | paid / stop | paid / stop |

**INFERENCE, checked counts.** All **240** cells have exact requested and effective invoice, budget, status, callbacks, balance, nodes and construction-or-stop evidence in the packet. Of these, 216 are unchanged by their selector and 24 reach an altered row. Fixed and reader-only each detect eight disagreements. Joint detects none: eight changed-invoice observations compare equal because the test-side reader and subject agree on the same replacement. This is false agreement as evidence for the **documented** price, not false agreement about the paid trace under the altered price. Joint paid/stop status stays the same for both funding modes despite changed invoices; fixed and reader-only each flip one of the two statuses on each of the four mutations. Subject paid counts were 42 fixed, 40 joint and 38 reader-only (**120** total); the unchanged controls add one paid and one stop.

## Mutation witnesses and scope

**INFERENCE, checked.** All six changed models have distinguishing evidence. Truncating the resulting integer to 32 bits produces zero. It still adds one new node in this fresh store; the ordinary probe projection does not detect that change. Dropping a decimal group likewise changes the checked header bytes but not the raw projection. Exponent-as-width disagrees with the invoice; quote-without-product changes actual store delta and loses the evidence object; duplicating the argument alters node identities and preparation count; an unpaid callback violates retained-shortfall and no-insertion obligations. A quote alone cannot verify materialization. No legacy response file was used.

**SOURCE (new desk execution record).** [RUN_LOG.txt](RUN_LOG.txt) records the UTC freeze/run/replay context and actual commands. The primary packet reproduced byte-for-byte. The separate export-only audit reconstructs the materialized integers, digest pairs, every budget/payment path and the six negative witnesses without importing the primary checker. The model remained under 262,144 bits per number, 80,000 digits per decimal, 6,000,000 limb pairs per distinct product and a 1 GiB process limit. No cap reached. No logical-width fixture executed, no host limits changed, and no native probe, compiler, performance experiment or price adoption is claimed.

**PROPOSED.** If a later reviewer needs evidence of the product's actual content from a native run, add an independently justified bounded content/header observation after the callback, alongside the existing payment and insertion-count checks. Freeze one exact-funding case and the one-less no-callback control; keep the expected invoice independent of the subject table.
