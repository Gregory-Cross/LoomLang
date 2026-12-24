# 0572 — The first proof on edition four

**SEALED, Lean-model author evidence.** An arbitrary actual semantic E4 run of the exact 0568 program08 returning prime means its submitted natural is prime, no assumption of valid certificate, schedule or allowance. For every content input, E3 and E4 accept the same positives under the constructor-preserving bijection. All three required generators produce byte-identical resolved-constructor streams; all six fault controls discriminate. Native evaluator/compiler, full installation, raw reader qualification and exact wire/history equality are NOT RUN.

## First: awkward places in the E4 Lean text

No numeric-value disagreement blocked this proof. The seven limits in AWKWARD.md come first: (1) content values versus formation identity, especially division by zero and reused standing zero/dividend; (2) mathematical Quote.cons versus the header-only boundary; (3) full numeric versus price-less certified shift refusal; (4) interval endpoints versus gapped exact sets; (5) digit schedule versus physical storage and machine limits; (6) source names versus Lean constructors and Unicode/space name choices; (7) Value.none versus absence of an intrinsic returning value or refusal. The independent page/Lean reader found no discrepancy in 16 sampled numerical prices. These are material representation/scope limits, not alleged bugs in the new math. The page and OPERATIONS explicitly describe several of them. See READER.md for the independent 16 hand values, signed-buffer hand arithmetic and gap example; every sampled value/price plus wrong-kind control was then checked by the Lean kernel. The failure of an extra decidability tactic, not a numerical disagreement, was repaired and retained in logs.

## 1. P.value and the seven operations

SOURCE: exact E4 final-series patch7 and the E3 review's package01. New Shelf4.Meaning and Shelf4.Reading are the original 389- and 171-line abstractions with only namespace/import substitution (exact diff is inspectable; no proof tactic or semantic change). All generic lemmas about Gives, Right, ev, value_plain, value_ruled, value_of_run, returns_of_value and value_iff_run carry over. No case analysis on a fixed three-operation list was required: the abstraction goes through primEvent and the generic operational proof. The original reading lemmas on old arithmetic and tuple access likewise carry over. The seven new scalar answer lemmas in Prim.lean are rfl: natural and/or/xor/left shift/right shift/mul and the pair for divmod. divmod_zero follows from the actual definition, (0,x), including x=0. WrongKind.lean proves all ten ops on a wrong-kind pair yield the admitted Value.none (not the outer Option.none). It is crucial that E4's content division model returns two ordered fields, quotient then remainder; the proof of mmul selects index 1.

No need to extend P.value with extra price equations. Its bridge to actual Runs/Returns includes exact intrinsic price existence, not a closed tariff formula, allocation, physical instruction reads or all possible endings. The quote and record are separate observables.

## 2. Generator, exact source and names

SOURCE: card0567's independent generator and printer/reader. New mapping for all seven op names, including and→band/or→bor/xor→bxor. No ASCII-only restriction on definition/site/parameter/pattern names: nonempty and no dot, site/parameter not entry. Lean identifiers that cannot be written in the safe ASCII subset get unique prefixed UTF-8 hex names; all original semantic strings remain in the constructor via character codepoints. Reserve the encoding prefix to avoid aliases; preserve Unicode and spaces, written order, declaration object or ordered pairs, empty labels, shared primitive operand twice. Generator operates on parsed resolved program graphs, not raw E4 text offers; it does not claim full input-validation or wire-admission equivalence.

The independent Python reader imports no generator, derives the expected length-prefixed UTF-8 stream from source graph, and actual Lean printer yields exact bytes checked after removing only axiom audit lines.

|0568 program|generated Lean bytes|same constructor bytes|checked equations|
|---|---:|---:|---:|
|08|34,208|23,029|9|
|10|51,809|36,171|8|
|12|109,892|73,240|53|
|total|195,909|132,440|70|

All 70 equations kernel-checked with standard axioms only; exact equal SHA-256 of both byte streams in generator-compare.jsonl. P12 delivered as two plaintext parts with reconstruction SHA in P12-REASSEMBLE.json. Three extra source graph fixtures: two stress names (raw UTF-8 page-valid names and extra escaped-control parsed-graph stress outside raw page), each 288 matched bytes and three equations; all seven ops including shared xor operand, 599 matched bytes and one equation. Exact program08 input digest 4760eeae32bdf8e59c22644d47141e776d5c75d8763ebe94604bcbae48b45287. Its proof module Shelf4/Prime/Program.lean is the exact generated P08 prefix (without printer/main); verified separately by kernel. No emitted site, literal, binder, rule or operation changed to make the proof pass.

## 3–4. Statement and proof

FREEZE.md predates authored proofs; STATEMENT.md gives the exact quantified claim after proof. E4 value theorem proved on arbitrary Value, any Schedule, any Pair allowance, actual Runs: a returned prime.0(empty) means the input is question n c and PrimeNat n. Here PrimeNat is the review's unchanged pure mathematics (2≤n, only natural divisors 1/n). The theorem is not merely an existence assertion about an already-proven certificate.

