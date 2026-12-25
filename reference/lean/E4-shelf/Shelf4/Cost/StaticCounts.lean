import Shelf4.Cost.Checked
import Shelf4.Cost.Size
/-
How often each kind of operation stands in a body, taking the dearer branch.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
set_option maxRecDepth 30000
set_option maxHeartbeats 6000000

/-- Nonnegative weights for 20 categories. 0 is read/call fee, 1..10 are
    quote kinds, 11..19 are call-body allowances. -/
def Vec := Nat→Nat
def Weight := Nat→Pair
def dot (w:Weight) (v:Vec) : Nat→Pair
  | 0=>⟨0,0⟩
  | n+1=>dot w v n + times (v n) (w n)
def plusV (a b:Vec) : Vec:=fun i=>a i+b i
def maxV (a b:Vec) : Vec:=fun i=>max (a i) (b i)
def single (j:Nat) : Vec:=fun i=>if i=j then 1 else 0
def emptyV : Vec:=fun _=>0

theorem dot_add (w:Weight) (a b:Vec) (n:Nat) :
    dot w (plusV a b) n=dot w a n+dot w b n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [dot,dot,dot,ih]
    apply Pair.ext' <;> simp [plusV,times,Nat.add_mul,Nat.add_assoc,Nat.add_comm,Nat.add_left_comm]
theorem dot_mono (w:Weight) (a b:Vec) (n:Nat) (h:∀i,i<n→a i≤b i) :
    dot w a n≤dot w b n := by
  induction n with
  | zero => exact pair_refl _
  | succ n ih =>
    rw [dot,dot]
    exact pair_add_le (ih (fun i hi=>h i (by omega)))
      ⟨Nat.mul_le_mul_right _ (h n (by omega)),Nat.mul_le_mul_right _ (h n (by omega))⟩

theorem dot_empty (w:Weight) (n:Nat) : dot w emptyV n=⟨0,0⟩ := by
  induction n with
  | zero=>rfl
  | succ n ih => rw [dot,ih]; apply Pair.ext' <;> simp [emptyV,times]
theorem dot_single (w:Weight) (j n:Nat) (hj:j<n) : dot w (single j) n=w j := by
  induction n with
  | zero=>omega
  | succ n ih =>
    rw [dot]
    by_cases h:j=n
    · subst j
      have hz : dot w (single n) n=dot w emptyV n := by
        apply Pair.ext'
        · -- equality follows from two monotone directions
          have h1:=dot_mono w (single n) emptyV n (fun i hi=>by simp [single,emptyV,show i≠n by omega])
          have h2:=dot_mono w emptyV (single n) n (fun i _=>Nat.zero_le _)
          exact Nat.le_antisymm h1.1 h2.1
        · have h1:=dot_mono w (single n) emptyV n (fun i hi=>by simp [single,emptyV,show i≠n by omega])
          have h2:=dot_mono w emptyV (single n) n (fun i _=>Nat.zero_le _)
          exact Nat.le_antisymm h1.2 h2.2
      rw [hz,dot_empty]
      apply Pair.ext' <;> simp [single,times]
    · rw [ih (by omega)]
      apply Pair.ext' <;> simp [single,times,show n≠j by omega]

theorem sup_dot (w:Weight) (a b:Vec) (n:Nat) :
    (dot w a n).sup (dot w b n)≤dot w (maxV a b) n := by
  have ha:=dot_mono w a (maxV a b) n (fun _ _=>Nat.le_max_left ..)
  have hb:=dot_mono w b (maxV a b) n (fun _ _=>Nat.le_max_right ..)
  exact ⟨Nat.max_le.mpr ⟨ha.1,hb.1⟩,Nat.max_le.mpr ⟨ha.2,hb.2⟩⟩

def limits (w:Weight) (cat:Site→Nat) (mask:Site→Nat→Bool) : Limits :=
  ⟨fun s=>w (cat s%11),fun f=>w (11+f%9),mask⟩
