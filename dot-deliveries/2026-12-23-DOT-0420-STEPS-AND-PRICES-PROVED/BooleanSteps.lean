import Counts
namespace Digit

-- Descending width scan: every recursive call records the very index visited.
-- R=0 is an unused mathematical sentinel; admitted R≥1.
def widthTrace (f : Nat → Bool) : Nat → Nat × List Nat
  | 0 => (1,[])
  | 1 => (1,[0])
  | r+2 =>
    if f (r+1) then (r+2,[r+1])
    else let z := widthTrace f (r+1); (z.1,(r+1)::z.2)

theorem widthTrace_facts (f : Nat → Bool) (R : Nat) (hr : 0<R) :
    let z := widthTrace f R
    1≤z.1 ∧ z.1≤R ∧ z.1+z.2.length=R+1 ∧
    (1<z.1 → f (z.1-1)=true) ∧
    (∀ i, z.1≤i → i<R → f i=false) ∧
    (∀ i, i ∈ z.2 → i<R) := by
  induction R with
  | zero => omega
  | succ r ih =>
    cases r with
    | zero =>
      change 1≤1 ∧ 1≤1 ∧ 1+1=1+1 ∧ (1<1→f (1-1)=true) ∧
        (∀ i, 1≤i→i<1→f i=false) ∧ (∀ i : Nat, i∈[0]→i<1)
      refine ⟨by omega,by omega,by omega,by omega,?_,?_⟩
      · intro i h hi; omega
      · intro i hi; simp at hi; omega
    | succ r =>
      cases he : f (r+1) with
      | true =>
        have hrun : widthTrace f (r+1+1)=(r+1+1,[r+1]) := by simp [widthTrace,he]
        rw [hrun]
        simp only [Prod.fst,Prod.snd,List.length_cons,List.length_nil]
        refine ⟨by omega,by omega,?_,?_,?_,?_⟩
        · trivial
        · intro h; simpa using he
        · intro i h hi; omega
        · intro i h; simp at h; omega
      | false =>
        have h := ih (by omega)
        rw [widthTrace]
        simp only [he,if_false,Prod.fst,Prod.snd,List.length_cons]
        rcases h with ⟨h1,h2,h3,h4,h5,h6⟩
        refine ⟨h1,by omega,by omega,h4,?_,?_⟩
        · intro i hi hj
          by_cases h : i=r+1
          · simpa [h] using he
          · exact h5 i hi (by omega)
        · intro i hi
          simp only [List.mem_cons] at hi
          rcases hi with he|he
          · omega
          · have hh := h6 i he
            omega

-- Increasing emissions; result carries the actual visited indices.
def emitTrace (f : Nat → Bool) (i : Nat) : Nat → List Bool × List Nat
  | 0 => ([],[])
  | r+1 =>
    let z := emitTrace f (i+1) r
    (f i::z.1,i::z.2)
theorem emitTrace_scan (f : Nat → Bool) (i n : Nat) :
    (emitTrace f i n).1 = scan (fun j => f (i+j)) n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    simp only [emitTrace,scan,Nat.add_zero,ih]
    congr 2
    funext j
    rw [Nat.add_assoc,Nat.add_comm 1 j]
theorem emitTrace_count (f : Nat → Bool) (i n : Nat) :
    (emitTrace f i n).2.length=n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih => simp [emitTrace,ih]
theorem emitTrace_bound (f : Nat → Bool) (i n : Nat) :
    ∀ j, j ∈ (emitTrace f i n).2 → i≤j ∧ j<i+n := by
  induction n generalizing i with
  | zero => simp [emitTrace]
  | succ n ih =>
    intro j hj
    simp only [emitTrace,List.mem_cons] at hj
    rcases hj with h|h
    · omega
    · have hh:=ih (i+1) j h
      omega

theorem scan_normal (f : Nat → Bool) (n : Nat) (hn : 0<n)
    (ht : f (n-1)=true) : Normal (scan f n) := by
  induction n generalizing f with
  | zero => omega
  | succ n ih =>
    cases n with
    | zero =>
      simp [scan] at ht ⊢
      rw [ht];exact Normal.last
    | succ n =>
      have h := ih (fun i => f (i+1)) (by omega) (by simpa using ht)
      change Normal (f 0 :: scan (fun i => f (i+1)) (n+1))
      simp only [scan] at h ⊢
      exact Normal.cons _ _ _ h

theorem scan_canonical (f : Nat → Bool) (n : Nat) (hn : 0<n)
    (ht : 1<n → f (n-1)=true) : Canonical (scan f n) := by
  by_cases h : 1<n
  · exact Or.inr ⟨by intro he; have hh:=scan_len f n; rw [he] at hh; simp at hh; omega,scan_normal f n hn (ht h)⟩
  · have he : n=1 := by omega
    subst n
    cases hh : f 0
    · exact Or.inl (by simp [scan,hh])
    · exact Or.inr ⟨by simp [scan,hh],by simp only [scan,hh]; exact Normal.last⟩

