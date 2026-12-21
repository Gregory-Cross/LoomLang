# Predictions locked before replay

Recorded UTC: 2026-12-21T22:39:24.179449154Z

**INFERENCE** (unrun source-derived predictions). All 176 invocation entry spellings satisfy WORD; all rendered sources tokenize and parse. The nine base contexts plus the two nested contexts should admit, in order, 8, 9, 1, 1, 3, 4, 1, 2, 9, 1, 3 (42 total). Global/binder/body/entry refusals should count 7/15/98/14. The appended global x should be collected, then refuse the original binder at definition 0; an x binder on late is otherwise independent of the x binder on main. Appended f/main should refuse as duplicates, while f[x] and main[x] at main's body should resolve to call indices 1 and 0; the latter is not executed.

**INFERENCE** For a rejected body word the matched tuple wrapper should keep cause and facts, anchor the spelling eight bytes later and prepend child index 1. For a successful body projection it should preserve the ordered inner result and prepend literal 0 in the outer tuple. Def/ADD should stay distinct from def/add; tuple0 should not reserve; row should never be a constructor. A syntactically valid reserved invocation entry will still refuse at entry selection. An x invocation entry should be missing, not local.

**PROPOSED test choices** Case folding; reserved-prefix matching; row-as-tuple; global-as-local; calling a local; unary tuple; and local-as-entry are isolated non-native perturbations of the desk model. Expect every perturbation to alter at least one of the frozen comparison cells. Original fixture bytes are not changed or executed. Exact identity of source/entry bytes is reported separately from an exact occurrence/context match. Opaque deep fixture descriptor rows are not expanded under the 32-node model bound.
