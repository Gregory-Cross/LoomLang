2026-12-21T22:46:35.624091378Z
# Card 0158: predictions frozen before executing the comparison

SOURCE (fixed, provisional): phase and quote rules at the named LoomLang commit; not an installed tool qualification. Assume valid invocation, ordinary successful source I/O and report writes, and no host fault.

INFERENCE (predicted): in body order x, empty, pair and nested, source bytes should be 14, 20, 23, 39. Write w=max(1, bit width of input), d=decimal width. Fuel is 2, 2, 6+2w, 15+2w. Graph lengths are 63+d, 60, 108+d, and 153+d+42[input≠0]. The last graph keeps five field positions but shares the two inner tuples and merges literal zero with an equal input. The quote still counts each reached occurrence.

INFERENCE (predicted): over 1024 labelled runs expect 512 source-limit errors, 256 fuel stops, 128 value-limit errors and 128 returned graphs. Equality is accepted at the first two limits and suffices to fund payment; a downstream stage may still fail. A source fault binds neither complete length nor digest and does not enter execution. An attempted unpaid entry does start execution. A value-limit error retains the completed debit and cannot publish a graph fragment.

INFERENCE (predicted): 2304 labelled forward adjacent edges (768 per axis). No adjacent equal numeric allowances within one subject and axis: all 48 thresholds exceed 1; equal values across subjects or axes do not merge labels. Remove only the corresponding input allowance field from each edge projection. Expect projected differences on 512 source, 768 fuel and 64 value edges (1344 total). Fuel-limit changes can make remaining decrease when more work actually completes; it can also expose a downstream value failure. Expect minimal masks source→fuel, source→value and fuel→value, all with the shortest body x and input 0. Passing a previously failed check does not promise an overall success.

INFERENCE (predicted): eight isolated bad model rules must be caught: early graph check, early fuel-before-source, strict instead of inclusive source/fuel/value ceilings, failed-payment debit, erased post-evaluation accounting, and partial graph on report failure. No unavailable solver, native or OS control is required by this phase model.
