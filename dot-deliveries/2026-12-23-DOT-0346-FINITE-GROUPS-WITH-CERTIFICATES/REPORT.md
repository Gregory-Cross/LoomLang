# PARTIAL — finite group tables: exact isomorphism and order-profile obstruction
**Verdict:** both full and generator (Light-type) associativity certificates and both isomorphism answers are mathematically justified. All 336 exact E3 graph-model cases agree, including 24 group types through order12, all 24 same-order distinct pairs (both modes), 24 relabeled positive pairs (both modes), 232 single-cell/map changes from valid inputs and four additional false counts; three nongroup controls (including inverse-valid nonassociative Latin loop) and equal-profile order16 pair refused. All 19 bounded unchanged Linux reference runs match exactly in result, W,C and paid-event count. NOT RUN: remaining 317 actual cases, external review, Windows/compiler installation. No source or operational fault injection; only supplied educational table/certificate data changed.

SOURCE: at base 3240bc189346a71dad3962dae1191fb6033a4ff8, root fetched 167 exact public blobs from base and bound own prior 0302/0330 commits; rehashed individually before use, INPUT_BINDINGS and input-check.log. No other project files consulted. Reused 0330 E3 graph builder, exact price model and explicit proof-result tags; new graph code group_checker.py, complete PROGRAM.json, producer outside checker panel.py. Source table/input methods use only validated indexes, natural Add/Sub/Compare, tuple/get/length, call and choice. No primitive search for group classification, generator or map in checker. 
Run on Linux by Dot: root prepared pinned regular source tree with 245 dependencies/18 stage locks verified; exact executable SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad; OCaml4.14.1,GMP6.3.0,Zarith1.13,m4 1.4.19 Linux shell/linker and compat.ml for two unavailable List functions as in 0302. Not installed/accepted. Actual short exclusive shared lock one child at a time, 1GiB AS, 64MiB each stream, 4s process. Model 10m W,C and 300k event cap. No limit reached. Actual stdout totaled 350,101,178 bytes, largest 42,806,418. Full record hashes and cumulative debit arithmetic checked; no full raw stream retained, two exact reconstructible input starts supplied; commands in RUN.md.

## Classification and certificate logic
INFERENCE: PROOFS.md proves full group laws, Light-style third-operand induction from a checked finite generating list (not merely an asserted set), and soundness of both answers. Order counts provide a no certificate iff distributions differ; equal counts not a positive answer. 
The list 24 types through12 is complete conditional on standard Sylow/Lagrange/class equation (hand derivation PROOFS, no classification database), no exhaustive raw-table enumeration claim. GROUP-ORDERS.tsv all profiles; GROUPS.json full concrete tables and inverse/generator/word witnesses, including relabeled copies. Table source constructions independently tested all triples in Python before building E3 starts.

|Order|Group types|Distinct unordered pairs|
|---:|---|---:|
|1|C1|0|
|2|C2|0|
|3|C3|0|
|4|C4, V4|1|
|5|C5|0|
|6|C6, S3|1|
|7|C7|0|
|8|C8, C4xC2, C2cubed, D8, Q8|10|
|9|C9, C3xC3|1|
|10|C10, D10|1|
|11|C11|0|
|12|C12, C6xC2, D12, A4, Dic3|10|
INFERENCE: smallest order-profile collision exhibited at order16 C4×C4 versus Q8×C2, both (1:1,2:3,4:12), abelian vs nonabelian. The no-count certificate cannot express their difference; checker refuses equal counts. Standard Sylow argument through13–15 in PROOFS rules out collision there, combined with hand completeness through12 proves minimality conditional on those standard theorems. No execution 13–15, no classification of16 needed. New certificate checking commutativity in one and a noncommuting pair in other suggested, not implemented.

## Cases and checks
SOURCE (new run): DATA.jsonl 336 tests, 48 positive relabels, 48 same-order negative (24 unordered pairs in each mode), 132 one-cell table changes, 100 one-image map changes, 4 explicit false-count claims (two also not valid before count change), 3 nongroup controls, 1 equal-count collision. All 336 model labels match, no cap. Each changed table cell destroys Latin property in an otherwise genuine group, and each one-image change destroys bijection. The 3 deliberate nongroup controls are whole-table substitutions, not falsely counted as one-cell changes. Quasi5 subtraction mod5 is Latin but not two-sided identity/associative; loop10 built from affine-plane Steiner triples is Latin with identity and all self inverses, yet triple (1,2,4) yields 8 vs5. Both full and Light tests reject loop10. 
Fresh actual cases C1,C2,C3,C4,V4 relabeled both modes, C4--V4 both modes, C6--S3 Light, loop10 both modes, quasi5 full, one table cell, one map, one false count; 19/19 match including six refusal controls. Other cases model-only. Separate reader hand verifies C4/V4 counts and generation, inverse-valid loop's nonassoc witness, correct no and refusal; READER.md. No reader native run, not external acceptance.

## Price
SOURCE: PRICE-TABLE.tsv all 96 normal matched-mode panel runs plus nongroup/collision controls. Generator checker lower work on 46 of 48 matched positive/negative cases, higher two (tiny groups), no tie. C12 relabel W793198 vs197084, A4 W793198 vs249981; C4 W36809 vs25365 also actual matched. Largest model paid W793198, E179013, below fixed cap. PRICES.md exact row equations and Θ(n³ log n) vs Θ(n²(g+1)log n) fully valid bound, plus O(n² log n) certificate overhead. No physical runtime ranking. Page FIRST-GROUP.md 57 lines.
