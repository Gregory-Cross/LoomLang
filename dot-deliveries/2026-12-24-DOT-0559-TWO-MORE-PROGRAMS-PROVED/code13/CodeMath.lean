import Lean
namespace CodeMath

def Bit (a : Nat) := a≤1
def bitXor (a b : Nat) := if a=b then 0 else 1
def wordXor (a b : List Nat) : List Nat := List.zipWith bitXor a b
def zero (n : Nat) : List Nat := List.replicate n 0
def Good (n : Nat) (w : List Nat) : Prop := w.length=n ∧ ∀ x ∈ w, Bit x
def weight (w : List Nat) : Nat := w.sum
def bitAt (w : List Nat) (i : Nat) : Nat := w[i]?.getD 0

theorem xorBit (a b : Nat) : Bit (bitXor a b) := by unfold Bit bitXor; split <;> decide
theorem xorZero (a : Nat) (h:Bit a) : bitXor a 0=a := by unfold Bit at h; unfold bitXor; split <;> omega
theorem zeroXor (a : Nat) (h:Bit a) : bitXor 0 a=a := by unfold Bit at h; unfold bitXor; split <;> omega
theorem bitComm (a b : Nat) : bitXor a b=bitXor b a := by unfold bitXor; by_cases h:a=b <;> simp_all [Ne.symm]
theorem bitAssoc (a b c : Nat) (ha:Bit a) (hb:Bit b) (hc:Bit c) :
    bitXor (bitXor a b) c=bitXor a (bitXor b c) := by
  unfold Bit at ha hb hc
  have ha' : a=0 ∨ a=1 := by omega
  have hb' : b=0 ∨ b=1 := by omega
  have hc' : c=0 ∨ c=1 := by omega
  rcases ha' with rfl|rfl <;> rcases hb' with rfl|rfl <;> rcases hc' with rfl|rfl <;> decide

theorem goodZero (n : Nat) : Good n (zero n) := by
  refine ⟨by simp [zero],?_⟩
  intro x hx
  have he := List.eq_of_mem_replicate (by simpa [zero] using hx)
  simp [Bit,he]

theorem goodXor {n : Nat} {a b : List Nat} (ha:Good n a) (hb:Good n b) : Good n (wordXor a b) := by
  refine ⟨by simp [wordXor,ha.1,hb.1],?_⟩
  have all : ∀ a b : List Nat, ∀ x∈wordXor a b, Bit x := by
    intro a
    induction a with
    | nil => simp [wordXor]
    | cons u a ih =>
      intro b x hx
      cases b with
      | nil => simp [wordXor] at hx
      | cons v b =>
        simp [wordXor] at hx
        rcases hx with rfl | hx
        · exact xorBit u v
        · exact ih b x hx
  exact all a b

/-- The sequential row span, with possible duplicate words. -/
inductive Span (n : Nat) (G : List (List Nat)) : Nat → List Nat → Prop where
  | zero : Span n G 0 (CodeMath.zero n)
  | skip : Span n G j w → Span n G (j+1) w
  | add : G[j]?=some r → Span n G j w → Span n G (j+1) (wordXor w r)

def rowSpan (n : Nat) (G : List (List Nat)) (w : List Nat) : Prop := Span n G G.length w

def combineAt (n : Nat) (G : List (List Nat)) (coef : List Nat) : Nat → List Nat
  | 0 => zero n
  | j+1 =>
    let w := combineAt n G coef j
    if bitAt coef j=1 then wordXor w (G[j]?.getD []) else w

theorem combineSpan {n : Nat} {G : List (List Nat)} (coef : List Nat) (j:Nat) (hj:j≤G.length) :
    Span n G j (combineAt n G coef j) := by
  induction j with
  | zero => exact .zero
  | succ j ih =>
    simp only [combineAt]
    split
    · have hh:j<G.length := by omega
      have he := List.getElem?_eq_getElem hh
      rw [he]
      exact .add he (ih (by omega))
    · exact .skip (ih (by omega))

