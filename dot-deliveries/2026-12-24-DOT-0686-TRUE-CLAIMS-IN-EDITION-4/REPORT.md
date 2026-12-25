# Card 0686 — every true claim has evidence, edition 4

## Scope and verdict
**SEALED (scoped author evidence): all eight requested E4 mathematical statements passed Lean kernel checks; an extra even-number theorem pair and exact finite graph identities for 06 and 09 also passed.** All eight have only standard core axioms [propext, Classical.choice, Quot.sound]. The supplied 09 scope is the finite shortest-walk theorem, not no-path/unbounded completeness. No native or general byte-to-graph claim.

The deliverable concerns logical E4 evaluation of specified resolved mathematical program graphs. It is not a timing, native implementation, installed execution, or general document-reader proof.

## SOURCE: nearest existing work and what changes
The base already contains `LoomE4.Edition3.same_runs` in `reference/lean/E4/LoomE4/Edition3/Same.lean` (SHA a8d6b8564d0f8a93f435180e1f58d37873ebe969dd333e8fa25250a948ebfd57):
```lean
theorem same_runs (P : Program) (σ : Schedule) (x : Value) (k : Pair) (o : LoomE4.Outcome) :
    LoomE4.Runs P.up σ x k o ↔ ∃ o₀, Runs P σ x k o₀ ∧ o₀.up = o
```
Its `same_run` inverse-preserving formulation and `up_onto` cover the embedded edition-3 program language without later operations. It does preserve existence of a run and allowance *for that snapshot*, even the same pair. However the E3 shelf mathematics lives in the separately named `LoomE3` types, not this embedded snapshot. The base `LoomE4/Edition3/Real.lean` checks definition correspondence via elaborator-renamed constants; one cannot simply apply same_runs to a theorem about the separate E3 `Value`, `Program`, `Runs` without a typed bridge. In particular 08 and 13 use rewritten E4 graphs with additional operations.

## INFERENCE: joins
New OldBridge686 and OldBack686 transport actual logical values between separately named E3 and E4 graphs with all definition bodies plain and only old operations. They deliberately prove value, not record, agreement. E4's own returns_of_value provides an E4 logical covering pair. No old grant is assumed to cover a new graph.

08 uses 0680's exact unconditional prime certificate existence, the joined draft's lift_good for the revised E4 certificate representation, and E4 accepts. 13 uses 0674's complete canonical binary lower table and word witness, then the joined draft's independently established same_yes_value for actual E3 and revised E4 code graphs. 10 uses the direct actual E4 Pell completeness from 0683, alongside the joined E4 soundness. 09 uses the typed old graph translation and prior finite-distance witness construction. Its reverse statement is for canonical typed finite-distance inputs and signed finite result; no-path/unbounded completeness is outside this theorem. The proof does not silently broaden 0674's finite-minimum premise to every shortest-walk outcome.

## Inputs
The exact named card sources were read in the staged verified public input tree; no PC files or credentials. The three named cloud draft patches were verified and extracted (PATCH-EXTRACT.json). Prior 0680, 0674, 0683 proof sources were obtained from the exact sealed output manifests in the card. PrimeComplete679 was needed by 0680's source: 0680's bound INPUT_BINDINGS and its exact INPUTS-03 shard identify commit 86bfb19c9416f5acd4679316ea042e753546ee08 and SHA a307127298c13de8f56a6c91270c4a646f836c19b750df6d67cf65b4369dda7b. The local public prior delivery had identical bytes. Reduced683 and PeriodExists683 are likewise verified against the named exact 0683 output manifest. These additions are explicitly in INPUT_BINDINGS.json.
Dependency cache objects reused only after exact source byte comparison against the stage; reused source SHA and fresh compilation are shown in logs. The initial build stopped at missing PeriodExists683 before recovery from the manifest, not a pass at that stage. Failed proof drafts/logs are preserved. The current eight-statement file and proof modules are the final versions. JOINS-R2.log has all eight checked signatures, and JOINS-R0.log also records the successful WalkTrue686 check. R0 TrueClaims aliases required explicit types; R1 corrected qualifications for the shared mathematical predicates; R0 WalkSound needed an explicit mapped singleton. All these repairs are checked in R2. Both old-value bridges passed separately; the extra-assist folder has its own exact identity and extra theorem kernel logs. For 06 and 09 the finite graph identities are independently reified from the pinned public JSON and proved by rfl; this does not establish a universal decoder theorem.

## PROPOSED: next low-cost cases
The supplied 06 even-number witness is the simplest new converse: if n=q+q, the witness q suffices. Its logical graph and witness theorem are independent of a search algorithm. 07 and 15 are also plausible short exact arithmetic converses after checking their own precise typed input contract and existing soundness lemmas; do not treat them as proved by this card.

## Limits
A true claim having some successful evidence does not say it can be found quickly.
A sufficient logical allowance exists; an answer for every allowance is not claimed.
NOT RUN: native evaluator, installed runtime, document decoder/admission correspondence, physical runtime or memory measurements, equality of E3/E4 grants or paid observations for rewritten programs. Independent review concerns the visitor paragraph only, not a second full proof-source replay. See READER.md.
