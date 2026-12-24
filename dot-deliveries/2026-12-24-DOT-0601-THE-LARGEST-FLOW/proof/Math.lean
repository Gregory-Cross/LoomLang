import Init
namespace Flow16
structure Edge where
  u : Nat
  v : Nat
  cap : Nat
  flow : Nat
deriving DecidableEq, Repr

def sumBy (xs : List α) (f : α → Nat) : Nat := (xs.map f).sum

def outFlow (es : List Edge) (i : Nat) : Nat := sumBy es (fun e => if e.u=i then e.flow else 0)
def inFlow (es : List Edge) (i : Nat) : Nat := sumBy es (fun e => if e.v=i then e.flow else 0)
def side (cut i : Nat) : Bool := cut.testBit i
def digit (cut i : Nat) : Nat := (cut >>> i) &&& 1
theorem digit_eq (cut i : Nat) : digit cut i = if side cut i then 1 else 0 := by
  simp only [digit,side,Nat.and_one_is_mod,Nat.shiftRight_eq_div_pow,Nat.testBit_eq_decide_div_mod_eq]
  have h := Nat.mod_lt (cut/2^i) (by decide : 0<2)
  by_cases he : cut/2^i % 2 = 1
  · simp [he]
  · have hz : cut/2^i%2=0 := by omega
    simp [he,hz]
@[simp] theorem digit_one_iff (cut i : Nat) : digit cut i=1 ↔ side cut i=true := by
  rw [digit_eq]; cases side cut i <;> decide
@[simp] theorem digit_zero_iff (cut i : Nat) : digit cut i=0 ↔ side cut i=false := by
  rw [digit_eq]; cases side cut i <;> decide

def goes (cut : Nat) (e : Edge) : Bool := side cut e.u && !(side cut e.v)
def back (cut : Nat) (e : Edge) : Bool := side cut e.v && !(side cut e.u)
def cutCap (es : List Edge) (cut : Nat) : Nat := sumBy es (fun e => if goes cut e then e.cap else 0)
def crossFlow (es : List Edge) (cut : Nat) : Nat := sumBy es (fun e => if goes cut e then e.flow else 0)
def reverseFlow (es : List Edge) (cut : Nat) : Nat := sumBy es (fun e => if back cut e then e.flow else 0)
@[simp] theorem outFlow_nil (i : Nat) : outFlow [] i=0 := rfl
@[simp] theorem inFlow_nil (i : Nat) : inFlow [] i=0 := rfl
@[simp] theorem cutCap_nil (cut : Nat) : cutCap [] cut=0 := rfl
@[simp] theorem outFlow_cons (e : Edge) (es : List Edge) (i : Nat) :
    outFlow (e::es) i=(if e.u=i then e.flow else 0)+outFlow es i := rfl
@[simp] theorem inFlow_cons (e : Edge) (es : List Edge) (i : Nat) :
    inFlow (e::es) i=(if e.v=i then e.flow else 0)+inFlow es i := rfl
@[simp] theorem cutCap_cons (e : Edge) (es : List Edge) (cut : Nat) :
    cutCap (e::es) cut=(if goes cut e then e.cap else 0)+cutCap es cut := rfl


def Feasible (n s t val : Nat) (es : List Edge) : Prop :=
  (∀ e ∈ es, e.u<n ∧ e.v<n ∧ e.flow≤e.cap) ∧
  (∀ i, i<n → outFlow es i + (if i=t then val else 0) =
                    inFlow es i + (if i=s then val else 0))

def key (e : Edge) : Nat × Nat × Nat := (e.u,e.v,e.cap)
def sameNetwork (es fs : List Edge) : Prop := es.map key = fs.map key

def Optimal (n s t val : Nat) (es : List Edge) : Prop :=
  Feasible n s t val es ∧
  ∀ (v : Nat) (fs : List Edge), sameNetwork es fs → Feasible n s t v fs → v≤val

@[simp] theorem sumBy_nil (f : α → Nat) : sumBy [] f=0 := rfl
@[simp] theorem sumBy_cons (a : α) (xs : List α) (f : α → Nat) :
    sumBy (a::xs) f=f a+sumBy xs f := rfl
@[simp] theorem sumBy_zero (xs : List α) : sumBy xs (fun _ => 0)=0 := by
  induction xs <;> simp_all
theorem sumBy_congr (xs : List α) (f g : α → Nat) (h : ∀ x∈xs, f x=g x) : sumBy xs f=sumBy xs g := by
  induction xs with
  | nil => rfl
  | cons a xs ih => simp [h a (List.mem_cons_self ..),ih (fun x hx => h x (List.mem_cons_of_mem _ hx))]
theorem sumBy_mono (xs : List α) (f g : α → Nat) (h : ∀ x∈xs, f x≤g x) : sumBy xs f≤sumBy xs g := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons a xs ih =>
    simp only [sumBy_cons]
    exact Nat.add_le_add (h a (List.mem_cons_self ..)) (ih (fun x hx => h x (List.mem_cons_of_mem _ hx)))
theorem sumBy_add (xs : List α) (f g : α → Nat) :
    sumBy xs (fun x => f x+g x)=sumBy xs f+sumBy xs g := by
  induction xs with
  | nil => rfl
  | cons a xs ih => simp only [sumBy_cons,ih]; omega
theorem sumBy_append (xs ys : List α) (f : α → Nat) :
    sumBy (xs++ys) f=sumBy xs f+sumBy ys f := by
  simp [sumBy,List.map_append]