theorem combineGood {n : Nat} {G : List (List Nat)} (hG:∀ r∈G,Good n r)
    (coef : List Nat) (j:Nat) (hj:j≤G.length) : Good n (combineAt n G coef j) := by
  induction j with
  | zero => exact goodZero n
  | succ j ih =>
    simp only [combineAt]
    split
    · have hh:j<G.length := by omega
      rw [List.getElem?_eq_getElem hh]
      exact goodXor (ih (by omega)) (hG _ (List.getElem_mem _))
    · exact ih (by omega)

theorem xorAt {n i:Nat} {a b:List Nat} (ha:Good n a) (hb:Good n b) (hi:i<n) :
    bitAt (wordXor a b) i = bitXor (bitAt a i) (bitAt b i) := by
  unfold bitAt wordXor
  rw [List.getElem?_zipWith]
  have h1 : i<a.length := by rw [ha.1]; exact hi
  have h2 : i<b.length := by rw [hb.1]; exact hi
  rw [List.getElem?_eq_getElem h1,List.getElem?_eq_getElem h2]
  rfl

theorem combineAtZeroBit {n i:Nat} (hi:i<n) (G:List (List Nat)) (coef:List Nat) :
    bitAt (combineAt n G coef 0) i=0 := by
  simp [combineAt,bitAt,zero,hi]

/-- Coverage by a finite list of lower-bound words; no distinctness requirement. -/
def Covered (n : Nat) (G : List (List Nat)) (W : List (List Nat)) (j p : Nat) : Prop :=
  ∀ w, Span n G j w → ∃ k, k<p ∧ W[k]?=some w

theorem coverZero {n : Nat} {G W : List (List Nat)} (h:W[0]?=some (zero n)) :
    Covered n G W 0 1 := by
  intro w hw
  cases hw
  exact ⟨0,by decide,h⟩

theorem coverStep {n j p : Nat} {G W : List (List Nat)} {r : List Nat}
    (hc:Covered n G W j p) (hr:G[j]?=some r)
    (hadd:∀ k<p, ∀ w, W[k]?=some w → W[p+k]?=some (wordXor w r)) :
    Covered n G W (j+1) (p+p) := by
  intro w hw
  cases hw with
  | skip h =>
    obtain ⟨k,hk,he⟩ := hc _ h
    exact ⟨k,by omega,he⟩
  | add hr' h =>
    rw [hr] at hr'
    cases hr'
    obtain ⟨k,hk,he⟩ := hc _ h
    exact ⟨p+k,by omega,hadd k hk _ he⟩

theorem minWeightFromCover {n d p:Nat} {G W : List (List Nat)} (hc:Covered n G W G.length p)
    (hl:∀ k<p, ∀ w, W[k]?=some w → 0<weight w → d≤weight w)
    (hw:∃ w, rowSpan n G w ∧ weight w=d) (_hd:0<d) :
    (∃ w,rowSpan n G w ∧ weight w=d) ∧
    (∀ w,rowSpan n G w → 0<weight w → d≤weight w) := by
  refine ⟨hw,?_⟩
  intro w h hpos
  obtain ⟨k,hk,he⟩ := hc w h
  exact hl k hk w he hpos

theorem weightZero_iff {w : List Nat} : weight w=0 ↔ ∀ a∈w,a=0 := by
  induction w with
  | nil => simp [weight]
  | cons a w ih =>
    simp only [weight,List.sum_cons] at ih ⊢
    constructor
    · intro h b hb
      rcases List.mem_cons.mp hb with rfl|hmem
      · omega
      · exact (ih.mp (by omega)) b hmem
    · intro h
      have ha := h a (by simp)
      have hw := ih.mpr (fun b hb=>h b (by simp [hb]))
      omega

