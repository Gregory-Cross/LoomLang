import E4Core
namespace LoomE4
open LoomE3
theorem width_agrees (n : Nat) : bits n = LoomSchedule.width n := by
  cases n <;> simp [bits,LoomSchedule.width]

theorem original_schedule_theorem (D : Names.Catalogue) (P : Program) (σ : Schedule)
    (input : Value) (k : Pair) (p : Policy) (x y : V) (h : Hook) :
    run4 D (.old P) σ input k p x y h = .old (Names.newRun D P σ input k) :=
  old_preserved D P σ input k p x y h

theorem no_quote_on_early_hook (p : Policy) (op : Op) (x y : V) (b : Pair) (k : Nat) :
    let r := transaction p op x y b k .beforeQuote
    r.phases = [] ∧ r.requested = (none,none) ∧ r.debit = ⟨0,0⟩ ∧
    r.settled = b ∧ r.nextName=k ∧ r.forms=[] := by
  simp [transaction]

theorem certificate_no_quote (p : Policy) (op : Op) (x y : Header) (W : Nat)
    (h : certified op x y W = true) : quote p op x y W = none := by
  unfold certified at h
  simp at h
  rcases h with ⟨⟨⟨hx,hy⟩,hop⟩,hb⟩
  simp [quote,certified,hx,hy,hop,hb]

theorem euclidean_model (x y : Nat) (hy : 0<y) :
    ∃ q r, answer .divmod x y = .tuple [.nat q,.nat r] ∧ x=y*q+r ∧ r<y := by
  exact ⟨x/y,x%y,rfl,(Nat.div_add_mod x y).symm,Nat.mod_lt x hy⟩
theorem zero_model (x : Nat) : answer .divmod x 0 = .tuple [.nat 0,.nat x] := by
  simp [answer,LoomSchedule.mathematical]

-- Fresh role-order names and zero reuse are exact at mathematical publication.
theorem positive_division_names (x y k : Nat) (a b : String) (hy : y ≠ 0) :
    (publication .divmod (V.nat a x) (V.nat b y) k).1.ref = name (k+2) ∧
    (publication .divmod (V.nat a x) (V.nat b y) k).1.slots = [name k,name (k+1)] ∧
    (publication .divmod (V.nat a x) (V.nat b y) k).2.length = 3 := by
  simp [publication,V.nat,hy]
theorem zero_division_names (x k : Nat) (a b : String) :
    (publication .divmod (V.nat a x) (V.nat b 0) k).1.ref = name k ∧
    (publication .divmod (V.nat a x) (V.nat b 0) k).1.slots = ["canonical:natural-zero",a] ∧
    (publication .divmod (V.nat a x) (V.nat b 0) k).2.length=1 := by
  simp [publication,V.nat]

-- Shared gamma function used by every successfully priced natural row.
-- This theorem is independent of construction/value computation.
theorem quote_gamma (pol : Policy) (op : Op) (x y W : Nat) (q : Price)
    (h : quote pol op (header (.nat x)) (header (.nat y)) W = some q) :
      q.gamma = LoomSchedule.gamma pol op (LoomSchedule.width x) (LoomSchedule.width y) (y==0) := by
  cases op <;> simp [quote,header,width_agrees] at h
  case mul => rcases h with ⟨_,rfl⟩;rfl
  case divmod =>
    rcases h with ⟨_,h⟩
    split at h
    · subst q; rfl
    · split at h <;> subst q <;> rfl
  case shl => rcases h with ⟨_,rfl⟩;rfl
  case shr => rcases h with ⟨_,h⟩;split at h <;> subst q <;> rfl
  case band => rcases h with ⟨_,rfl⟩;rfl
  case bor => rcases h with ⟨_,rfl⟩;rfl
  case bxor => rcases h with ⟨_,rfl⟩;rfl

