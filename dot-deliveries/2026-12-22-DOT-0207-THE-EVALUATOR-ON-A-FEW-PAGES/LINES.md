# Size accounting
SOURCE: files in this delivery; count each physical line (including comments
and blanks) and report wrapped mathematical lines so long paragraphs cannot
hide length. Method: Python splitlines, textwrap.wrap width 96 with no forced
word splitting; AST FunctionDef lineno/end_lineno includes nested functions.

| Rule group | Frozen physical | Corrected physical | Corrected wrapped lines | Copy corrected definition spans and lines |
|---|---:|---:|---:|---|
| Start/state rules 1–7 | 7 | 7 | 39 | __init__ 33–41 (9), _seed 42–74 (33), name/value/form 75–82 (8), pre_entry 239–242 (4) |
| Result/pending and common quote, record rules 8–12 | 5 | 5 | 35 | hook 83–84 (2), publish_stop 85–92 (8), Q 93–153 (61), E 216–223 (8), arith_access 236–237 (2) |
| Entry 13 | 1 | 1 | 2 | 154–158 (5) |
| Literal/local 14 | 1 | 1 | 3 | 159–162 (4) |
| Arguments/call 15 | 1 | 1 | 7 | 163–180 (18) |
| Let 16 | 1 | 1 | 3 | 181–188 (8) |
| Tuple 17 | 1 | 1 | 3 | 189–191 (3) |
| Get 18 | 1 | 1 | 4 | 192–201 (10) |
| Length 19 | 1 | 1 | 2 | 202–205 (4) |
| Add 20 | 1 | 1 | 5 | 206–209 (4) |
| Sub 21 | 1 | 1 | 3 | 210–213 (4) |
| Wrong kind 22 | 1 | 1 | 2 | 214–215 (2) |
| Projection and byte convention 23–24 | 2 | 2 | 10 | run 224–235 (12), canonical 248–249 (2) |
| Whole files, including headings, limits and helpers | 34 | 34 | 134 | 248 frozen / 249 corrected physical lines |

The 1,586 words of corrected definition at 96 columns are 134 print lines,
roughly 3–4 pages of solid text at 40–45 lines/page, not counting proofs or
worked examples. This is an estimate, not measured PDF pagination. Long
math lines are not evidence of simplicity. The big gain is one common
phased Q (61 implementation lines) and one pending-result convention,
instead of copying both into every operation. The concrete code above
contains naming, rendering and map allocation; it is longer than the
semantic text even without I/O.

## Next stages (PROPOSED estimates, not a tariff or schedule)
Estimate additional wrapped definition lines and Python lines from the
small core and source requirements, as ranges. Shared infrastructure
might reduce them; exact E3 byte and diagnostic encoding could increase them
substantially.

| Piece | Math lines | Code lines | Why |
|---|---:|---:|---|
| Choice declarations, root/path admission, case formation | 20–35 | 35–70 | Existing Val variant, add resolved descriptor checks, path multiplicity and full tag/payload formation, E3 13,27,49,104–108 |
| Case selection | 12–22 | 25–50 | Subject origin, selected arm binder, outside-none structural return, explicit else, selection records; E3 65–67 |
| Compare | 8–14 | 15–25 | Same width scans vs different-width header, formed order case, wrong kind; E3 30–32,49 |
| Ordered guard-free rule selection | 18–35 | 35–75 | Pattern match by whole head, discard tentative bindings, unmatched payload, paid transfer, E3 69 |
| Supplied guard and result-check decisions | 25–50 | 45–95 | Independent check allowance, rejection/outcome and only on returned body; PI 154–166, RESULT 3–17, OUTCOME 61–65; not in E3 descriptor |
| Self calls and tail replacement records | 10–20 | 25–50 | Logical recursion already defined and paid; explicit newest incoming call and creator, transfer/activation/holder/ticket handling rather than a second event; E3 71 |
| Additional total | 93–176 | 180–365 | No physical runtime, general proof, parser, actual source binding pipeline or byte conformance included |

A full document reader and concrete E3 private-record/probe serialization
would be separate, likely larger than the semantics. Better to bind
those as numbered codecs/checks rather than count them as new evaluation rules.
