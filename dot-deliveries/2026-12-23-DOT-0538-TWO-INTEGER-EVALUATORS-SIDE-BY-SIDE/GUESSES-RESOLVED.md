# Frozen 0534 guesses versus author source
SOURCE locations below are patched `reference/ocaml/src/program.ml` from the independently matched exact reference postimages, except Core and JSON where noted. This is an inspection of the evaluator implementation, not proof of the rule. See CORRECTED-PAGE.md for proposed text. No modifications of the frozen 0534 model.

| Guess | Author choice and evidence | Assessment |
|---|---|---|
| 1: signed input and width | `binary_natural` 976+, pool decode 1032–1037 wraps magnitude with Core.negate; core.ml 63–69 eliminates negative zero. Stage `form` 6691–6698 uses highest-first magnitude digits and `fresh_name`. | same; negative JSON numeric token refusal inherited; don't ban minus in string |
| 2: undefined pooled reference | `builtins_of` 399; `builtin` 4669–4681 consults admitted content index by case header and empty tuple slot, otherwise constructs reserved constant. | same conditional; author uses index, root reach matters |
| 3: wrong-kind members | `Integers.undefined_or_wrong` 4128–4134 plus `Integers.wrong` 4255–4257; exactly common plus contributions. | same |
| 4: advertised S | `Integers.plan` 4212–4223, interval max(5,a−b+4)..a+4, includes unattained 7. | same |
| 5: negative funded pass and range | `Integers.pass` 4079–4125, subtract sweep conditional on quotient digit in each round; complement always. Header-only row `Idivmod` 4205 onward; permit bit read only after Core.hold_work. | same intention, distinguish actual multi-round sweep from aggregate displayed ranges |
| 6: short and undefined | `Idivmod` 4189–4204; `form` and `Integers.Division` 6691–6728 create 3 fresh values. `Undefined` and `Nothing` 6733–6734 use constant. | same |
| 7: order and binary | `Icompare` 4239–4249 flips ordinal for two negatives; `B8.compare_bits` 3689–3705 gives zero-based first_difference or null. `form` 6698 highest-first. | same |
| 8: unreached primitives | `run_integer` 6610+, `unreached` fields in refuse and hold before Commit; `prepare_stop` before Stage. | same for inspected integer event; inherited before-quote shape |
| 9: old wrong kinds and analysis | `stored_number` 3329, `header_json` 3334 negative no width; integer operation operand headers from seen, old operations use inherited B8 contribution; projection `payload_access` 7726. | source agrees; extra actual wrong-kind controls separate |
| 10: parser and descriptor | PROGRAM-INPUT.md reference-scope postimage retains unsigned grammar, rule dispatch admits profile trial-integers. PAGE excludes descriptor digest. | malformed exact diagnostics and inheritance still not independent of referenced decoder |
| 11: Euclidean division | `Integers.plan` 4205–4237 and `pass` 4079–4125 produce corrected quotient/remainder for negative dividend. | same law; execution test finite |
| 12: examples | page examples specify selected outcomes only. | same; source not independent acceptance |
