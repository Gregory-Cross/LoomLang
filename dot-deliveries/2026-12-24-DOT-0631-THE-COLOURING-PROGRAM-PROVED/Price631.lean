import Shelf4.Meaning
import LoomE4.Width

namespace LoomE4
namespace ColourPrice631

-- Explicitly index the bound Shelf4 value derivations by their compositional quote.
inductive Priced (P : Program) : Control → Value → Pair → Prop where
  | ret {v} : Priced P (.ret v) v ⟨0,0⟩
  | enter {x v p} : Priced P (.transfer P.entry [x]) v p → Priced P (.enter x) v (entryQuote.price + p)
  | loc {env s i v} : env[i]? = some v → Priced P (.eval env (.loc s i)) v localQuote.price
  | lit {env s v} : Priced P (.eval env (.lit s v)) v literalQuote.price
  | letIn {env s a b w v p q} : Priced P (.eval env a) w p → Priced P (.eval (w :: env) b) v q →
      Priced P (.eval env (.letIn s a b)) v (p+q)
  | call {env s f es v p} : Priced P (.obtain env s (.call f) [] es) v p → Priced P (.eval env (.call s f es)) v p
  | tup {env s es v p} : Priced P (.obtain env s .tup [] es) v p → Priced P (.eval env (.tup s es)) v p
  | cas {env s c j e v p} : Priced P (.obtain env s (.cas c j) [] [e]) v p → Priced P (.eval env (.cas s c j e)) v p
  | prim {env s op l r v p} : Priced P (.obtain env s (.prim op) [] [l, r]) v p → Priced P (.eval env (.prim s op l r)) v p
  | len {env s t v p} : Priced P (.obtain env s .len [] [t]) v p → Priced P (.eval env (.len s t)) v p
  | get {env s t i v p} : Priced P (.obtain env s .get [] [t, i]) v p → Priced P (.eval env (.get s t i)) v p
  | caseOf {env s e c arms els w next v p q} : Priced P (.eval env e) w p → analyse env c arms els w = some next →
      Priced P next v q → Priced P (.eval env (.caseOf s e c arms els)) v (p+q)
  | child {env s op done e es w v p q} : Priced P (.eval env e) w p → Priced P (.obtain env s op (done ++ [w]) es) v q →
      Priced P (.obtain env s op done (e :: es)) v (p+q)
  | event {env s op done q c v p} : op.event done = some (q, c) → Priced P c v p →
      Priced P (.obtain env s op done []) v (q.price+p)
  | plain {f vs d e v p} : P.defs[f]? = some d → d.body = .plain e → Priced P (.eval vs e) v p → Priced P (.transfer f vs) v p
  | ruled {f vs d rs bs e v p} : P.defs[f]? = some d → d.body = .ruled rs → firstMatch rs vs = some (bs, e) →
      Priced P (.eval bs e) v p → Priced P (.transfer f vs) v p

theorem gives_to_priced {P c v} (h : Gives P c v) : ∃ p, Priced P c v p := by
  induction h with
  | ret => exact ⟨_, .ret⟩
  | enter _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_, .enter hp⟩
  | loc h => exact ⟨_, .loc h⟩
  | lit => exact ⟨_,.lit⟩
  | letIn _ _ ih₁ ih₂ =>
    obtain ⟨_,h₁⟩ := ih₁
    obtain ⟨_,h₂⟩ := ih₂
    exact ⟨_,.letIn h₁ h₂⟩
  | call _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_,.call hp⟩
  | tup _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_,.tup hp⟩
  | cas _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_,.cas hp⟩
  | prim _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_,.prim hp⟩
  | len _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_,.len hp⟩
  | get _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_,.get hp⟩
  | caseOf _ ha _ ih₁ ih₂ =>
    obtain ⟨_,h₁⟩ := ih₁
    obtain ⟨_,h₂⟩ := ih₂
    exact ⟨_, .caseOf h₁ ha h₂⟩
  | child _ _ ih₁ ih₂ =>
    obtain ⟨_,h₁⟩ := ih₁
    obtain ⟨_,h₂⟩ := ih₂
    exact ⟨_, .child h₁ h₂⟩
  | event h _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_,.event h hp⟩
  | plain hd hb _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_,.plain hd hb hp⟩
  | ruled hd hb hm _ ih => obtain ⟨_,hp⟩ := ih; exact ⟨_,.ruled hd hb hm hp⟩

