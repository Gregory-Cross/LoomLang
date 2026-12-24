# PARTIAL — a dependency pin, not a semantic proof

SOURCE (run on Linux by Dot, Lean 4.34.0 core only). The frozen forty-change
control panel detected all 20 deliberate weakenings and reported no changes
on 20 harmless variants; the independent ten predictions all agreed.
The four families cover definition bodies, opacity, inductive constructors
and selected instances. These controls were real imported Lean modules, not
mutations of a digest string. See FIXTURES.md and the complete baseline/weak/
benign pin tables. The existential propositions remain true in each case;
the named predicate which gives them content is weakened (witness 0 is
admitted by each weak variant and not by its baseline for n=1..5, or by the
stated value under the opaque body). This is syntactic change detection, not
an automatic decision that changed meaning is weaker.

INFERENCE: the approach is worth adding after an independent review of the
baseline. It does not replace proof checking or guarantee that the meaning
was right to begin with. No second machine is available: external-host
reproducibility is NOT RUN. Scope is a fixed Lean release and canonical kernel
syntax; no arbitrary equivalence or theorem nonvacuity claim.

## Inputs and reproduction

SOURCE: all 407 staged explicit public inputs checked byte length and SHA-256.
Base c6ef29ca759246421c4fe2946d47aae9620f1528. Copy only the bound
reference/lean tree, apply named three-installs 01–08 except already present
04, in order; then named two-last-readings 09–14. Scope patch application to
reference/lean/**; non-Lean files unnecessary for fingerprint extraction.
No unstated commit-wide expansion. The original three-last-diffs a/Dump.lean
is supplied as old-dump.lean; its type/value 64-bit hash and only-project-root
record set are inspiration, not secure dependency pins. Its fixed loop fuel
can silently end early; ours traverses until no remaining frontier or fails.
Input manifests and SOURCE.sha256 bind the actual bytes. External Lean core
belongs to the official installed Lean4.34.0 toolchain, not fetched from
unlisted Loom files. No Windows or owner's PC runs.

Run prepare.sh, build.py, Names.lean (LEAN_PATH to build output), select.py,
run-main.sh and compare.py. Use one shared build slot for each subprocess,
one thread, 8 GiB virtual-memory limit, 180 seconds per build module,
240 seconds per fingerprint pass, streamed records (not stored full).
Python standard library SHA-256. Source and test scripts in this packet.
RULE.md is the frozen coverage/exclusion rule, ENCODING.md details transport.
PINS-POLICY.md answers which guards can retire.

## Limitations of the rule

SOURCE: Lean's ConstantInfo exposes type, universe parameters, definition
and opaque bodies, inductive/constructor metadata, recursor rules, quotient
kind and axiom kinds. Fingerprint.lean exhaustively matches expression and
constant constructors; projections add their structure dependency.
INFERENCE: retaining all reachable private names and embedded proof
objects is conservative, possibly costly on refactors. Ordinary theorem
proofs are omitted, but their statements appear when referenced. Changing
a private name, elaborated universe expression, binder visibility, instance
choice, mutual group or generated helper can move a root, even if the
mathematical theorem is unchanged. That mismatch is a review trigger;
not an error in the theorem. Opaque values visible through imported
environment were tested; inaccessible or missing values must not be silently
accepted as known (environment transport trust and fixed toolchain remain
premises). We do not pin arbitrary elaborator attributes, tactics, syntax
extensions, theorem proofs, compiler/runtime bytes, or external source
documents. A malicious future attacker changing both kept pins and extractor
is out of scope; independent review of those changes and build provenance is
essential.

## Additional controls

SOURCE: a new directory built precisely the same baseline CommonB, CommonA,
Fixtures in that reversed independent-module order (baseline was A,B,Fixtures).
The 20 pins matched exactly. This is a genuine second fixture build, not just
a re-sort of output. A separately frozen proof-body change replaced Or.inl rfl
with Or.inl (Eq.trans rfl rfl) in five F?1 proofs (all other source unchanged).
All 20 pins still matched, and all five raw proof diagnostic hashes changed
while the five type diagnostic hashes stayed equal. The diagnostic hashes
are Lean Expr.hash only, not the strong pins. See PROOF-EXTRA-FREEZE.md.

## Main roster result

SOURCE: all 77 library/Main modules built successfully under the final scoped
patch chain. An initial generic build driver erroneously also scheduled the
shelf checks/Audit.lean as a library module and passed the E3 root rather than
E3-shelf; Lean rejected this command before running that check. This is
preserved in build.log, and the final driver excludes checks/ from compilation.
Separate Axioms.lean then audited 3,774 theorem declarations, including
generated/private ones in imported Shelf/LoomE3 modules, with no additional
axioms, no sorryAx. The audit did not run source/JSON cross-correspondence.
Full installed/native/Windows checks NOT RUN.

SOURCE: 182 roots, both current Audit.lean named sets and all matched
documentation identifiers plus surviving old Dump names. Ambiguous suffixes
include every actual matching theorem; no arbitrary winner. Historical
LoomE3.PellWhole511.smallest and LoomE3.PellWhole516.acceptsLeast no longer
exist in the final imported tree; the surviving current ShelfPell theorem
names and ShelfProved.smallestRun are included. The first narrow E3-only
run_exactly_one probe matched its full-environment pin. Counts range
26–897 definition/opaque declarations per root and 47–1,416 total closure
entries. Kept list KEPT.txt is human-readable: theorem, SHA-256, definition
count, total count. Full fresh process, reversed import order, exact 182/182
pin lines matched (same SHA-256 of whole table:
0e40629baf6cc9164bcdea48239c395245fec4f019a192e32bb877cf4f0f4f13).
No claim of an actual second full shelf compilation order: NOT RUN because
it would consume another ~80 MB and shared build time; the separate
reversed-order fixture rebuild demonstrates only the bounded control.
Other machine: NOT RUN, no second environment authorized/available.

INFERENCE: all primary synthetic weakening and harmless cases pass; the
stronger actual roster test gives a practical kept table, not an independent
meaning review of those 182 roots. The older reviewer eight specific source
weakenings are evidence in the bound reading but were NOT RUN against this
new fingerprint; our independent 40 frozen fixtures cover four distinct
dependency mechanisms. One future priority is a code review plus replay
of those eight actual mutations (several require recompiling transitive
dependent modules), then baseline adoption by the owner.
