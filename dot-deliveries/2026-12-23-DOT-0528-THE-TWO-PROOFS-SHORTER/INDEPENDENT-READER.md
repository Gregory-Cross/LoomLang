# Independent compact-loop reader

**PASS (bounded to the supplied macro/loop relation); no author proof sources inspected.** Read staged ProofTools, ProofCompact, and exact Rules/Programs/Loop sources only. Created a new decreasing-by-two loop to compute parity: body compares n with 2; LT branch reads n (shifted local position 1 owing to empty comparison payload); otherwise tail calls itself with n-2. No search or increasing loop. The explicit program obligation is P.defs[0]? = some d and d.body = .plain body. This avoids claiming a separate admission result.

`Reader.lean` contains explicit resolved AST (unique sites) and price definitions, and proves:
- turn: any x>=2 transfers from the body at [nat x] to the same body at [nat (x-2)], at exact compare + argument/subtraction + ordinary call price. The x=2 and x>2 comparisons are both proved.
- last: any x<2 returns x at exact test + local price.
- parityFive: computes input 5 to 1 after two turns, exact price upTo (fun j => turnPrice (5-2*j)) 2 + donePrice 1.
- parityAll: for every natural x computes x%2 after x/2 turns, price upTo (fun j => turnPrice (x-2*j)) (x/2) + donePrice (x%2). Omega proves each decreasing step and the terminal residue; guards uses actual Passes/Computes relation, not an external program model.

Count: final source 54 physical lines, 8 AST/price definitions (lines 5..12), 4 structural import/open/namespace lines, 35 theorem lines including all signatures (13 turn + 4 last + 8 parityFive + 10 parityAll), of which 26 actual tactic/proof-body lines (10+2+6+8), 2 axiom-print diagnostics, 5 blank lines. Fixed-five proof alone uses 8 lines including signature, but depends on 17 helper theorem lines and 8 setup definitions. Honest count includes those shared setup and helper costs.

Attempts: 2 successful kernel invocations; initial version only turn/last/parityFive passed on first attempt, second extension parityAll passed on first attempt. Both used `flock loom-workshop-r5/build.lock bash -c 'ulimit -Sv 4194304; LEAN_PATH=q0528/work/olean timeout 60s q0327/toolchain/lean-4.34.0-linux/bin/lean -j1 -s8192 q0528/Reader.lean'` (Lean 4.34.0, 4GiB VM limit, one thread, 8MiB Lean thread stack). First exit0 reported Reader528.parityFive axioms [propext, Quot.sound]. Second exit0 reported both parityFive and parityAll axioms [propext, Quot.sound]. No sorry or native_decide.

Compact features used: loc%, lit%, got% (argument assembly), guards. Explicit passes_caseOf and passes_call are still needed to prove the actual turn, as are data-specific arithmetic equalities. atSite/atPath and call% not exercised here; this is an independent proof of a different loop not a comparison of every abbreviation, not an evaluator or whole-program/admission check, not an external-interruption claim.
