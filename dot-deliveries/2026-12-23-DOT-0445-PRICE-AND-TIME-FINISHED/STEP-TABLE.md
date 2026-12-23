# Does physical time grow faster than price?
SOURCE: row names/prices from E3-b26–51. INFERENCE: yes denotes an exhibited unpriced size-dependent mechanism or lower bound, not a proof of wall-time exponent. No denotes the specified core action is bounded by the price (not all event overhead). Common to all rows: context/frames, allocation, records and host IO can add time; decimal conversion and expanded final projection excluded from this study. Times are process medians, not isolated instruction costs.

| E3 row | faster in core action? | Source reason |
|---|---|---|
| add.natural | No, digit work | program.ml5418–5421,5527–5600: bounded scans size and produce digits, width-proportional work quote. Decimal conversion aside; actual medians 3.706→11.234ms over 128→1024 bits, W686→5178. |
| add.wrong-kind | No | E3-b27–28 header/contributions and retain none; W covers widths, no payload operation. 3.109→5.435ms, W133→1029. |
| sub.natural | No, digit work | same scan paths, truncated subtraction still pays both widths, reservation, sizing. 3.744→11.367ms. |
| sub.wrong-kind | No | same wrong-kind checks and retain. 3.217→4.772ms. |
| compare.same-width | No for scan; yes tag-table overhead | E3-b34–36 covers 2m reads; actual first difference may stop early. program.ml4397–4403/5222–5224 copies tags, not charged in quote; 4.158→12.897ms, W559→4155. |
| compare.different-width | No for decision; yes tag copy | header decision no digit scan, formation of order case still copies tag table; 3.365→4.373ms, W235→1591. |
| compare.wrong-kind | No | wrong-kind route no order formation; 3.232→4.693ms. |
| arguments.order | Yes | structural; program.ml6637–6647 writes pending frames plus completed list, can be quadratic total. |
| call.ordinary | Yes | W1 covers paid call itself, not number of parameters/failed heads. program.ml6365–6389,6522–6622. Flat vs nested 32→256 strongly different bytes and median. |
| top.entry | No for unary entry | E3-b50; paid unary bind fixed-size holder, but admission/context precede payment. |
| local | Yes | program.ml5951–5952,5027–5044 older binder/owner scans Θ(depth) vs W1. Width-only W2 total, 2.787→4.558ms. |
| literal | No on exact resolved index alone | program.ml5980 reads literal; catalogue/admission and store lookup not fixed-cost in arbitrary dictionaries. |
| tuple.form | Yes | staging j slots covered, pending completed-evidence prefixes serialized repeatedly (6655–6678). Flat arity shows near quadratic bytes beyond quote. |
| case.form | No on slot | E3-b32 one slot; context overhead still possible. 2.990→4.539ms. |
| choice.admission | Yes | pre-entry unpriced, program.ml2466–2542 visits offered/literal paths, 100k cap. |
| choice.analysis | Yes | structural zero price, Branch_map.find (198–202) linear branch scan; 4 old analysis docs failed reader, no valid new timing. |
| get.inside | Yes | program.ml3334–3335,5799–5833: index paid logarithmically but list slot traversal linear. Prior get-first/last single-observation noisy, not repeated here. |
| get.outside | No | funded width/position check no slot read; 2.889→3.547ms W11→14. |
| get.wrong-kind | No | no position test, retain none; W6 all, ~3ms. |
| length.tuple | No | header arity O(1), construct paid width; 2.790→3.423ms W9→12. |
| length.wrong-kind | No | header and retained none; W9→12, ~3ms. |
| let | Yes | structural scope/owners; expensive repeated frames, nested let growth actual (THIRD-CAUSE); program.ml5980–6012. |
| rule matching/unmatched | Yes | first matching head serial scan, failed heads retained, program.ml6522–6622; W3 or W4 all sizes, 8→64 heads bytes10,198→29,620/11,734→31,160. |
| return, cut, propagation, cleanup | Yes | structural end and ordered release; program.ml4144–4186 retires cursors, projection separately excluded. |
| Quote/hold/commit/refuse | Yes | checking pair and copying balances/pending evidence not fully captured by constant W; no debit at refusal (E3-b53–61; program.ml4783–4934). Nat balance arithmetic width matters even without decimal. |

Rows outside admitted E3 (positive counted loop, earlier guards, E4 seven) not measured. E3-b uses 18 charged pairs and structural/pre-entry classes; table subdivides matched case/call and boundaries. Logical work distinct from host time.
