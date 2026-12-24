# Frozen rule (before kernel/build tests)
PROPOSED: fingerprint a named kernel declaration's elaborated type and complete
transitive dependency closure. Canonical byte encoding is constructor-tagged,
length-delimited UTF-8; sort declaration keys by their canonical encoded name.
Encode every expression constructor, except binder display names and mdata
(source position etc.). Retain binder visibility and de Bruijn positions;
normalize universe parameter names by declaration order. Include declaration
kind, type, universe arity, definition and opaque values where available,
constructors, inductive metadata and recursor rules. Include referenced
instances as ordinary constants; notation and comments are not kernel objects.
Theorem dependency bodies are deliberately excluded, but their statements and
the types/definitions they depend on are retained. Proof expressions embedded
in non-theorem definitions are conservatively retained; changing a proof here
can cause a false positive. Axiom statements retained; proof audit is separate.
Do not erase free global names (including generated/private names); an unstable
name can cause a false positive, better than conflating distinct declarations.
No dependence on file traversal order; unresolved constants, metavariables,
or unrecognized cases must cause STOP. Full closure includes core, not merely
LoomE3/Shelf. External SHA-256 of canonical bytes, not Lean's 64-bit hash. Exact
syntactic dependency pin, NOT semantic equivalence, NOT a proof of nonvacuity.
Version scope Lean 4.34.0; no cross-version guarantee.

R1 clarification before fingerprint runs: serialize reducibility-hint category but
not elaborator-assigned regular height (not logical content); names encode their
string/number components distinctly. Closure edges include expression constants,
projection structure names, mutual groups, constructors, recursor rule
constructors. Do not include unrelated recursors or instances; only those
reachable via typed kernel constant metadata. Hash each distinct record once
with SHA-256; root hash includes sorted canonical names and record SHA-256s,
with a domain/version label and root name. Count definition/opaque declarations
and total closure entries separately. A theorem-proof replacement may alter
generated ancillary declarations, but only reached ones matter.