/-- The contribution of one vertex to a sum over the side of the cut. -/
theorem pulse_sum (n v val cut : Nat) :
    sumBy (List.range n) (fun i => if side cut i then (if v=i then val else 0) else 0) =
      if v<n ∧ side cut v=true then val else 0 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [List.range_succ,sumBy_append,ih]
    simp only [sumBy_cons,sumBy_nil,Nat.add_zero]
    by_cases he : v=n
    · subst v; simp
    · by_cases hl : v<n
      · have h' : v<n+1 := by omega
        simp [he,hl,h']
      · have h' : ¬ v<n+1 := by omega
        simp [he,hl,h']

def outSide (es : List Edge) (cut : Nat) : Nat := sumBy es fun e => if side cut e.u then e.flow else 0
def inSide (es : List Edge) (cut : Nat) : Nat := sumBy es fun e => if side cut e.v then e.flow else 0

theorem sum_out_side (n : Nat) (es : List Edge) (cut : Nat) (h : ∀ e∈es, e.u<n) :
    sumBy (List.range n) (fun i => if side cut i then outFlow es i else 0)=outSide es cut := by
  induction es with
  | nil => simp [outFlow,outSide]
  | cons e es ih =>
    have hu := h e (List.mem_cons_self ..)
    have ht := ih (fun a ha => h a (List.mem_cons_of_mem _ ha))
    calc
      _ = sumBy (List.range n) (fun i =>
          (if side cut i then (if e.u=i then e.flow else 0) else 0) +
          (if side cut i then outFlow es i else 0)) := by
        apply sumBy_congr
        intro i hi
        cases side cut i <;> simp [outFlow]
      _ = _ := by
        rw [sumBy_add,pulse_sum,ht]
        simp [outSide,hu]

theorem sum_in_side (n : Nat) (es : List Edge) (cut : Nat) (h : ∀ e∈es, e.v<n) :
    sumBy (List.range n) (fun i => if side cut i then inFlow es i else 0)=inSide es cut := by
  induction es with
  | nil => simp [inFlow,inSide]
  | cons e es ih =>
    have hv := h e (List.mem_cons_self ..)
    have ht := ih (fun a ha => h a (List.mem_cons_of_mem _ ha))
    calc
      _ = sumBy (List.range n) (fun i =>
          (if side cut i then (if e.v=i then e.flow else 0) else 0) +
          (if side cut i then inFlow es i else 0)) := by
        apply sumBy_congr
        intro i hi
        cases side cut i <;> simp [inFlow]
      _ = _ := by
        rw [sumBy_add,pulse_sum,ht]
        simp [inSide,hv]

/-- Each crossing is counted by its own position, and loops cancel. -/
theorem side_identity (es : List Edge) (cut : Nat) :
    outSide es cut+reverseFlow es cut=inSide es cut+crossFlow es cut := by
  unfold outSide reverseFlow inSide crossFlow
  rw [←sumBy_add,←sumBy_add]
  apply sumBy_congr
  intro e he
  unfold goes back
  cases side cut e.u <;> cases side cut e.v <;> simp

/-- Weak duality for arbitrary finite ordered directed edges. -/
theorem flow_le_cut (n s t val : Nat) (es : List Edge) (cut : Nat)
    (h : Feasible n s t val es) (hs : s<n) (ht : t<n)
    (hS : side cut s=true) (hT : side cut t=false) : val≤cutCap es cut := by
  have hsum : sumBy (List.range n) (fun i =>
      (if side cut i then outFlow es i else 0) +
      (if side cut i then (if t=i then val else 0) else 0)) =
    sumBy (List.range n) (fun i =>
      (if side cut i then inFlow es i else 0) +
      (if side cut i then (if s=i then val else 0) else 0)) := by
    apply sumBy_congr
    intro i hi
    have hi' := List.mem_range.mp hi
    have hh := h.2 i hi'
    cases sh : side cut i
    · simp
    · simpa [sh,eq_comm] using hh
  rw [sumBy_add,sumBy_add,pulse_sum,pulse_sum,sum_out_side n es cut (fun e he => (h.1 e he).1),
    sum_in_side n es cut (fun e he => (h.1 e he).2.1)] at hsum
  simp [hs,ht,hS,hT] at hsum
  have heq := side_identity es cut
  have hle : crossFlow es cut ≤ cutCap es cut := by
    unfold crossFlow cutCap
    apply sumBy_mono
    intro e he
    split
    · exact (h.1 e he).2.2
    · exact Nat.zero_le _
  omega

theorem same_cutCap (es fs : List Edge) (cut : Nat) (h : sameNetwork es fs) :
    cutCap es cut=cutCap fs cut := by
  unfold sameNetwork at h
  unfold cutCap
  let f : Nat×Nat×Nat → Nat := fun p => if side cut p.1 && !(side cut p.2.1) then p.2.2 else 0
  have h' : sumBy (es.map key) f=sumBy (fs.map key) f := congrArg (fun xs => sumBy xs f) h
  simp only [sumBy,List.map_map] at h'
  exact h'

/-- Tight feasible flow and cut is an optimality certificate: no other algorithm or
existence theorem is required. Source/sink membership itself forces s≠t. -/
theorem certificate_optimal (n s t val : Nat) (es : List Edge) (cut : Nat)
    (h : Feasible n s t val es) (hs : s<n) (ht : t<n)
    (hS : side cut s=true) (hT : side cut t=false) (hc : cutCap es cut=val) :
    Optimal n s t val es := by
  refine ⟨h,?_⟩
  intro v fs hn hf
  have hle := flow_le_cut n s t v fs cut hf hs ht hS hT
  rw [←same_cutCap es fs cut hn,hc] at hle
  exact hle

#print axioms flow_le_cut
#print axioms same_cutCap
#print axioms certificate_optimal
end Flow16
