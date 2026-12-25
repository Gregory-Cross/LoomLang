The exact graph and grant formula were frozen before proof/replay;
all 30 forecast mathematical answers and grants stayed unchanged.
The failed proof drafts/logs are not proof dependencies.

- CORE-BUILD: initial ExactBody23 attempt adapted the plain-call
  helper but missed Classical decidability for equality of the
  oracle's argument list. R2 added the classical noncomputable
  section. Kernel soundness now PASS for both plain and ruled calls.
- Tariff R0 comparison zeta and an and-width notation error;
  R1 missed the explicit positive bit width in xor range;
  R2 all quote caps PASS.
- Rows R2 failed two outside-get quote arithmetic identities
  1+bits i+1=2+bits i; R3 proved these by congruence/omega. 
- Clauses R3 and R4 source-body simp missed choice order unfolding
  and unfolded getEvent before its actual row lookup lemma.
  R5 uses exact get/length lemmas, standard axioms PASS.
- Follows: see follows-assist/ for the independent author component.
  R0 local formula was unchanged; R1 corrected source-body simp.
  FollowsBudget B0 PASS; all actual mathematical step branches.
- Outer R5: exact ruled next/begin and actual whole main plus cap
  PASS. No change to graph.
- Steps R0: actual absent sentinel simp, theorem arguments and
  tail-cost addition needed adjustment. R1 left one local omega
  alias between folded/unfolded tailCap; R2 removed that unfolding,
  actual source step induction PASS. Whole R2 PASS; no open
  source obligations in the stated typed domain.
No failed Lean source is imported into the checked closure. Some
compiler-failure logs print sorryAx because Lean reports an error;
they are explicitly failed attempts, not accepted axioms. The
final whole theorem prints only standard axioms. 
No physical-resource caps were deliberately probed.
