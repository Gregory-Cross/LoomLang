# Independent statement-only review • 0661

I read only STATEMENT.md (SHA256 f9e5b435f1dbb01671705b906e28f279ec4c92e993a4322e60fe6d856c3a5202). No implementation, proof source, prior card files, tests or observed author outcomes were consulted. The statement is a roadmap, not itself a proof or evidence of successful kernel checking.

## What the mathematical result would mean

For a successful invocation of the existing, finite-fuel expression reader, the proposed reverse theorem yields a source-derived constructor witness for that same invocation: the actual input scope and state, selected site, lookup, traversed children in order, and actual output expression/state. The older forward theorem goes from a witness to the reader result. Their combination would identify the expression-reader success relation, not the entire document-reader relation. For two identical written primitive operands, the witness must record exactly one child traversal, since duplicating it changes the state thread. This is a conditional successful-result theorem, not a theorem that every intended expression succeeds at the chosen fuel allowance.

An ordinary-only relation cannot certify the missing case_of constructor. The proposed alternative of restricting definitions must be a stated effective hypothesis on every source expression actually reached, including nested forms, not a vague informal label. An extended relation would need the actual ordered branch traversal, numbers, ground-state prefix, lexical scope and else. A reverse theorem for rules or definition lists also needs the reset/coverage and actual list order. A witness for an individual body does not establish those facts.

## What it would not establish for documents

- **Syntax certificate:** parsing/bound invariance and positive recovery are stated as prior results. They do not by themselves produce an independent certificate for a successful concrete parse or describe every permitted syntax tree.
- **Pool construction:** successful label lookup/construction needs a finite label-path and memo-state witness, including the exact state and budget. The page identifies this as unfinished. Merely verifying one resulting value cannot replace the graph of resolution paths.
- **Grounds and prelude:** the exact effects of root-ground walks and reserved-ground walks, tag/declaration/lookup checks, and the prelude need certificates, with capped-state and order correspondence. Literal expression success relies on such subcomputations; it does not certify them.
- **Patterns, rules and definitions:** an individual source pattern witness or ordinary expression witness is not an ordered list witness. Rule head arity, deduplication, ordered pattern and body state, rule ordering, definition site resets and coverage, and list order must be established by their own reverse theorems. The case-of omission is material for ordinary definitions containing that form; even successful ordinary-definition/list inversions would not settle ruled definitions unless covered explicitly.
- **Catalogue/closure:** the distinct-label closure walk and its resulting catalogue need a separate correspondence.
- **Top-level document:** the whole document prelude, field checks, actual constructed program, admission/offer, entry and schedule, grounds/error status and catalogue must be joined in the same successful read. A successful read with grounds or an error-valued Start is not necessarily an admitted/executable document. Which success notion is used must be explicit.
- **Bytes and execution:** UTF-8 byte identity must bind the actual read result; logical Runs of the same admitted program, input, allowance and schedule must then be established. A theorem about a hand-transcribed resolved graph cannot fill an unproved byte-to-graph equality; an executable comparison is not a kernel proof of that equality. The three examples can support fixed cases only, not universal certification.
- **External boundaries:** no native evaluator agreement, wire record spelling or digest validity is proved here.

The future proof-producing reader is a separate proposal. Returning a certificate by construction would establish existence for that new implementation, not for the unchanged reader, absent an exact erasure/equivalence theorem. Inversion of existing successful equations is a coherent approach; neither choice automatically settles the remaining top-level phases.

## Verdict

PASS WITH SCOPE CAVEAT as a statement of the proposed proof goal and its explicit limits. A claim that every successfully read document has a complete certificate or a byte-to-execution theorem would be premature based on the statement alone. No specific theorem execution is independently verified. This verdict does not depend on seeing which targets the author subsequently closes.
