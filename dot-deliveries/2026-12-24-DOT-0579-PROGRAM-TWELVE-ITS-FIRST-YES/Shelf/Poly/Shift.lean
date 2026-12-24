import Shelf.Poly.MathGauss
import Shelf.Poly.IntListMath
namespace LoomE3.Poly12.MathGauss
open LoomE3.Poly12.IntList

def addS : List Int → List Int → List Int
  | [],b => b
  | a,[] => a
  | a::as,b::bs => (a+b)::addS as bs

def scaleS (x : Int) (a : List Int) : List Int := a.map (fun y=> x*y)

def mulS : List Int → List Int → List Int
  | [],_ => []
  | x::xs,b => addS (scaleS x b) (0::mulS xs b)

def EqP (a b : List Int) : Prop := ∀ i, coeff a i=coeff b i

theorem EqP.refl (a : List Int) : EqP a a := fun _=>rfl
theorem EqP.symm {a b : List Int} (h : EqP a b) : EqP b a := fun i=>(h i).symm
theorem EqP.trans {a b c : List Int} (h : EqP a b) (k : EqP b c) : EqP a c := fun i=>(h i).trans (k i)

theorem ca (a b : List Int) (i : Nat) : coeff (addS a b) i=coeff a i+coeff b i := by
  induction a generalizing b i with
  | nil => simp [addS,coeff]
  | cons x xs ih => cases b <;> cases i <;> simp [addS,coeff,ih]

theorem cs (x : Int) (a : List Int) (i : Nat) : coeff (scaleS x a) i=x*coeff a i := by
  exact coeff_map _ (by simp) a i

theorem cm (a b : List Int) (i : Nat) : coeff (mulS a b) i=conv a b i := by
  induction a generalizing i with
  | nil => rfl
  | cons x xs ih => cases i <;> simp [mulS,ca,cs,coeff,conv,ih]

theorem addCong {a b c d : List Int} (h : EqP a b) (k : EqP c d) :
    EqP (addS a c) (addS b d) := by
  intro i; simp [ca,h i,k i]

theorem mulCong {a b c d : List Int} (h : EqP a b) (k : EqP c d) :
    EqP (mulS a c) (mulS b d) := by
  intro i
  have h' : ∀ i, coeff a i=1*coeff b i := by intro i; simpa using h i
  have k' : ∀ i, coeff c i=1*coeff d i := by intro i; simpa using k i
  have hl := conv_scale_left c h' i
  have hr := conv_scale_right b k' i
  simp at hl hr
  simpa [cm,hl,hr]

theorem scaleCong {a b : List Int} (x : Int) (h : EqP a b) : EqP (scaleS x a) (scaleS x b) := by
  intro i; simp [cs,h i]

theorem conv_nil_right (a : List Int) (i : Nat) : conv a [] i=0 := by
  induction a generalizing i with
  | nil=>rfl
  | cons x xs ih => cases i <;> simp [conv,coeff,ih]

theorem conv_cons_right (a : List Int) (b : Int) (bs : List Int) (i : Nat) :
    conv a (b::bs) (i+1)=b*coeff a (i+1)+conv a bs i := by
  induction a generalizing i with
  | nil => simp [conv,coeff]
  | cons a as ih =>
    cases i with
    | zero => simp [conv,coeff,Int.mul_comm,Int.add_comm]; cases as <;> simp [conv,coeff,Int.mul_comm]
    | succ i =>
      simp [conv,coeff,ih]
      ac_rfl

theorem conv_comm (a b : List Int) (i : Nat) : conv a b i=conv b a i := by
  induction a generalizing i with
  | nil => simp [conv,conv_nil_right]
  | cons x xs ih =>
    cases i with
    | zero => cases b <;> simp [conv,coeff,Int.mul_comm]
    | succ i => rw [conv,conv_cons_right,ih]

theorem mulComm (a b : List Int) : EqP (mulS a b) (mulS b a) := by
  intro i; simp [cm,conv_comm]