-- This is a strengthened Gives.reach with its price index retained.
theorem priced_reach {P c v p} (h : Priced P c v p) :
    ∀ k b t, ∃ t', Reach P none ⟨c,k,b+p,t⟩ ⟨.ret v,k,b,t'⟩ := by
  have paid {c c' v s q p} (hp : ∀ k, plan P c k = .pay s q c' k)
      (h : ∀ k b t, ∃ t', Reach P none ⟨c',k,b+p,t⟩ ⟨.ret v,k,b,t'⟩) :
      ∀ k b t, ∃ t', Reach P none ⟨c,k,b+(q.price+p),t⟩ ⟨.ret v,k,b,t'⟩ := by
    intro k b t
    obtain ⟨t₁,h₁⟩ := reach_paid (b := b+p) (t := t) (hp k)
    obtain ⟨t₂,h₂⟩ := h k b t₁
    exact ⟨t₂, by rw [Pair.split]; exact h₁.trans h₂⟩
  have moved {c c' v p} (hp : ∀ k, plan P c k = .move c' k)
      (h : ∀ k b t, ∃ t', Reach P none ⟨c',k,b+p,t⟩ ⟨.ret v,k,b,t'⟩) :
      ∀ k b t, ∃ t', Reach P none ⟨c,k,b+p,t⟩ ⟨.ret v,k,b,t'⟩ :=
    fun k b t => (h k b t).imp fun _ h => reach_move (hp k) h
  have two {c c₁ c₂ f w v p q} (hp : ∀ k, plan P c k = .move c₁ (f::k))
      (hf : ∀ k, plan P (.ret w) (f::k) = .move c₂ k)
      (h₁ : ∀ k b t, ∃ t', Reach P none ⟨c₁,k,b+p,t⟩ ⟨.ret w,k,b,t'⟩)
      (h₂ : ∀ k b t, ∃ t', Reach P none ⟨c₂,k,b+q,t⟩ ⟨.ret v,k,b,t'⟩) :
      ∀ k b t, ∃ t', Reach P none ⟨c,k,b+(p+q),t⟩ ⟨.ret v,k,b,t'⟩ := by
    intro k b t
    obtain ⟨t₁,r₁⟩ := h₁ (f::k) (b+q) t
    obtain ⟨t₂,r₂⟩ := h₂ k b t₁
    exact ⟨t₂, by rw [Pair.split]; exact reach_move (hp k) (r₁.trans (reach_move (hf k) r₂))⟩
  have here {v} : ∀ k b t, ∃ t', Reach P none ⟨.ret v,k,b+⟨0,0⟩,t⟩ ⟨.ret v,k,b,t'⟩ :=
    fun _ _ t => ⟨t,.refl _⟩
  induction h with
  | ret => exact here
  | enter _ ih => exact paid (fun _ => rfl) ih
  | loc h => exact paid (q := localQuote) (fun _ => by simp only [plan,h];rfl) here
  | @lit env s v => exact paid (c := .eval env (.lit s v)) (c' := .ret v) (s := s) (q := literalQuote) (fun _ => rfl) here
  | letIn _ _ ih₁ ih₂ => exact two (fun _ => rfl) (fun _ => rfl) ih₁ ih₂
  | caseOf _ ha _ ih₁ ih₂ => exact two (fun _ => rfl) (fun _ => by simp only [plan,ha]) ih₁ ih₂
  | child _ _ ih₁ ih₂ => exact two (fun _ => rfl) (fun _ => rfl) ih₁ ih₂
  | event h _ ih => exact paid (fun _ => by simp only [plan,h];rfl) ih
  | plain hd hb _ ih => exact moved (fun _ => by simp only [plan,hd,hb]) ih
  | ruled hd hb hm _ ih => exact moved (fun _ => by simp only [plan,hd,hb,hm]) ih
  | _ => exact moved (fun _ => rfl) (by assumption)

theorem priced_returns {P x v p} (h : Priced P (.enter x) v p) : Returns P x v p := by
  obtain ⟨t,hr⟩ := priced_reach h [] ⟨0,0⟩ []
  have hrun : Runs P none x (⟨0,0⟩ + p) ⟨.returned v,⟨0,0⟩,t⟩ := ⟨_,hr,rfl⟩
  have eqp : total t = p := by
    have h := account hrun
    exact Pair.ext' (by simp at h; omega) (by simp at h; omega)
  rw [←eqp]
  exact behaves_of_finished hrun rfl

theorem priced_amount_unique {P x v v' p p'}
    (h : Priced P (.enter x) v p) (h' : Priced P (.enter x) v' p') : v = v' ∧ p=p' :=
  Returns.unique (priced_returns h) (priced_returns h')

-- Per-event envelopes of the actual E4 quotes under header width hypotheses.
def cmpBound (l : Nat) : Nat := 4*l+4+4*bits (4*l+4)
def subBound (l : Nat) : Nat := 5*l+4*bits (4*l+4)+2
def shrBound (r l : Nat) : Nat := 3*r+2*l+4*bits (2*(r+2))
def andBound (r : Nat) : Nat := r+4+4*bits (2*(r+3))

theorem cmp_bound {x y l : Nat} (hx : bits x ≤ l) (hy : bits y ≤ l) :
    (compareQuote x y).work ≤ cmpBound l ∧ (compareQuote x y).cons ≤ 2 := by
  have hp : pw (bits x) (bits y) ≤ bits (4*l+4) := bits_mono (by omega)
  have hm : max (bits x) (bits y) ≤ l := by omega
  unfold compareQuote cmpBound
  dsimp only
  split <;> simp only [Quote.known] <;> omega

theorem sub_bound {x y l : Nat} (hx : bits x ≤ l) (hy : bits y ≤ l) :
    (subQuote x y).work ≤ subBound l ∧ (subQuote x y).cons ≤ l := by
  have hp : pw (bits x) (bits y) ≤ bits (4*l+4) := bits_mono (by omega)
  have hm : max (bits x) (bits y) ≤ l := by omega
  have hc := bits_mono (Nat.sub_le x y)
  unfold subQuote subBound
  dsimp only
  omega

theorem shr_bound {x y r l : Nat} (hx : bits x ≤ r) (hy : bits y ≤ l) :
    (shrQuote x y).work ≤ shrBound r l ∧ (shrQuote x y).cons ≤ r := by
  have hr : 1≤r := Nat.le_trans (bits_pos x) hx
  have hp : bits (2*(bits x+2)) ≤ bits (2*(r+2)) := bits_mono (by omega)
  have hR : max 1 (bits x - leastOf (bits y)) ≤ r := by omega
  unfold shrQuote shrBound
  dsimp only
  split <;> omega

theorem and_one_bound {x r : Nat} (hx : bits x ≤ r) :
    (andQuote x 1).work ≤ andBound r ∧ (andQuote x 1).cons ≤ 1 := by
  have he : bits 1 = 1 := by decide
  have hp : pw (bits x) (bits 1) ≤ bits (2*(r+3)) := bits_mono (by omega)
  have hc := (and_range x 1).2
  unfold andQuote andBound bitSteps
  dsimp only
  rw [he] at hp hc ⊢
  omega

theorem get_inside_bound {xs : List Value} {i l : Nat} (hi : bits i ≤ l) (h : i<xs.length) :
    (getEvent (.tuple xs) (.nat i)).1.work ≤ 2+l ∧
    (getEvent (.tuple xs) (.nat i)).1.cons = 0 := by
  simp [getEvent, List.getElem?_eq_getElem h, Quote.known]
  omega

theorem tuple_len_bound {xs : List Value} {l : Nat} (h : bits xs.length ≤ l) :
    (lengthEvent (.tuple xs)).1.work ≤ 1+l ∧ (lengthEvent (.tuple xs)).1.cons ≤ l := by
  simp [lengthEvent, Quote.known,h]

-- The actual row self-comparison proves any n,k-only bound on unbounded malformed payloads impossible.
theorem unbounded_row_quote (W : Nat) :
    W < (compareQuote (2^(W+1)) (2^(W+1))).work := by
  have hb : W+1 < bits (2^(W+1)) := lt_bits_of_two_pow_le (Nat.le_refl _)
  simp [compareQuote,Quote.known]
  omega

inductive Tag where
  | unit | get | len | cmp | rowCmp | sub | shr | band
deriving DecidableEq

def eventCount (i : Tag) : List (Tag × Pair) → Nat
  | [] => 0
  | (j,_)::xs => (if i=j then 1 else 0) + eventCount i xs

def debitSum : List (Tag × Pair) → Pair
  | [] => ⟨0,0⟩
  | (_,p)::xs => p + debitSum xs

def scaleBill (m : Nat) (p : Pair) : Pair := ⟨m*p.W,m*p.C⟩

def allowanceSum (c : Tag → Nat) (q : Tag → Pair) : Pair :=
  scaleBill (c .unit) (q .unit) +
  scaleBill (c .get) (q .get) +
  scaleBill (c .len) (q .len) +
  scaleBill (c .cmp) (q .cmp) +
  scaleBill (c .rowCmp) (q .rowCmp) +
  scaleBill (c .sub) (q .sub) +
  scaleBill (c .shr) (q .shr) +
  scaleBill (c .band) (q .band)

theorem allowance_cons (q : Tag → Pair) (a : Tag × Pair) (xs : List (Tag × Pair)) :
    allowanceSum (fun j => eventCount j (a::xs)) q =
    q a.1 + allowanceSum (fun j => eventCount j xs) q := by
  obtain ⟨i,p⟩ := a
  apply Pair.ext'
  all_goals cases i <;> simp [allowanceSum, eventCount, scaleBill, Nat.add_mul] <;> omega

theorem sum_bound (q : Tag → Pair) (xs : List (Tag × Pair))
    (h : ∀ a ∈ xs, a.2 ≤ q a.1) :
    debitSum xs ≤ allowanceSum (fun j => eventCount j xs) q := by
  induction xs with
  | nil => simp [debitSum, allowanceSum, eventCount, scaleBill, Pair.le_def]
  | cons a xs ih =>
    rw [allowance_cons]
    have ha := h a (by simp)
    have hs := ih (fun b hb => h b (by exact List.mem_cons_of_mem _ hb))
    rcases ha with ⟨haW,haC⟩
    rcases hs with ⟨hsW,hsC⟩
    simp [debitSum, Pair.le_def]
    omega

theorem counts_bound (c d : Tag → Nat) (q : Tag → Pair) (h : ∀ i, c i ≤ d i) :
    allowanceSum c q ≤ allowanceSum d q := by
  have hp (i : Tag) := Nat.mul_le_mul_right (q i).W (h i)
  have hq (i : Tag) := Nat.mul_le_mul_right (q i).C (h i)
  have hp₁ := hp .unit; have hq₁ := hq .unit
  have hp₂ := hp .get; have hq₂ := hq .get
  have hp₃ := hp .len; have hq₃ := hq .len
  have hp₄ := hp .cmp; have hq₄ := hq .cmp
  have hp₅ := hp .rowCmp; have hq₅ := hq .rowCmp
  have hp₆ := hp .sub; have hq₆ := hq .sub
  have hp₇ := hp .shr; have hq₇ := hq .shr
  have hp₈ := hp .band; have hq₈ := hq .band
  simp [allowanceSum,scaleBill,Pair.le_def]
  omega

theorem allowance_bounds_sum {xs : List (Tag × Pair)} {q : Tag → Pair} {c : Tag → Nat}
    (h : ∀ a ∈ xs, a.2 ≤ q a.1) (hc : ∀ j, eventCount j xs ≤ c j) :
    debitSum xs ≤ allowanceSum c q := by
  have s := sum_bound q xs h
  have t := counts_bound _ _ q hc
  exact ⟨Nat.le_trans s.1 t.1, Nat.le_trans s.2 t.2⟩

def nKCounts (n k : Nat) (i : Tag) : Nat :=
  let A := n*(n-1)/2
  let B := k*(k-1)/2
  match i with
  | .unit => 115+105*n+42*k+66*A+33*B
  | .get => 5+5*n+k+5*A+3*B
  | .len => 4
  | .cmp => 31+21*n+9*k+9*A+5*B
  | .rowCmp => n
  | .sub => 4*n+2*k+2*A+B
  | .shr => 2*n+3*A+B
  | .band => n+3*A+B

def nKTariffs (n : Nat) (i : Tag) : Pair :=
  let r := max 1 n
  let l := bits (max 5 n)
  match i with
  | .unit => ⟨1,0⟩
  | .get => ⟨2+l,0⟩
  | .len => ⟨1+l,l⟩
  | .cmp => ⟨cmpBound l,2⟩
  | .rowCmp => ⟨cmpBound r,2⟩
  | .sub => ⟨subBound l,l⟩
  | .shr => ⟨shrBound r l,r⟩
  | .band => ⟨andBound r,1⟩

def nKGrant (n k : Nat) : Pair := allowanceSum (nKCounts n k) (nKTariffs n)

-- The counted and width-bounded exact trace owes these two premises.
theorem nK_grant_returns {P x v p xs n k} (h : Priced P (.enter x) v p)
    (hs : debitSum xs = p)
    (ht : ∀ a ∈ xs, a.2 ≤ nKTariffs n a.1)
    (hc : ∀ i, eventCount i xs ≤ nKCounts n k i) :
    ∃ o, Runs P none x (nKGrant n k) o ∧ o.result = .returned v ∧ total o.trace = p := by
  have hb : p ≤ nKGrant n k := hs ▸ allowance_bounds_sum ht hc
  obtain ⟨o,ho,_,hgood,_⟩ := priced_returns h (nKGrant n k)
  have ⟨hr,hp,_⟩ := hgood hb
  exact ⟨o,ho,hr,hp⟩

theorem examples_match : nKGrant 0 0 = ⟨1272,74⟩ ∧
    nKGrant 3 3 = ⟨8982,494⟩ ∧ nKGrant 12 3 = ⟨76096,5547⟩ := by decide

#print axioms nK_grant_returns
#print axioms examples_match

#print axioms unbounded_row_quote
#print axioms allowance_bounds_sum

#print axioms gives_to_priced
#print axioms priced_reach
#print axioms priced_returns
#print axioms priced_amount_unique
#print axioms cmp_bound
#print axioms sub_bound
#print axioms shr_bound
#print axioms and_one_bound
#print axioms get_inside_bound
#print axioms tuple_len_bound

end ColourPrice631
end LoomE4