mutual
def countV (cat:Site→Nat) (mask:Site→Nat→Bool) : Expr→Vec
  | .loc ..=>single 0
  | .lit ..=>single 0
  | .letIn _ a b=>plusV (countV cat mask a) (countV cat mask b)
  | .call _ f es=>plusV (plusV (countList cat mask es) (single 0)) (single (11+f%9))
  | .tup s es=>plusV (countList cat mask es) (single (cat s%11))
  | .cas s _ _ e=>plusV (countV cat mask e) (single (cat s%11))
  | .prim s _ l r=>plusV (plusV (countV cat mask l) (countV cat mask r)) (single (cat s%11))
  | .len s e=>plusV (countV cat mask e) (single (cat s%11))
  | .get s e i=>plusV (plusV (countV cat mask e) (countV cat mask i)) (single (cat s%11))
  | .caseOf s e _ arms els=>plusV (countV cat mask e) (maxV (countArms cat mask s arms) (countElse cat mask els))
def countList (cat:Site→Nat) (mask:Site→Nat→Bool) : List Expr→Vec
  | []=>emptyV
  | e::es=>plusV (countV cat mask e) (countList cat mask es)
def countArms (cat:Site→Nat) (mask:Site→Nat→Bool) (s:Site) : List (Nat×Expr)→Vec
  | []=>emptyV
  | (j,e)::as=>if mask s j then maxV (countV cat mask e) (countArms cat mask s as) else countArms cat mask s as
def countElse (cat:Site→Nat) (mask:Site→Nat→Bool) : Option Expr→Vec
  | none=>emptyV
  | some e=>countV cat mask e
end
mutual
theorem static_le_dot (w:Weight) (cat:Site→Nat) (mask:Site→Nat→Bool) (e:Expr)
    (hread:w 0=localQuote.price) (hlit:w 0=literalQuote.price) (hcall:w 0=callQuote.price) :
    static (limits w cat mask) e≤dot w (countV cat mask e) 20 := by
  cases he:e <;> simp only [static,countV,dot_add]
  case loc => rw [dot_single _ _ _ (by decide),hread];exact pair_refl _
  case lit => rw [dot_single _ _ _ (by decide),hlit];exact pair_refl _
  case letIn s a b =>
    exact pair_add_le (static_le_dot w cat mask a hread hlit hcall) (static_le_dot w cat mask b hread hlit hcall)
  case call s f es =>
    rw [dot_single _ 0 20 (by decide),dot_single _ (11+f%9) 20 (by have:=Nat.mod_lt f (by decide:0<9);omega),hcall]
    exact pair_add_le (pair_add_le (staticList_le_dot w cat mask es hread hlit hcall) (pair_refl _)) (pair_refl _)
  case tup s es =>
    rw [dot_single _ (cat s%11) 20 (by have:=Nat.mod_lt (cat s) (by decide:0<11);omega)]
    exact pair_add_le (staticList_le_dot w cat mask es hread hlit hcall) (pair_refl _)
  case cas s c j e =>
    rw [dot_single _ (cat s%11) 20 (by have:=Nat.mod_lt (cat s) (by decide:0<11);omega)]
    exact pair_add_le (static_le_dot w cat mask e hread hlit hcall) (pair_refl _)
  case prim s op l r =>
    rw [dot_single _ (cat s%11) 20 (by have:=Nat.mod_lt (cat s) (by decide:0<11);omega)]
    exact pair_add_le (pair_add_le (static_le_dot w cat mask l hread hlit hcall) (static_le_dot w cat mask r hread hlit hcall)) (pair_refl _)
  case len s e =>
    rw [dot_single _ (cat s%11) 20 (by have:=Nat.mod_lt (cat s) (by decide:0<11);omega)]
    exact pair_add_le (static_le_dot w cat mask e hread hlit hcall) (pair_refl _)
  case get s e i =>
    rw [dot_single _ (cat s%11) 20 (by have:=Nat.mod_lt (cat s) (by decide:0<11);omega)]
    exact pair_add_le (pair_add_le (static_le_dot w cat mask e hread hlit hcall) (static_le_dot w cat mask i hread hlit hcall)) (pair_refl _)
  case caseOf s e c arms els =>
    have ha:=staticArms_le_dot w cat mask s arms hread hlit hcall
    have hb:=staticElse_le_dot w cat mask els hread hlit hcall
    have hsup : (staticArms (limits w cat mask) s arms).sup (staticElse (limits w cat mask) els)≤
        (dot w (countArms cat mask s arms) 20).sup (dot w (countElse cat mask els) 20) :=
      ⟨Nat.max_le.mpr ⟨Nat.le_trans ha.1 (Nat.le_max_left ..),Nat.le_trans hb.1 (Nat.le_max_right ..)⟩,Nat.max_le.mpr ⟨Nat.le_trans ha.2 (Nat.le_max_left ..),Nat.le_trans hb.2 (Nat.le_max_right ..)⟩⟩
    exact pair_add_le (static_le_dot w cat mask e hread hlit hcall)
      (pair_trans hsup (sup_dot w _ _ 20))