Proof route:
- E4 actual mul returns a*b; mmul returns a*b%n with no bound premise on operands, exact pair division semantics even at zero. powbin has a decreasing exponent e, with e>>>1=e/2 and e&&&1=e%2; for n>1 and acc<n invariant value = acc*g^e%n. Separate even/odd modular algebra and recursive remainder proof, including zero and one exponent. pow wrapper starts acc=1. Product cap proof from reviewed package unchanged except indices and actual arithmetical callee.
- Source definitions prod, rows, prime, check, power_demo are byte-identical to their 0568 E3 source definitions (apart from changed definition ordering, whose call indices are proved against generated program). The old arithmetic-helper line is replaced by shorter mul,mmul,pow and new powbin (four deleted helper definitions). Tree.lean and Proved.lean proofs use the existing exact Good/GoodRows relation and reviewed Lucas proof; changes are namespace, imports, numeric definition index, access to new generated bodies and the sample price constants. Pure Lucas.lean source is retained byte-for-byte in e3/Shelf/Prime and imported by both proofs. No invented primality axiom. The genuine extra math is binary halving/parity and the accumulator power proof, not the Lucas theorem.
- rows_iff, prime_iff, good_of_yes, yes_of_good, check_iff, primeRun, yes_iff_good, accepts all kernel PASS. Program admission/screening and enters_prime/enters_good also retained. Sample correct7 and wrong7 exact prices proved in E4, 5,734W/383C and 819W/61C respectively (matches the bound 0568 description); the old E3 exact price examples replay on their old code. good1009 and PrimeNat1009 proved without actually running its enormous native records. No native run or storage claim.

## 5. Same positive inputs, not the same execution

Bridge.lean proves lift/lower between the two distinct Value types with exact constructor, raw choice name and count, index, natural, tuple length/order preservation. Both inverses proved. Mutually transport Good/GoodRows via the exact same arithmetic predicates and list indexing, in both directions. BothEditions.same_yes is a kernel theorem: for every E3 Value v, some E3 Runs accepts it iff some E4 Runs accepts lift v, with both existential schedule/allowance/outcome. This is a theorem for every submitted content input, including wrong-shape values, not a comparison limited to healthy prime certificates. E4 inverse ensures no additional positively accepted values. This does not assert identical individual failures, stops, fees, admission framing, private names/records, or success under the same grant. Too little either coordinate or schedule interruption is still not a proof of composite.

## 6. Faults, model and statement

Six frozen distinct controls:
1. zero divisor must return (0,13), not none (direct scalar and kernel statement control);
2. select quotient instead of remainder in mmul(3,4,7): healthy 5, mutant 1;
3. change reached right shift to left in pow(3,3,7): healthy6, mutant reaches our depth64 cap; bounded observed cut is not a proof of native nontermination;
4. replace parity and with or in pow(3,2,7): healthy2, mutant6;
5. omit recursive factor validity at rows s127: n9, g8, row q8 k1 t1 offered leaf; healthy false, mutant prime;
6. loosen final generator-order guard prime s134: n4, g2, q3 k1 t1 valid child; healthy false, mutant prime.
Five actual source-graph mutants run in the independent unmetered interpreter; first scalar semantic fault checked directly. Two false-prime mutants are counterexamples to weakened theorem: FaultClaims.lean kernel-proves 4 and 9 nonprime and no healthy program08 input certificate can yield yes for them. The mutants themselves were not native image/evaluator/Lean Runs executions; none treated as native operational test. See logs/faults.log.

## Limits, inputs and audit

All 799 named public SHA-256 byte records verified before use (five INPUT shards). Exact chain staged: base E3 named files plus scoped three-installs patches, edition-four-final scoped eight patches (7 Lean), then separate exact prime-proof 01/03 modules; this is the authoritative E4 final series rather than edition-four-last. No broader repository, PC, owner record or unlisted source used. E4 11 core dependency modules (including Borrow) freshly built on Linux by Dot under core Lean4.34.0, one heavy lock, per-run 120s bound, 8GiB virtual cap. E3 twelve matched cached core modules and two matched Meaning/Reading used, then five exact Prime modules freshly kernel-checked. Source/cache hashes recorded in E3-CACHE-BINDINGS.tsv; E4 stage hashes recorded. 
Audit.lean checks 35 central declarations plus separate wrong-kind and fault-claim audits; all use only propext, Classical.choice, Quot.sound or no axiom. Generator 70+7 equation audits likewise. No sorry accepted; early failed tactic/incomplete-import attempts logged with failure status, not counted as passes. Independent statement/page reader PASS for 16 arithmetic examples, not proof or all records. Native Lean runner E4run executable, native evaluator/compiler, whole eight-patch installation and unrelated proof modules NOT RUN. No changes to the official E4 page or Lean model; no basis to call this an installed/accepted proof. Only author theorem and finite model evidence.
