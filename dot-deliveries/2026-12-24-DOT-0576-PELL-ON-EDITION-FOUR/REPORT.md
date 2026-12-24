# 0576 — Pell on edition four

**SEALED: actual Lean semantic theorem and exact paired allowance, author evidence.** A returned pell.0(empty) from the exact E4 shelf program 10 implies the submitted natural pair is the least positive Pell solution, for arbitrary content input, any schedule, any allowance and any actual Runs judgment. The mode and whole checked first period are extracted, not assumed. Converse and arbitrary-content E3/E4 same-positive theorem kernel checked. Three concrete exact paired prices kernel checked. Linux native evaluator/compiler, physical storage, installation and raw wire/record correspondence NOT RUN. Eight frozen controls checked; three source-graph mutants were run in an unmetered content interpreter, not a native evaluator. Deleting a0>0 alone is logically redundant, not a distinguishable mutant.

## Inputs and exact source
SOURCE: base c6ef29ca759246421c4fe2946d47aae9620f1528, card-named cloud patch deliveries and bound Dot 0572/0568 manifests. 669 public input files from named commits and expanded manifests matched SHA-256 and length (rechecked at seal). Scoped scratch reconstruction of three-installs (without04) including 07 and09, and final E4 eight-series. The E3 prime proof package01–03 adds general P.value and arithmetic needed for Trial. An unrelated Shelf aggregate hunk lacked its preimage in this scoped reconstruction, and was not required or invented. See STAGE.log, cache table, trial-stage/cache logs. Not a fresh whole-repository install. Prior exact source-matched olean caches linked; new program, mathematics, proofs and controls compiled with Lean4.34.0 core.

Program10 source 0568 SHA da406d607507a13d4b9e64f1aa8c6893639bc994e7dbc2513553a175229b6565. The bound 0572 generator, independent parser and Lean printer agreed on 36,171 bytes of resolved-constructor stream; SHA 2df1a421ae08dfdd9312e0b52f071800093715f6102654d85c67f2b31cfc6e09. Excluded exactly eight axiom-audit lines, no constructor content. Both streams and P10.lean included. Shelf4/Pell/Program.lean is the generated prefix with namespace renamed PellGenerated and printer tail removed. All eight definition equations kernel checked. Original E3 vs E4 definition comparison: unchanged definitions except ladder deleted and mul replaced by primitive; order/indices change, other named bodies, pool and choice declarations agree. Entry index6 in E3 and5 in E4. Not exact private history or meter equivalence. Independent reader final review verified both byte streams and namespace rename independently.

## 1–3. Statement, unchanged mathematics and operational proof
FROZEN: STATEMENT.md and FREEZE.md. SOURCE: old typed E3 theorem (Shelf.Pell proof and cloud TrialWhole) concludes exactly
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧
    ∀ X Y:Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X
The new LoomE4.Pell576.smallestRun preserves this conclusion word for word. Old theorem takes typed d,a0,x,y,rs and the encoded input as arguments. New theorem quantifies arbitrary E4 Value v and extracts those exact fields, v=inputV d a0 x y rs (mode0), strict floorBound and checkedRows, then the old conclusion. Any schedule and allowance in soundness implication, not converse. Modes1 and2 return different tags and do not imply this statement. No unconditional period existence or always-returns assertion.

SOURCE: pure Shelf.Pell.Period.lean copied byte-for-byte, plus original LoomE3.Programs.Pell from 07; both freshly kernel checked. No arithmetic lemma changed. checkedRows demands a nonempty list, correct recurrence equations, interior z>1 and terminal tuple (a0,1,2*a0); checkedComplete/checkedAnswerSmallest prove the first complete period and least positive answer. Strict floor excludes d0 and all squares and implies a0>0. Odd period doubles convergent (2*p*p+1,2*p*q), even uses p,q; original answerIndex remains. The 0<Y premise matters.

New proof operates on exact generated AST:
- Helpers: multiplication, natural/eqtag tests, pair and finish outcomes as actual P.value equations.
- Shape: arbitrary entry extraction and each reached row's natural triple; wrong types cannot produce pell.0.
- Input/Loop/Main: exact main guard and one loop turn after source-guided simplification, not unresolved branches. Mode≤2 at main; finish determines mode0. Loop reaches last index; all earlier z>1.
- Invariant: current state, convergent, lag variables and parity; state step uses unchanged rowMatches.
- Acceptance: loopSound/loopComplete by decreasing remaining rows; positive_iff all values, smallestRun and acceptsAnswer. Contract: acceptsLeast under old minimality hypothesis, strict_root_pos.
All named final theorems depend only on propext/Classical.choice/Quot.sound or subset; no sorry, new axiom or native_decide in delivered Lean sources. Failed attempts including timeout from unstructured branch splitting, classical decidability and name collisions are retained but not proof evidence.