termination_by sizeOf e
decreasing_by all_goals simp_wf <;> subst_vars <;> simp_wf <;> omega

theorem staticList_le_dot (w:Weight) (cat:Site→Nat) (mask:Site→Nat→Bool) (es:List Expr)
    (hread:w 0=localQuote.price) (hlit:w 0=literalQuote.price) (hcall:w 0=callQuote.price) :
    staticList (limits w cat mask) es≤dot w (countList cat mask es) 20 := by
  cases he:es with
  | nil => rw [staticList,countList,dot_empty]; exact pair_refl _
  | cons a as =>
    rw [staticList,countList,dot_add]
    exact pair_add_le (static_le_dot w cat mask a hread hlit hcall) (staticList_le_dot w cat mask as hread hlit hcall)
termination_by sizeOf es
decreasing_by all_goals simp_wf <;> subst_vars <;> simp_wf <;> omega

theorem staticArms_le_dot (w:Weight) (cat:Site→Nat) (mask:Site→Nat→Bool) (s:Site) (arms:List (Nat×Expr))
    (hread:w 0=localQuote.price) (hlit:w 0=literalQuote.price) (hcall:w 0=callQuote.price) :
    staticArms (limits w cat mask) s arms≤dot w (countArms cat mask s arms) 20 := by
  cases he:arms with
  | nil=>rw [staticArms,countArms,dot_empty];exact pair_refl _
  | cons a as =>
    obtain ⟨j,e⟩:=a
    rw [staticArms,countArms]
    change (if mask s j then (static (limits w cat mask) e).sup (staticArms (limits w cat mask) s as) else staticArms (limits w cat mask) s as)≤ _
    by_cases h:mask s j=true
    · rw [ite_eq_left h,ite_eq_left h]
      have ha:=static_le_dot w cat mask e hread hlit hcall
      have hb:=staticArms_le_dot w cat mask s as hread hlit hcall
      exact pair_trans ⟨Nat.max_le.mpr ⟨Nat.le_trans ha.1 (Nat.le_max_left ..),Nat.le_trans hb.1 (Nat.le_max_right ..)⟩,Nat.max_le.mpr ⟨Nat.le_trans ha.2 (Nat.le_max_left ..),Nat.le_trans hb.2 (Nat.le_max_right ..)⟩⟩ (sup_dot w _ _ 20)
    · rw [ite_eq_right h,ite_eq_right h]
      exact staticArms_le_dot w cat mask s as hread hlit hcall
termination_by sizeOf arms
decreasing_by all_goals simp_wf <;> subst_vars <;> simp_wf <;> omega

theorem staticElse_le_dot (w:Weight) (cat:Site→Nat) (mask:Site→Nat→Bool) (e:Option Expr)
    (hread:w 0=localQuote.price) (hlit:w 0=literalQuote.price) (hcall:w 0=callQuote.price) :
    staticElse (limits w cat mask) e≤dot w (countElse cat mask e) 20 := by
  cases he:e with
  | none=>rw [staticElse,countElse,dot_empty];exact pair_refl _
  | some e=>exact static_le_dot w cat mask e hread hlit hcall
termination_by sizeOf e
decreasing_by all_goals simp_wf <;> subst_vars <;> simp_wf <;> omega
end
end LoomE4.Cost