theorem allZeroEq {n : Nat} {w : List Nat} (h:w.length=n) (hw:weight w=0) : w=zero n := by
  subst n
  induction w with
  | nil => rfl
  | cons a w ih =>
    have ha := weightZero_iff.mp hw a (by simp)
    have ht : weight w=0 := weightZero_iff.mpr (fun b hb=>weightZero_iff.mp hw b (List.mem_cons_of_mem _ hb))
    change a::w=0::zero w.length
    rw [ha,ih ht]
    simp [zero]

theorem zeroWeight (n:Nat) : weight (zero n)=0 := by
  apply weightZero_iff.mpr
  intro a ha
  exact List.eq_of_mem_replicate (by simpa [zero] using ha)

theorem weightPositive {n:Nat} {w:List Nat} (h:Good n w) :
    w≠zero n ↔ 0<weight w := by
  constructor
  · intro hne
    by_cases hw:weight w=0
    · exact False.elim (hne (allZeroEq h.1 hw))
    · omega
  · intro hp he
    rw [he,zeroWeight] at hp
    omega

theorem spanGood {n : Nat} {G : List (List Nat)} (hG:∀ r∈G,Good n r) {j:Nat} {w:List Nat}
    (h:Span n G j w) : Good n w := by
  induction h with
  | zero => exact goodZero n
  | skip hs ih => exact ih
  | add hr hs ih => exact goodXor ih (hG _ (List.mem_of_getElem? hr))

theorem xorSelf (a:List Nat) : wordXor a a=zero a.length := by
  induction a with
  | nil => rfl
  | cons a as ih =>
    change bitXor a a::wordXor as as=0::zero as.length
    rw [show bitXor a a=0 by simp [bitXor],ih]

theorem wordComm (a b:List Nat) : wordXor a b=wordXor b a := by
  induction a generalizing b with
  | nil => cases b <;> rfl
  | cons a as ih =>
    cases b with
    | nil => rfl
    | cons b bs =>
      change bitXor a b::wordXor as bs=bitXor b a::wordXor bs as
      rw [bitComm a b,ih]

theorem wordZero {n:Nat} {w:List Nat} (h:Good n w) : wordXor w (zero n)=w := by
  have hl := h.1
  subst n
  induction w with
  | nil => rfl
  | cons a as ih =>
    change bitXor a 0::wordXor as (zero as.length)=a::as
    have ha := h.2 a (by simp)
    rw [xorZero a ha,ih ⟨rfl,fun b hb=>h.2 b (by simp [hb])⟩]

theorem wordAssoc {n:Nat} {a b c:List Nat} (ha:Good n a) (hb:Good n b) (hc:Good n c) :
    wordXor (wordXor a b) c=wordXor a (wordXor b c) := by
  induction a generalizing n b c with
  | nil => rfl
  | cons a as ih =>
    cases b with
    | nil => rfl
    | cons b bs =>
      cases c with
      | nil => rfl
      | cons c cs =>
        change bitXor (bitXor a b) c::wordXor (wordXor as bs) cs =
          bitXor a (bitXor b c)::wordXor as (wordXor bs cs)
        have he := bitAssoc a b c (ha.2 _ (by simp)) (hb.2 _ (by simp)) (hc.2 _ (by simp))
        rw [he,ih (n:=as.length) ⟨rfl,fun x hx=>ha.2 x (by simp [hx])⟩
          ⟨by have h1:=ha.1;have h2:=hb.1; simp at h1 h2; omega,fun x hx=>hb.2 x (by simp [hx])⟩
          ⟨by have h1:=ha.1;have h2:=hc.1; simp at h1 h2; omega,fun x hx=>hc.2 x (by simp [hx])⟩]

theorem xorCancel {n:Nat} {x y r:List Nat} (hx:Good n x) (hy:Good n y) (hr:Good n r) :
    wordXor (wordXor x r) (wordXor y r)=wordXor x y := by
  rw [wordAssoc hx hr (goodXor hy hr),←wordAssoc hr hy hr,wordComm r y,wordAssoc hy hr hr,xorSelf,hr.1,wordZero hy]

#print axioms combineSpan
#print axioms coverStep
#print axioms minWeightFromCover
end CodeMath
