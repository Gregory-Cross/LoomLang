# Gate inventory (SOURCE runtime; INFERENCE mapping to 0473)
The compiled E3/A2/A3 conditional path is the target; legacy #else paths not certified. Image shape is distinct from offer/catalogue/host checks; a checked image can legitimately refuse an offer.

|Runtime condition (file:lines)|0473 checker counterpart / gap|
|---|---|
|a1_runtime.c:1751-53 nonnull image/nodes/subject/profile/definition/binder, count 2..8000001, nonzero capacity|Text mandatory image, Tree.check_image identity, capacity nonzero; count upper absent|
|1755-56 every row occurrence, site, definition nonnull|Tree.row and entry exact names|
|1757-59 entry shape/op/parent/position/left/right/literal/name|Tree.check_image entry row|
|1762-65 choice_faults report-only op range/literal|outside scope, image choice_faults==0 enforced|
|1768-78 opcode LOCAL..RULES, compare edition, left/right zero, arity/args pairing, call callee/formal/nonzero arity; literal iff LITERAL|Tree.row/visit, image edition==3; analysis profile gap|
|1780-84 child nonzero earlier index parent/position; last child previous row|Tree.row/recursive visit|
|1787-97 legacy non-A2 binary/call|not certified|
|1800-05 root zero position; next row cannot have same definition; child parent later within count|Tree.visit and roots; contiguous root-end next-row check absent|
|1806-13 same definition, reciprocal parent arg slot|Tree.visit|
|1820-27 literal count ignoring copies, written nonnull/count, edition2..3, each written index valid literal|Tree.check_image exact written/copy/table|
|1830 edition3, choices nonnull built-in count, report pointer vs faults|Tree.check_image + Tree constructor; report only excluded|
|1831 subject storage/count paired|Tree.check_image table identity/count|
|1832-37 valid_tag/rules/analysis; ruled entries ordered exact count|Tree.visit/rules/check_image; details below|
|1734-46 copies forbidden with choice_faults, first map self/earlier, op/arity/site/literal/callee/tag/head and arm label/number agree|Tree.check_image first map and site correspondence; repeated RULES excluded by roots; binder/dest free but Body verifies|
|a1_case.h:52-58 noncase tags zero except analysis/rules; CASE choice index and alternative valid|Tree.row/visit; bounds check from declared counts|
|a1_analysis.h:172-76 cell0 reserved for entry or ANY call to definition|none; patch|
|a1_analysis.h:182-86 no arms on nonanalysis, choice index, arity alternative+1 or+2, arms iff alternatives, each number and name valid, reserved cell0|Tree.row/visit except cell0|
|a1_rules.h:192-94 no heads outside rules; root only, nonempty, arity=alternatives|Tree.row/rules|
|a1_rules.h:198-201 tag pointer, named cells start at arity and strictly increase, unnamed cell0 and depth>0|Tree.rules exact tags; ordering and nameless depth gap|
|a1_rules.h:202-206 tag choice/number in range|Tree.rules matches program and declared counts|
|a1_rules.h:208-210 at least one unrestricted head, trailing sentinel depth/cell/name zero|sentinel checked; unrestricted head missing|
|a1_runtime.c:1898-1915 valid image, binary sink, subject/profile/K0/H0/observer/export/scope, same declaration list, schedule permitted paid site/nonzero visit|subject/profile checked; actual external offer/sink, declaration order, schedule checks remain runtime assumptions; no promise all offers accepted|
|1850-60 schedule and declarations|as above; structural sites excluded from scheduled stops|
|552-600 catalogue allocation, values read, duplicate labels/handles, missing slots/cycles via descend, handle targets, literal and reserved labels must exist|outside image certificate; admission separate|
|457-465 root walk limits/ground counting, input/literal/reserved roots|outside image certificate; runtime admission separate|
|1931-1972 selection/grant/unadmitted/choice/root faults, screened program, install and multiple grounds|checker excludes choice-fault images and checks screened flag; external offer/runtime conditions outside certificate|
|C grammar before runtime|heads-before-tags, numeric suffix alias, unused body label, void-pass prologue gaps; CLI file lifetime error|
