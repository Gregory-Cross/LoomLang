# 0576 independent final generated-byte and header check

**PASS for exact requested byte comparisons and final statement scope.** No proof read or compile performed. The following comparisons were done directly on bytes (Python Path.read_bytes, SHA256, splitlines(keepends=True)); header inspection used a regex ending immediately before the theorem proof assignment. This is a separate reader check of generated artifact equality, not an independent generation or kernel rerun.

## Exact generated record

- `work/P10.expected`: 36,171 bytes, 1,732 lines, SHA256 2df1a421ae08dfdd9312e0b52f071800093715f6102654d85c67f2b31cfc6e09.
- `work/printed.out`: 36,834 bytes, 1,740 lines, SHA256 ab73bba63f8e2c5fcfa179aab39b1fa3b24afd3ae6cb2f72d8bca1f2338b90bc.
- First 8 lines are `Generated.{isnat,mul,pair,finish,loop,main,orderNat,eqtag}_value` axiom reports, 663 bytes SHA256 d88af533d05ad59271fa5ccc33994a9fc27644e1de55a7444a34c0c4c0cbdbd1. Drop these exact eight lines preserving every remaining byte and LF; remaining 36,171 bytes, 1,732 lines, SHA256 equals expected above; direct equality TRUE. No whitespace normalization.
- `delivery/Generated/P10.lean`: 51,809 bytes, 149 lines SHA256 b50b37ac970368299a5a4e51737ab865a719af70080c1c31eb75248fe69d45a2, byte-identical to exact bound prior input `inputs/dot-deliveries/2026-12-24-DOT-0572-THE-FIRST-PROOF-ON-EDITION-FOUR/e4/Generated/P10.lean`.
- Prefix through first `end Generated` inclusive is 49,359 bytes (excludes subsequent LF and dump implementation). Replace exact `namespace Generated` with `namespace PellGenerated` and exact `end Generated` with `end PellGenerated`, then append exactly one newline. Only 2 namespace occurrences. Result 49,368 bytes, equality TRUE against `delivery/Shelf4/Pell/Program.lean`, SHA256 7551229b7d181edc89840c060bfd49c1d6ffb3016311dc0007ceed1a1daf6984. Thus all source bytes through generated namespace correspond modulo the two permitted rename strings; not merely matching AST values.

## Final theorem headers only

`Acceptance.lean` `smallestRun` has arbitrary Value v, Schedule σ, Pair k, Outcome o, Runs program σ v k o and returned yes; conclusion ∃d,a0,x,y,rs exact v=inputV d a0 x y rs, floorBound, checkedRows starting at original Pell state, x>0,y>0,x²=d*y²+1, ∀Nat X,Y positive Y and Pell +1 ⇒ y≤Y∧x≤X. No typed-input premise, fixed grant or no cuts. This fits frozen target; exact definitions of inputV/checkedRows/floorBound and yes are as reviewed earlier at statement level, not re-derived here. Math scope positive natural Pell solution only, no assertion about mode1/mode2 negative and no guarantee every d has a supplied period or every grant completes.

`positive_iff` states intrinsic program.value entry yields same yes iff canonical supplied input, 0<a0, strict floorBound, checkedRows and answer from period length=(x,y). `Contract.lean` `acceptsLeast` states checked period plus positive Y valid least solution ⇒ ∃p Returns exact input yes p. This is a schedule-free adequate logical price existence, not every schedule or a native guarantee. Three concrete exact Returns headers: d2 x3 y2 grant(pair price)2355/140; d3 x2 y1 price3220/197; d13 x649 y180 price8018/539. They are nonvacuity/price statement witnesses, not this reader's replay.

`Bridge.lean` `same_yes` is existential schedule/grant/outcome E3⇔E4 for every E3 Value and its lifted E4 Value. Inverse lift/lower and exact row/input lift headers displayed, so intended comparison same full submitted input. It does not assert same schedules, same allowances/prices, traces, refusals or native outputs. `Reuse.lean` exact prime08_mul/call and pell10_call value headers both use arbitrary Nat multiplication a*b, not a finite special case; separate generated call context. No proof or theorem axiom audit performed here.