theorem transaction_account (pol : Policy) (op : Op) (x y : V) (b : Pair) (k : Nat) (hook : Hook) :
    let r := transaction pol op x y b k hook
    r.settled.W+r.debit.W=b.W ∧ r.settled.C+r.debit.C=b.C := by
  by_cases hh : hook = .beforeQuote
  · simp [transaction,hh]
  · cases hq : quote pol op (header x.content) (header y.content) b.W with
    | none => simp [transaction,hh,hq]
    | some q =>
      by_cases hw : b.W < q.work
      · simp [transaction,hh,hq,hw]
        repeat' (first | (split <;> try simp_all) | omega)
      · simp [transaction,hh,hq,hw]
        repeat' (first | (split <;> try simp_all) | omega)

theorem transaction_name_account (pol : Policy) (op : Op) (x y : V) (b : Pair) (k : Nat) (hook : Hook) :
    let r := transaction pol op x y b k hook
    r.nextName = k + r.forms.length := by
  by_cases hh : hook = .beforeQuote
  · simp [transaction,hh]
  · cases hq : quote pol op (header x.content) (header y.content) b.W with
    | none => simp [transaction,hh,hq]
    | some q =>
      by_cases hw : b.W < q.work
      · simp [transaction,hh,hq,hw]
        repeat' (first | (split <;> try simp_all) | omega)
      · simp [transaction,hh,hq,hw]
        repeat' (first | (split <;> try simp_all) | omega)

theorem certificate_power_bound (W b : Nat) (h : b ≥ bits W + 2) : W < 2^(b-1) := by
  by_cases hw : W=0
  · subst W; exact Nat.two_pow_pos (b-1)
  · apply (Nat.log2_lt hw).mp
    simp [bits,hw] at h
    omega

theorem no_publication_without_commit (pol : Policy) (op : Op) (x y : V) (b : Pair) (k : Nat) (hook : Hook) :
    let r := transaction pol op x y b k hook
    "Commit" ∉ r.phases → r.forms=[] ∧ r.debit=⟨0,0⟩ ∧ r.settled=b ∧ r.nextName=k := by
  by_cases hh : hook = .beforeQuote
  · simp [transaction,hh]
  · cases hq : quote pol op (header x.content) (header y.content) b.W with
    | none => simp [transaction,hh,hq]
    | some q =>
      by_cases hw : b.W < q.work
      · simp [transaction,hh,hq,hw]
        repeat' (first | (split <;> try simp_all) | omega)
      · simp [transaction,hh,hq,hw]
        repeat' (first | (split <;> try simp_all) | omega)

theorem quote_work_ge_gamma (pol : Policy) (op : Op) (x y W : Nat) (q : Price)
    (h : quote pol op (header (.nat x)) (header (.nat y)) W = some q) :
      q.gamma ≤ q.work := by
  cases op <;> simp [quote,header,width_agrees] at h
  case mul => rcases h with ⟨_,rfl⟩;simp [mkPrice]
  case divmod =>
    rcases h with ⟨_,h⟩
    split at h
    · subst q;simp [mkPrice]
    · split at h <;> subst q <;> simp [mkPrice]
  case shl => rcases h with ⟨_,rfl⟩;simp [mkPrice]
  case shr => rcases h with ⟨_,h⟩;split at h <;> subst q <;> simp [mkPrice]
  case band => rcases h with ⟨_,rfl⟩;simp [mkPrice]
  case bor => rcases h with ⟨_,rfl⟩;simp [mkPrice]
  case bxor => rcases h with ⟨_,rfl⟩;simp [mkPrice]

#print axioms old_preserved
#print axioms old_erasure
#print axioms width_agrees
#print axioms original_schedule_theorem
#print axioms no_quote_on_early_hook
#print axioms certificate_no_quote
#print axioms euclidean_model
#print axioms zero_model
#print axioms positive_division_names
#print axioms zero_division_names
#print axioms quote_gamma
#print axioms transaction_account
#print axioms transaction_name_account
#print axioms certificate_power_bound
#print axioms no_publication_without_commit
#print axioms quote_work_ge_gamma
end LoomE4
