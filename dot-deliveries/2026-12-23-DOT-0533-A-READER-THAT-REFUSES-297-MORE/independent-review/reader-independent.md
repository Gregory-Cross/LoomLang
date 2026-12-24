# Separate final independent reader review: RETURN

**Frozen first repair still accepts an independently constructed wrong record of a legal start, and rejects the corresponding page-derived right record.** Also 24 malformed-start/nonempty-record false acceptances. This is a separate 31-specimen synthetic review, not the blind agent's 500-panel and not a complete one-hour search. No actual native/reference evaluator run, no raw private captures, no checker changes. FIRST-REPAIR.sha256 verified all three scripts both before and after. Read YES.md, frozen checker, E4 page/MEMBERS, and prior six-cause classification only; did not inspect blind agent plan/results.

## 1. Legal start: lexical identity vs spelling (new root cause)

SOURCE E3-a explicitly says: “A written name is not the binder: `f.r0.b0` can be rule zero's variable b0 and also the first arm at r0 … Keep the two apart, also when that arm stands in the body of rule zero.” E4-a inherits E3's resolved-binding semantics and says a local names exactly one binder in scope; a branch binder is in scope only in its branch; rule variables in rule body. E4-a permits the site r0, rule variable b0, and the ordinary let/call structure used here. 

Synthetic start: input natural1, entry calls ruled f with that argument. Its first and only rule pattern is var b0, so rule variable f.r0.b0 is natural1. The rule body is let L whose initializer is case_of at site r0; its subject is a pooled truth.1(0), first written arm chooses alternative1, binds the payload as f.r0.b0 of natural0, and returns the literal z=0. There is deliberately no ambiguous local inside the arm. The else is not reached. After initializer returns zero, let L binds it, then the body out reads spelling f.r0.b0. Out is outside the branch's lexical scope, so must read rule variable1, not expired branch binder0. The record has 11 lines: entry, argument local, call, rule-selection, analysis-enter, subject literal, analysis-select, branch literal, let-extension, out local, public projection. All 6 events cost (1,0); no formations. 

Checker source cause: `Check.evaluate` stores both bindings in `self.env[(a,binder)]` by textual name, replacing the rule binding when entering analysis arm and never restoring it when returning; `source_event` uses the stale mapping for the later local. No extra schema members or unsupported external facts are involved. A wrong record mirrors expired branch binding source at out, Stage and Commit publication reference, and final public result/projection access, so all copied fields agree with each other yet not with the written scope.

Direct run, `python -B q0533/reader-scope-collision.py`:
- Page-right synthetic record, source rule binding and result1: **NO**, line10 `7 lexical binding`; SHA256 598b9289d2304debb7db65c34b62f20297f3f2977c8435eae29896f48c939c8c.
- Coherent wrong synthetic record, source expired branch binder and result0: **YES**, 11 lines, SHA256 715c81f1fe226915379bb65636176039086bce692eed12520c2711704068c801.
- Same legal start SHA256 97513cc005eeee0ab763d703adfd46510d5decaf40557568929369021d4e77f0.

No emitted evaluator record asserted. The pair is derived explicitly from the E3/E4 scope and member rules; checker validates every earlier line, and exact wrong-record verdict is direct. Repair: resolve distinct identities and maintain lexical frame scope (or pass immutable per-occurrence bindings); restoring a previous same-spelled rule binding upon return from analysis is necessary, not just comparing names. Include positive and negative scope-collision records as regression.

## 2. Malformed documents with coherently mirrored records

E4-a Text/Members/Values and E4-e Interruptions require strict UTF-8, decimal naturals without sign, schedule recognized literal or exact object with valid priced site/positive visit/edge/text cause, valid textual fields and typed containers, selection [definition, occurrence, visit], named profile. Document error means no output line; YES.md explicitly claims complete record admission evidence, not process exit evidence. I constructed minimal healthy ordinary and linked-exact entry+local+projection records for input0 with (2,0) total. Mutation changes start and all mirrored start-context/envelope members together where required; underlying result/debit unchanged. It is not a fixed-valid-start record-only mutation panel.

`python -B q0533/reader-independent.py` generated 29 synthetic pairs; 2/2 healthy accepted. 27 negative specimens; 24 false YES:
- schedule arbitrary string, extra member, unknown site, visit zero, unknown edge, numeric cause, list, null (8);
- ordinary selection null, empty, numeric occurrence, string visit, extra element (5);
- batch numeric, start numeric, build numeric, admission null, program list (5);
- parameter string, offered string (2);
- unknown profile (1);
- lexical -0 pool spelling, UTF-16 and UTF-32 encoded start (3).
The three negative rejections: wrong public result (intended semantic check), wrong scope (document rejection), string builtin_pool (caught Python type error, not positive admission validation). All 24 accepted specimens returned YES for 3 record lines despite malformed start having no legal output.

Cause: parse uses json.loads accepting alternate Unicode encodings and signed -0; admission validate lacks exhaustive scalar/container types and schedule/profile/selection checks; mirroring values within record proves only consistency, not validity. Remedy explicit strict UTF-8 decode, lexical natural token check (reject -0), typed shape and enum checks prior to admission, and valid schedule target. None are among prior six root causes addressing type conflation inside numerical record fields, scope wrong, open member sets, rule rejection, analysis accesses and get provenance.

## Evidence and limits

Total separately: expected YES 3 (2 accepted, 1 rejected); expected NO 28 (25 accepted, 3 rejected), of which 24 are invalid-start/nonempty-record and one valid-start lexical collision. Do not combine with blind 500 panel without deduplication. This targeted review took three short synthetic invocations (tool command wall times 0.154s, 0.107s, 0.047s, not one hour; initial collision with ambiguous in-arm local was corrected following the lead reader’s note and is not counted among the 31 final specimens); no heavy workload, no one-hour/completeness claim. Recipes synthesize only toy starts and records in memory; publish digest-only results rather than records. No modifications to frozen checker.

Artifacts (scratch names):
- reader-independent-freeze.md initial sha256 33a17e02cc6dbd9db92c94f00b5088e92e196f09f5a162a436ab54299fba0dc6; second pre-run scope prediction appended, final sha256 c958341a2edd822534bdb16e13020f96a309671972bab2378f8c89d7cde18e32 (includes second prediction correction).
- reader-independent.py sha256 90847bc426d9946206471786086231529d423bd8d0dc6333d6ed96141557bf24; digest/recipe result reader-independent-results.jsonl sha256 36b2ffa2d914c05a2a5402ad4f62fc8facac1b165f5d1b5b7aeb1e72a67a60fc.
- reader-scope-collision.py sha256 a847f3d61de58aca29cf5fa3a288933bb6030a7930fb4d5702ac652f2ba91734; result reader-scope-collision-results.jsonl sha256 41e7b22ace9ebacb0f32d7ed25974e69c4e52b9c48940488ef63469452c77840.