-- Actual two phases: choose c, then write exactly c bits.
def booleanRun (f : Bool → Bool → Bool) (R : Nat) (x y : List Bool) :
    List Bool × (List Nat × List Nat) :=
  let g := fun i => f (read x i) (read y i)
  let s := widthTrace g R
  let e := emitTrace g 0 s.1
  (e.1,(s.2,e.2))
def runCount (r : List Bool × (List Nat × List Nat)) := r.2.1.length+r.2.2.length
def gammaTight (R : Nat) := R+1
def gammaDraft (a b : Nat) := 2*(max a b+1)

theorem boolean_run (f : Bool → Bool → Bool) (R : Nat) (x y : List Bool)
    (hr : 0<R) :
    (booleanRun f R x y).1=boolean f R x y ∧
    runCount (booleanRun f R x y)=gammaTight R ∧
    (booleanRun f R x y).1.length≤R ∧
    (∀ i, i ∈ (booleanRun f R x y).2.1 → i<R) ∧
    (∀ i, i ∈ (booleanRun f R x y).2.2 → i<(booleanRun f R x y).1.length) := by
  let g:=fun i => f (read x i) (read y i)
  let s:=widthTrace g R
  have h:=widthTrace_facts g R hr
  change 1≤s.1 ∧ s.1≤R ∧ s.1+s.2.length=R+1 ∧ (1<s.1→g (s.1-1)=true) ∧ (∀ i,s.1≤i→i<R→g i=false) ∧ (∀ i,i∈s.2→i<R) at h
  rcases h with ⟨hpos,hroom,hcount,htop,habove,hsbound⟩
  have he : (emitTrace g 0 s.1).1=scan g s.1 := by simpa using emitTrace_scan g 0 s.1
  have hlen : (emitTrace g 0 s.1).1.length=s.1 := by rw [he,scan_len]
  have hcanon:=scan_canonical g s.1 (by omega) htop
  have hv : value (scan g s.1)=value (scan g R) := by
    apply Nat.eq_of_testBit_eq; intro i
    rw [←read_bit,←read_bit]
    by_cases hi : i<s.1
    · rw [read_scan _ _ _ hi,read_scan _ _ _ (by omega : i<R)]
    · rw [read_far _ _ (by rw [scan_len];omega)]
      by_cases hR : i<R
      · rw [read_scan _ _ _ hR,habove i (by omega) hR]
      · rw [read_far _ _ (by rw [scan_len];omega)]
  unfold booleanRun runCount gammaTight boolean
  change (emitTrace g 0 s.1).1=canon (scan g R) ∧ s.2.length+(emitTrace g 0 s.1).2.length=R+1 ∧
    (emitTrace g 0 s.1).1.length≤R ∧ (∀ i,i∈s.2 → i<R) ∧
    (∀ i,i∈(emitTrace g 0 s.1).2 → i<(emitTrace g 0 s.1).1.length)
  refine ⟨?_,?_,by omega,hsbound,?_⟩
  · rw [he]
    apply canonical_inj hcanon (canon_normal _)
    rw [canon_value,hv]
  · rw [emitTrace_count];omega
  · intro i hi
    have h:=emitTrace_bound g 0 s.1 i hi
    omega

def andRun (x y : List Bool) := booleanRun (· && ·) (min x.length y.length) x y
def orRun (x y : List Bool) := booleanRun (· || ·) (max x.length y.length) x y
def xorRun (x y : List Bool) := booleanRun Bool.xor (max x.length y.length) x y

theorem and_run (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    (andRun x y).1=band x y ∧ runCount (andRun x y)=gammaTight (min x.length y.length) ∧
    runCount (andRun x y)≤gammaDraft x.length y.length := by
  have ha:=canonical_minwidth hx
  have hb:=canonical_minwidth hy
  have h:=boolean_run (· && ·) (min x.length y.length) x y (by omega)
  refine ⟨h.1,h.2.1,?_⟩
  unfold andRun
  rw [h.2.1]; unfold gammaTight gammaDraft;omega
theorem or_run (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    (orRun x y).1=bor x y ∧ runCount (orRun x y)=gammaTight (max x.length y.length) ∧
    runCount (orRun x y)≤gammaDraft x.length y.length := by
  have ha:=canonical_minwidth hx
  have hb:=canonical_minwidth hy
  have h:=boolean_run (· || ·) (max x.length y.length) x y (by omega)
  refine ⟨h.1,h.2.1,?_⟩
  unfold orRun
  rw [h.2.1]; unfold gammaTight gammaDraft;omega
theorem xor_run (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    (xorRun x y).1=bxor x y ∧ runCount (xorRun x y)=gammaTight (max x.length y.length) ∧
    runCount (xorRun x y)≤gammaDraft x.length y.length := by
  have ha:=canonical_minwidth hx
  have hb:=canonical_minwidth hy
  have h:=boolean_run Bool.xor (max x.length y.length) x y (by omega)
  refine ⟨h.1,h.2.1,?_⟩
  unfold xorRun
  rw [h.2.1]; unfold gammaTight gammaDraft;omega
end Digit
