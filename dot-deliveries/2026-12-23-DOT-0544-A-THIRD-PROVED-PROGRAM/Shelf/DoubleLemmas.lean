import Shelf.DoubleStatement
namespace LoomE3.ShelfDouble

/-- Lemma 1: two resolved field-get lets preserve arbitrary obtained values
and exact prices, including wrong-kind returns. The second tuple local is
one binder farther out. Reusable in a checker with the same unary input. -/
theorem twoFieldLets {P : Program} {x : Value} {sl sr r0 p0 i0 r1 p1 i1 : Site}
    {continuation : Expr} {v : Value} {cost : Pair}
    (h : Computes P [fieldQ x,fieldN x,x] continuation v cost) :
    Computes P [x]
      (.letIn sl (.get r0 (.loc p0 0) (.lit i0 (.nat 0)))
        (.letIn sr (.get r1 (.loc p1 1) (.lit i1 (.nat 1))) continuation))
      v (getPrice x 0 + (getPrice x 1 + cost)) :=
  computes_let (computes_get (computes_loc rfl) computes_lit)
    (computes_let (computes_get (computes_loc rfl) computes_lit) h)

/-- Lemma 2: double a local twice, compare with another local, select pooled
truth literal. For natural operands use the shared comparison lemma from
the two-program library; for wrong kinds no comparison branch runs. -/
theorem doubleEqLocals {P : Program} {env : List Value} {n q : Value}
    {sk sc sa sq1 sq2 sn sy sx : Site} {j k : Nat}
    (hq : env[j]? = some q) (hn : env[k]? = some n) :
    Computes P env
      (.caseOf sk (.prim sc .compare (.prim sa .add (.loc sq1 j) (.loc sq2 j)) (.loc sn k))
        order [(1,.lit sy yes)] (some (.lit sx no)))
      (lookAnswer n q) (lookPrice n q) := by
  have ht : Computes P env
      (.prim sc .compare (.prim sa .add (.loc sq1 j) (.loc sq2 j)) (.loc sn k))
      (primEvent .compare (primEvent .add q q).2 n).2 (testPrice n q) :=
    computes_prim (computes_prim (computes_loc hq) (computes_loc hq)) (computes_loc hn)
  cases n <;> cases q
  all_goals try exact computes_caseOf_outside ht rfl
  case nat.nat n q =>
    simpa only [lookAnswer,lookPrice,branchPrice,testPrice,sumPrice,primEvent,ite_self] using
      (ProofTools.compareEQ (s := sk) (c := sc) (yes := .lit sy yes) (no := .lit sx no)
        (computes_add (computes_loc (s := sq1) hq) (computes_loc (s := sq2) hq))
        (computes_loc (s := sn) hn) (fun _ => computes_lit) (fun _ => computes_lit))

/-- Lemma 3: bridge a Returns certificate to arbitrary-schedule successful
runs AND existential converse. This avoids repeating unique outcome,
shortage, interruption elimination, and sufficient-allowance arguments. -/
theorem returnProtocol {P : Program} {x v : Value} {p : Pair}
    (h : Returns P x v p) :
    (∀ σ k o w, Runs P σ x k o → o.result = .returned w →
      w = v ∧ total o.trace = p) ∧
    (∀ w, (∃ k o, Runs P none x k o ∧ o.result = .returned w) ↔ w = v) := by
  have sound : ∀ σ k o w, Runs P σ x k o → o.result = .returned w →
      w = v ∧ total o.trace = p := by
    intro σ k o w hr hv
    rcases runs_without_schedule hr with ⟨i,out,hi⟩|h0
    · rw [hv] at hi; cases hi
    · obtain ⟨o',ho',hu,hgood,hbad⟩ := h k
      obtain rfl := hu o h0
      by_cases hk : p ≤ k
      · have hg := hgood hk
        rw [hv] at hg
        exact ⟨End.returned.inj hg.1,hg.2.1⟩
      · obtain ⟨r,hr,_⟩ := hbad hk
        rw [hv] at hr; cases hr
  refine ⟨sound,?_⟩
  intro w
  constructor
  · rintro ⟨k,o,ho,hw⟩
    exact (sound none k o w ho hw).1
  · intro hw
    obtain ⟨o,ho,_,hg,_⟩ := h p
    exact ⟨p,o,ho,by rw [hw]; exact (hg ⟨Nat.le_refl _,Nat.le_refl _⟩).1⟩

end LoomE3.ShelfDouble