theorem conv_add_right (a b c : List Int) (i : Nat) :
    conv a (addS b c) i=conv a b i+conv a c i := by
  induction a generalizing i with
  | nil=>simp [conv]
  | cons x xs ih =>
    cases i with
    | zero=>simp [conv,ca,Int.mul_add]
    | succ i=>simp [conv,ca,Int.mul_add,ih]; ac_rfl

theorem conv_add_left (a b c : List Int) (i : Nat) :
    conv (addS a b) c i=conv a c i+conv b c i := by
  rw [conv_comm (addS a b),conv_add_right,conv_comm c a,conv_comm c b]

theorem mulAddL (a b c : List Int) : EqP (mulS (addS a b) c) (addS (mulS a c) (mulS b c)) := by
  intro i; simp [cm,ca,conv_add_left]

theorem mulAddR (a b c : List Int) : EqP (mulS a (addS b c)) (addS (mulS a b) (mulS a c)) := by
  intro i; simp [cm,ca,conv_add_right]

theorem mulScaleL (x : Int) (a b : List Int) : EqP (mulS (scaleS x a) b) (scaleS x (mulS a b)) := by
  intro i; simp [cm,cs,conv_scale_left b (cs x a)]

theorem mulScaleR (x : Int) (a b : List Int) : EqP (mulS a (scaleS x b)) (scaleS x (mulS a b)) := by
  intro i; simp [cm,cs,conv_scale_right a (cs x b)]

theorem mulAssoc (a b c : List Int) : EqP (mulS (mulS a b) c) (mulS a (mulS b c)) := by
  induction a with
  | nil => intro i; rfl
  | cons x xs ih =>
    intro i
    rw [cm,cm,mulS,conv_add_left,conv_scale_left c (cs x b)]
    cases i with
    | zero => simp [conv,cm]
    | succ i =>
      simp only [conv,Int.zero_mul,Int.zero_add,cm]
      have hh := ih i
      simp only [cm] at hh
      rw [hh]

theorem single_zero : EqP [0] [] := by intro i; cases i <;> simp [coeff]
theorem zeroConsCong {a b : List Int} (h : EqP a b) : EqP (0::a) (0::b) := by
  intro i; cases i with
  | zero=>rfl
  | succ i=>exact h i

/-- Formal substitution by X+s, never using values at points. -/
def translate (s : Int) : List Int → List Int
  | [] => []
  | a::as => addS [a] (mulS [s,1] (translate s as))

theorem trCons (s x : Int) (a : List Int) : translate s (x::a)=addS [x] (mulS [s,1] (translate s a)) := rfl

theorem mulNil (a : List Int) : EqP (mulS a []) [] := by intro i; simp [cm,conv_nil_right,coeff]

theorem translate_single (s x : Int) : EqP (translate s [x]) [x] := by
  intro i
  rw [trCons,ca,cm]
  simp [translate,conv_nil_right]