## 4. Same yes on both editions
SOURCE: freshly kernel-rechecked bound E3 cloud Trial.lean and TrialWhole.lean against exact staged Shelf10/LoopBridge and P.value. Reused their actual equations for multiplication, finish, loop/main and malformed-input cases. New E3 Input576/Adapters576/Main576/Invariant576/Acceptance576 mirror the arbitrary extraction and recursive theorem without additional assumption. Bridge reuses 0572 structural lift/lower and inverse theorems, transports exact natural row encoding, proves PellBoth576.same_yes (v:LoomE3.Value):
    (∃ σ k o, LoomE3.Runs E3program σ v k o ∧ o.result=.returned E3yes)
      ↔ (∃ σ k o, LoomE4.Runs E4program σ (lift v) k o ∧ o.result=.returned E4yes)
Kernel PASS across all content including malformed inputs. Existence of a successful run means an intrinsic result at some adequate schedule-free grant. Does not mean price/interruptions or every raw wire representation/native evaluator agree. lift/lower preserves choice names/counts, tags, recursive content.

## 5. General tool and line counts
SOURCE: unchanged shared 0572 Shelf4.Meaning (389 lines), Reading (171), Prim. New Shared576.lean adjacent to P.value contains no program-specific names or indices. value_mul_body and call_value_nat each applied to exact 08 and10 (Reuse.lean derives actual 08 multiplication; Helpers.mul_value uses former, both generated literal calls use latter). ev_cas equation is general and repeatedly used in 10; 08 has no .cas nodes so no 08 use claimed. The branch-folding lemmas in Loop are program-independent but only tested in 10. Isolated call examples are not a second whole 08 proof.

|Scope|Lines|Bytes|Standing|
|---|---:|---:|---|
|0572 E4 08 Arithmetic/Tree/Proved|389|21,467|bound earlier kernel proof|
|0576 E4 10 Helpers/Input/Invariant/Loop/Main/Shape/Acceptance/Contract|450|24,519|new kernel proof, arbitrary malformed input|
|0576 Shared576|16|823|general lemmas; two reused 08+10|
|0576 bridge+controls/prices/reuse|192|8,957|additional checked modules|
|0576 pure Period|433|15,534|unchanged common math|
|Historical E3 paid proof|4,935|981,420|SOURCE cloud Trial README count|
|Bound E3 Trial+TrialWhole|302|15,895|SOURCE cloud Trial README, kernel replayed|

Second is61 lines longer than first 08 on the defined core-module count; problem and input extraction are different. Compared with historical E3 paid proof, P.value removes orders of magnitude of per-site engineering. Excluded generated source, pure math and tests in core line count.

## 6. Exact allowance
SOURCE: Returns P x v p abbreviates Behaves P none x (.returned v) p. For every k exactly one Runs outcome; sufficient pair returns, total trace=p, remaining balance k=p+bal; inadequate grant cuts with deficient named axis. No interruption scheduled. acceptsAnswer and acceptsLeast construct exact paired p for every correct finite positive certificate; no closed-form p for arbitrary period claimed.
Actual Lean runFor totals found at larger grant, then proved using returns_of_computed at exact grant and kernel rfl:
|d|a0|least x,y|rows|exact W,C|
|---:|---:|---|---:|---|
|2|1|3,2|1|2355,140|
|3|1|2,1|2|3220,197|
|13|3|649,180|5|8018,539|
These exact boundary grants (and every coordinatewise greater grant) succeed when schedule none; either deficit cuts. No scalar sum or physical instruction estimate. Prices.lean gives all three Returns theorems and audits.

## 7. Faults
All eight frozen controls under actual E4 P.value/positive_iff and/or statement mathematics checked. Exact unmetered graph interpreter adapted from bound 0572 ran healthy and seven input controls, no cut; three explicit source-graph mutants executed. Mutants needn't be admitted text; this is content-path discrimination, not native fault evidence.
|Fault|Discriminator|Observed|
|---|---|---|
|Wrong mode tag|d2 x=y=1 mode1; pair tag1→0|healthy pell.1, mutant pell.0; kernel rejects pell.0|
|Square d allowed|d4,a0=2; strict floor excludes|healthy false, kernel refuses; statement/domain fault, isolated source deletion NOT RUN|
|a0=0 allowed|d0,a0=0|healthy false, kernel refuses; strict_root_pos proves isolated removal is redundant|
|Skip row shape|d2 row natural rather than triple|healthy false, kernel arbitrary-input rejection; shape-definition control|
|Ignore interior z=1|d2 repeated period, x3,y2|healthy false, mutant pell.0; kernel refuses|
|Wrong odd parity|d2 (1,1) vs doubled convergent|healthy false, mutant pell.0; kernel refuses|
|Second solution falsely least|d2 (17,12) vs (3,2)|healthy false, kernel refuses; math statement/answer fault|
|Drop Y>0 from minimum|X=1,Y=0 gives 1=2*0+1|false stronger conclusion kernel refuted on healthy plus result|
Empty checkedRows and d1 square floor independently refused. a0 redundancy is a finding, not tuned to report eight source mutations. No claim all faults manifest on installed binaries.

## Review and limits
Independent reader statement/program only PASS, with scope nits: READER.md, READER-HAND.md, READER-FINAL.md. Independent exact generator comparison 36,171 bytes/1,732 lines and exact namespace rename PASS. Incorporated schedule-free adequacy, first nonempty full period, strict sqrt floor, zero-solution distinction. No independent kernel execution; all proof results author-side kernel evidence, not installed, accepted or wire/history qualification.