theorem translate_cong (s : Int) {a b : List Int} (h : EqP a b) : EqP (translate s a) (translate s b) := by
  induction a generalizing b with
  | nil =>
    induction b with
    | nil => exact EqP.refl _
    | cons x xs ih =>
      have hx : x=0 := (h 0).symm
      have ht : EqP [] xs := fun i=>h (i+1)
      intro i
      rw [trCons,ca,hx]
      have ht' := mulCong (EqP.refl [s,1]) (ih ht).symm i
      simp [coeff,translate] at ht' ⊢
      simp [ht',cm,conv_nil_right]
      cases i <;> simp [coeff]
  | cons x xs ih =>
    cases b with
    | nil =>
      have hx : x=0 := h 0
      have ht : EqP xs [] := fun i=>h (i+1)
      intro i; rw [trCons,ca,hx]
      have ht' := mulCong (EqP.refl [s,1]) (ih ht) i
      simp [coeff,translate] at ht' ⊢
      simp [ht',cm,conv_nil_right]
      cases i <;> simp [coeff]
    | cons y ys =>
      have hx:x=y:=h 0
      have ht : EqP xs ys := fun i=>h (i+1)
      rw [trCons,trCons,hx]
      exact addCong (EqP.refl _) (mulCong (EqP.refl _) (ih ht))

theorem translate_add (s : Int) (a b : List Int) :
    EqP (translate s (addS a b)) (addS (translate s a) (translate s b)) := by
  induction a generalizing b with
  | nil => simp [addS,translate,EqP.refl]
  | cons x xs ih =>
    cases b with
    | nil =>
      intro i; simp [addS,translate,ca,coeff]
    | cons y ys =>
      intro i
      rw [addS,trCons,trCons,trCons]
      have ht := mulCong (EqP.refl [s,1]) (ih ys) i
      simp only [ca] at ⊢
      rw [ht,mulAddR _ _ _ i,ca]
      cases i <;> simp [coeff] <;> ac_rfl

theorem translate_scale (s x : Int) (a : List Int) :
    EqP (translate s (scaleS x a)) (scaleS x (translate s a)) := by
  induction a with
  | nil => intro i; rfl
  | cons y ys ih =>
    intro i
    change coeff (translate s (x*y::scaleS x ys)) i=coeff (scaleS x (translate s (y::ys))) i
    rw [trCons,trCons,ca,cs,ca,Int.mul_add]
    rw [mulCong (EqP.refl [s,1]) ih i,mulScaleR _ _ _ i,cs]
    cases i <;> simp [coeff]

theorem translate_zero_cons (s : Int) (a : List Int) :
    EqP (translate s (0::a)) (mulS [s,1] (translate s a)) := by
  intro i; rw [trCons,ca]; cases i <;> simp [coeff]

theorem conv_single (x : Int) (a : List Int) (i : Nat) : conv [x] a i=x*coeff a i := by
  cases i <;> simp [conv]

theorem translate_mul (s : Int) (a b : List Int) :
    EqP (translate s (mulS a b)) (mulS (translate s a) (translate s b)) := by
  induction a with
  | nil=>intro i; rfl
  | cons x xs ih =>
    intro i
    rw [mulS,translate_add s _ _ i,ca]
    rw [translate_scale s x b i,translate_zero_cons s _ i,cs]
    rw [mulCong (EqP.refl [s,1]) ih i]
    rw [←mulAssoc [s,1] (translate s xs) (translate s b) i,trCons,mulAddL _ _ _ i,ca]
    -- multiplication by a scalar polynomial equals scaling.
    simp [cm,conv_single]

theorem translate_linear (s x : Int) : EqP (translate s [x,1]) [x+s,1] := by
  intro i
  rw [trCons,ca,mulCong (EqP.refl _) (translate_single s 1) i,cm]
  cases i with
  | zero => simp [conv,coeff]
  | succ i => cases i <;> simp [conv,coeff]

theorem translate_zero (a : List Int) : EqP (translate 0 a) a := by
  induction a with
  | nil=>exact EqP.refl _
  | cons x xs ih =>
    intro i
    rw [trCons,ca,mulCong (EqP.refl _) ih i,cm]
    cases i <;> simp [conv,coeff,conv_single]

theorem translate_comp (s t : Int) (a : List Int) :
    EqP (translate t (translate s a)) (translate (s+t) a) := by
  induction a with
  | nil=>exact EqP.refl _
  | cons x xs ih =>
    intro i
    rw [trCons,translate_add t _ _ i,ca,translate_single t x i,translate_mul t _ _ i]
    rw [mulCong (translate_linear t s) ih i,trCons,ca]

theorem translate_inverse (s : Int) (a : List Int) :
    EqP (translate (-s) (translate s a)) a := by
  have h:=translate_comp s (-s) a
  rw [show s + -s=0 by omega] at h
  exact h.trans (translate_zero a)

theorem tr_degree (s : Int) (a : List Int) (m : Nat) (ha : Degree a m) :
    Degree (translate s a) m ∧ coeff (translate s a) m=coeff a m := by
  induction a generalizing m with
  | nil=>exact False.elim (ha.1 rfl)
  | cons x xs ih =>
    cases m with
    | zero =>
      have hs : EqP xs [] := fun i=>ha.2 (i+1) (by omega)
      have ht : EqP (translate s (x::xs)) [x] := by
        intro i
        rw [trCons,ca,mulCong (EqP.refl _) (translate_cong s hs) i,cm]
        simp [translate,conv_nil_right]
      refine ⟨⟨?_,?_⟩,?_⟩
      · rw [ht 0]; exact ha.1
      · intro i hi; rw [ht i]; cases i <;> simp [coeff] at *
      · exact ht 0
    | succ m =>
      have ht : Degree xs m := ⟨ha.1,fun i hi=>ha.2 (i+1) (by omega)⟩
      obtain ⟨hd,hl⟩:=ih m ht
      have hlin : Degree [s,1] 1 := by
        refine ⟨by simp [coeff],?_⟩
        intro i hi
        cases i with
        | zero=>omega
        | succ i=>cases i <;> simp [coeff] at *
      obtain ⟨hh,he⟩:=degree_coeff_ge hlin hd
      have htop : coeff (translate s (x::xs)) (m+1)=coeff (x::xs) (m+1) := by
        rw [trCons,ca,cm,show m+1=1+m by omega,he]
        rw [Nat.add_comm 1 m]
        simp [coeff,hl]
      refine ⟨⟨by rw [htop];exact ha.1,?_⟩,htop⟩
      intro i hi
      rw [trCons,ca,cm,hh i (by omega)]
      cases i <;> simp [coeff] at *

theorem translate_scale_factor (s : Int) {f a b : List Int} {d e : Nat}
    (h : ∀ i, conv a b i=(d:Int)*(e:Int)*coeff f i) :
    ∀ i, conv (translate s a) (translate s b) i=(d:Int)*(e:Int)*coeff (translate s f) i := by
  have h' : EqP (mulS a b) (scaleS ((d:Int)*(e:Int)) f) := by
    intro i; simp [cm,cs,h]
  intro i
  rw [←cm,←translate_mul s a b i,translate_cong s h' i,translate_scale s _ _ i,cs]

theorem rational_translate (s : Int) (f : List Int) (h : RationalFactor f) :
    RationalFactor (translate s f) := by
  obtain ⟨a,b,m,n,d,e,hm,hn,hd,he,ha,hb,hf⟩ := h
  exact ⟨translate s a,translate s b,m,n,d,e,hm,hn,hd,he,(tr_degree s a m ha).1,(tr_degree s b n hb).1,translate_scale_factor s hf⟩

theorem rational_congr {a b : List Int} (h : EqP a b) (ha : RationalFactor a) : RationalFactor b := by
  obtain ⟨x,y,m,n,d,e,hm,hn,hd,he,hx,hy,hf⟩:=ha
  exact ⟨x,y,m,n,d,e,hm,hn,hd,he,hx,hy,fun i=>by rw [←h i,hf]⟩

theorem rational_translate_iff (s : Int) (f : List Int) :
    RationalFactor (translate s f) ↔ RationalFactor f := by
  constructor
  · intro h
    exact rational_congr (translate_inverse s f) (rational_translate (-s) _ h)
  · exact rational_translate s f


theorem coeffZ_eq (a : List Int) (i : Nat) : coeffZ a i=coeff a i := by
  induction a generalizing i with
  | nil => rfl
  | cons x xs ih => cases i <;> simp [coeffZ,coeff,ih]

theorem convZ_eq (a b : List Int) (i : Nat) : convZ a b i=conv a b i := by
  induction a generalizing i with
  | nil=>rfl
  | cons x xs ih=>cases i <;> simp [conv,convZ,coeffZ_eq,ih]

theorem addP_eq (a b : List Int) : EqP (addP a b) (addS a b) := by
  intro i
  rw [←coeffZ_eq,coeff_addP,coeffZ_eq,coeffZ_eq,ca]

theorem mulP_eq (a b : List Int) : EqP (mulP a b) (mulS a b) := by
  intro i
  rw [←coeffZ_eq,coeff_mulP,convZ_eq,cm]

theorem consP_eq (a : Int) (as : List Int) : EqP (consP a as) (a::as) := by
  intro i
  rw [←coeffZ_eq,coeff_consP,coeffZ_eq]

theorem shiftP_eq (a : List Int) : EqP (shiftP a) (translate 1 a) := by
  induction a with
  | nil=>exact EqP.refl _
  | cons x xs ih =>
    rw [shiftP,trCons]
    exact (addP_eq _ _).trans (addCong (consP_eq _ _) ((mulP_eq _ _).trans (mulCong (EqP.refl _) ih)))

theorem coeff_length_zero (a : List Int) (i : Nat) (hi : a.length≤i) : coeff a i=0 := by
  induction a generalizing i with
  | nil=>rfl
  | cons x xs ih =>
    cases i with
    | zero=>simp at hi
    | succ i=>exact ih i (by simp at hi; omega)

theorem coeff_last (a : List Int) (h : a ≠ []) :
    coeff a (a.length-1)=a.getLastD 0 := by
  induction a with
  | nil=>contradiction
  | cons x xs ih =>
    cases xs with
    | nil=>rfl
    | cons y ys =>
      have hrec:=ih (by simp)
      simp only [List.length_cons,Nat.add_sub_cancel]
      change coeff (x::y::ys) (ys.length+1)=(x::y::ys).getLastD 0
      change coeff (y::ys) ys.length=(y::ys).getLastD x
      simpa only [List.length_cons,Nat.add_sub_cancel,List.getLastD_cons] using hrec

theorem monic_degree (a : List Int) (h : a.getLastD 0=1) :
    Degree a (a.length-1) ∧ coeff a (a.length-1)=1 := by
  have hne : a≠[] := by intro he; simp [he] at h
  have hn : 0<a.length := by cases a <;> simp_all
  have hl := coeff_last a hne
  rw [h] at hl
  refine ⟨⟨by rw [hl]; decide,?_⟩,hl⟩
  intro i hi
  exact coeff_length_zero a i (by omega)

theorem allowed_prime (p : Nat) (h : p=2∨p=3∨p=5∨p=7) : Prime p := by
  refine ⟨by omega,?_⟩
  intro d hd
  have hdle : d≤p := Nat.le_of_dvd (by omega) hd
  have hcases : d=0∨d=1∨d=2∨d=3∨d=4∨d=5∨d=6∨d=7 := by omega
  rcases h with rfl|rfl|rfl|rfl <;> rcases hcases with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> simp_all

theorem eisen_shift_irreducible (as : List Int) (p s : Nat)
    (hmono : as.getLastD 0=1) (_hdeg : 2≤as.length)
    (hp : p=2∨p=3∨p=5∨p=7) (hs : s=0∨s=1)
    (hlower : ∀ i, i+1<as.length → (Int.ofNat p) ∣ coeffZ (if s=0 then as else shiftP as) i)
    (hconst : ¬ (Int.ofNat (p*p)) ∣ coeffZ (if s=0 then as else shiftP as) 0) :
    IrreducibleQ as := by
  obtain ⟨hm,hmc⟩:=monic_degree as hmono
  have hp' := allowed_prime p hp
  rcases hs with rfl|rfl
  · apply eisen hm hmc hp'
    · intro i hi
      simpa [coeffZ_eq] using hlower i (by omega)
    · simpa [coeffZ_eq] using hconst
  · obtain ⟨hd,ht⟩:=tr_degree 1 as (as.length-1) hm
    have hir : IrreducibleQ (translate 1 as) := by
      apply eisen hd (ht.trans hmc) hp'
      · intro i hi
        have h := hlower i (by omega)
        simp only [show ¬ (1:Nat)=0 by decide,ite_false,coeffZ_eq] at h
        rwa [shiftP_eq as i] at h
      · simp only [show ¬ (1:Nat)=0 by decide,ite_false,coeffZ_eq] at hconst
        rwa [shiftP_eq as 0] at hconst
    intro h
    exact hir (rational_translate 1 as h)

#print axioms translate_mul
#print axioms translate_comp
#print axioms translate_inverse
#print axioms rational_translate_iff
#print axioms eisen_shift_irreducible
end LoomE3.Poly12.MathGauss
