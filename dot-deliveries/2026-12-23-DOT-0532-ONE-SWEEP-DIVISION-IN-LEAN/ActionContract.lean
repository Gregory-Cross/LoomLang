import OneSweep
namespace LoomE4.OneSweep

inductive Phase where
 | sizeOnly | keep | emit
deriving DecidableEq

/-- Access contract of one local transition. Each operand count counts
read occurrences rather than unique addresses; writes include scratch
and constructed cell, so the stricter one-written-digit reading holds.
For final correction in emission mode, output directly to the result
when inside width; no later column uses the corrected scratch digit. -/
structure Access where
  nRead : Nat
  dRead : Nat
  bufRead : Nat
  scratchWrite : Nat
  formed : Nat
deriving Repr

def Action.access (p : Phase) (inWidth : Bool) : Action → Access
  | .loadZero => ⟨0,0,0,1,0⟩
  | .loadDigit _ => ⟨1,0,0,1,0⟩
  | .ripple first top _ => ⟨bit first,bit (!top),1,1,0⟩
  | .quotient _ => ⟨0,0,0,if p = .keep then 1 else 0,if p = .emit then bit inWidth else 0⟩
  | .remainder negative _ => ⟨0,bit negative,1,if p = .emit then 0 else 1,if p = .emit then bit inWidth else 0⟩
  | .pairCell => ⟨0,0,0,0,if p = .emit then 1 else 0⟩

theorem action_unit (a : Action) (p : Phase) (inside : Bool) :
  let x := a.access p inside
  x.nRead ≤ 1 ∧ x.dRead ≤ 1 ∧ x.bufRead ≤ 1 ∧ x.scratchWrite+x.formed ≤ 1 := by
  cases a with
  | ripple first top e => cases first <;> cases top <;> cases p <;> cases inside <;> simp [Action.access,bit]
  | remainder negative e => cases negative <;> cases p <;> cases inside <;> simp [Action.access,bit]
  | loadZero | loadDigit | quotient | pairCell => cases p <;> cases inside <;> simp [Action.access,bit]

/-- An emitted slot is visited once, even if leading zeros are suppressed.
The normalized width comes from the width fields during the arithmetic
pass, never from a new whole-result scan. -/
structure Slot where
  digit : Bool
  formed : Bool
deriving Repr

def slotTrace : List Bool → Nat → List Slot
  | [], _ => []
  | x::xs, w => ⟨x,w>0⟩::slotTrace xs (w-1)

def formedDigits : List Slot → List Bool
  | [] => []
  | x::xs => if x.formed then x.digit::formedDigits xs else formedDigits xs

theorem slotTrace_exact (xs : List Bool) (w : Nat) :
  (slotTrace xs w).length = (emitSlots xs w).2 ∧
  formedDigits (slotTrace xs w) = (emitSlots xs w).1 := by
  induction xs generalizing w with
  | nil => exact ⟨rfl,rfl⟩
  | cons x xs ih =>
    cases w <;> simp [slotTrace,formedDigits,emitSlots,ih]

/-- Arithmetic pass, then two slot-copy traces and three tuple slots. -/
def retainedTraceCount (n ds : List Bool) : Nat :=
  let dry := divideNote n ds
  (passActions n ds).length +
    (slotTrace dry.result.q (max 1 dry.qw)).length +
    (slotTrace dry.result.r (max 1 dry.rwid)).length + 3

theorem retained_trace (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    retainedTraceCount n ds =
      (ds.length+1)+(n.length-ds.length+1)*(ds.length+2)+ds.length+n.length+4 := by
  dsimp only [retainedTraceCount]
  rw [passActions_count,(slotTrace_exact _ _).1,(slotTrace_exact _ _).1]
  have hn := divideNote_exact n ds
  dsimp only at hn
  rw [hn.2.1,hn.2.2,hn.1]
  have hh := divide_correct n ds h hd hne
  dsimp only at hh
  rw [hh.2.2.2.2,(emitSlots_exact _ _).2,(emitSlots_exact _ _).2,hh.2.2.1,hh.2.2.2.1]
  simp only [Nat.add_assoc, Nat.reduceAdd] at *
  omega

end LoomE4.OneSweep

namespace LoomE4.OneSweep

/-- Direct final emission: one column, then either output its digit or
suppress it. The old buffer low digit is not overwritten in emission
mode; the carry register suffices for the following column. -/
def correctEmit (neg : Bool) : List Bool → List Bool → Bool → Nat → List Bool × Nat
  | old::olds,d::ds,c,w =>
    let v := column old (if neg then d else false) c
    let r := correctEmit neg olds ds v.2 (w-1)
    (if w>0 then v.1::r.1 else r.1,r.2+1)
  | _,_,_,_ => ([],0)

theorem correctEmit_exact (neg : Bool) (old ds : List Bool) (c : Bool) (w : Nat) :
    let out := correctEmit neg old ds c w
    out.1 = (correct neg old ds c).digits.take w ∧ out.2 = (correct neg old ds c).actions := by
  induction old generalizing ds c w with
  | nil => cases ds <;> simp [correctEmit,correct]
  | cons x xs ih =>
    cases ds with
    | nil => simp [correctEmit,correct]
    | cons d ds =>
      cases w with
      | zero =>
        have h := ih ds (column x (if neg then d else false) c).2 0
        simp only [correctEmit,correct,Nat.zero_sub,Nat.lt_irrefl,ite_false,List.take_zero]
        exact ⟨h.1,congrArg (·+1) h.2⟩
      | succ w =>
        have h := ih ds (column x (if neg then d else false) c).2 w
        simp only [correctEmit,correct,Nat.add_sub_cancel,Nat.zero_lt_succ,ite_true,List.take_succ_cons,List.cons.injEq,true_and]
        exact ⟨h.1,congrArg (·+1) h.2⟩

structure EmitOutput where
  qHigh : List Bool
  r : List Bool
  actions : Nat

/-- Known normalized width, read from the prior dry pass, determines which
quotient visits form cells. qHigh is the ordered output transcript, not a
second scratch array. k is the already-known countdown, not a digit scan. -/
def roundsEmit (ds : List Bool) : List Bool → List Bool → Bool → Nat → Nat → Nat → EmitOutput
  | [],old,sgn,_,_,rw =>
    let r := correctEmit sgn old ds false rw
    ⟨[],r.1,r.2⟩
  | x::xs,old,sgn,k,qw,rw =>
    let s := round ds old sgn x
    let r := roundsEmit ds xs s.digits s.sign (k-1) qw rw
    ⟨if k-1<qw then (!s.sign)::r.qHigh else r.qHigh,r.r,s.actions+1+r.actions⟩

theorem qTrace_round_length (ds xs old : List Bool) (sgn : Bool) :
  (qTrace (roundActions ds xs old sgn)).length = xs.length := by
  induction xs generalizing old sgn with
  | nil => simp [roundActions,qTrace_correction]
  | cons x xs ih =>
    simp only [roundActions,qTrace_append,qTrace_tag,qTrace,List.nil_append,List.cons_append,List.length_cons]
    rw [ih]

theorem roundsEmit_exact (ds xs old : List Bool) (sgn : Bool) (k qw rw : Nat)
    (hk : k=xs.length) :
    let o := roundsEmit ds xs old sgn k qw rw
    let trace := roundActions ds xs old sgn
    o.qHigh = (qTrace trace).drop (k-qw) ∧ o.r = (rTrace trace).take rw ∧
    o.actions = trace.length := by
  induction xs generalizing old sgn k with
  | nil =>
    subst k
    have h := correctEmit_exact sgn old ds false rw
    simp [roundsEmit,roundActions,qTrace_correction,rTrace_correction,(correction_trace sgn old ds false).2.1,
      h.1,h.2,(correction_trace sgn old ds false).1]
  | cons x xs ih =>
    subst k
    let s := round ds old sgn x
    have h := ih s.digits s.sign xs.length rfl
    have ht := sweep_trace (!sgn) old (ds++[false]) x (!sgn) false
    simp only [roundsEmit,roundActions,List.length_cons,Nat.add_sub_cancel,qTrace_append,qTrace_tag,
      qTrace,rTrace_append,rTrace_tag,rTrace,List.nil_append,List.cons_append,List.length_append,
      List.length_nil,tagRipple_length]
    refine ⟨?_,h.2.1,?_⟩
    · by_cases hn : xs.length < qw
      · have hz : xs.length+1-qw=0 := by omega
        have hz2 : xs.length-qw=0 := by omega
        simp only [hn,ite_true,hz,List.drop_zero]
        have hh := h.1
        rw [hz2,List.drop_zero] at hh
        rw [hh]
      · have hz : xs.length+1-qw=(xs.length-qw)+1 := by omega
        simp only [hn,ite_false,hz,List.drop_succ_cons]
        exact h.1
    · have hh : s.events.length=s.actions := ht.1
      rw [hh, h.2.2]

def emitPass (n ds : List Bool) (qw rw : Nat) : Output :=
  let pre := n.take (ds.length-1)
  let xs := n.drop (ds.length-1)
  let o := roundsEmit ds xs (load pre [false,false]) false xs.length qw rw
  ⟨o.qHigh.reverse,o.r,pre.length+2+o.actions⟩

theorem emitPass_exact (n ds : List Bool) (qw rw : Nat)
    (hq : qw≤(divide n ds).q.length) :
    let out := emitPass n ds qw rw
    out.q = (divide n ds).q.take qw ∧ out.r = (divide n ds).r.take rw ∧
      out.actions = (divide n ds).actions := by
  dsimp only [emitPass]
  let pre := n.take (ds.length-1)
  let xs := n.drop (ds.length-1)
  let buf := load pre [false,false]
  let o := roundsEmit ds xs buf false xs.length qw rw
  let trace := roundActions ds xs buf false
  have h := roundsEmit_exact ds xs buf false xs.length qw rw rfl
  have hr := roundActions_decode ds xs buf [] false
  have hl := qTrace_round_length ds xs buf false
  have ht := roundActions_count ds xs buf [] false
  change (divide n ds).q = (qTrace trace).reverse ++ [] ∧ (divide n ds).r = rTrace trace at hr
  change qw ≤ (divide n ds).q.length at hq
  have hq2 : qw ≤ xs.length := by
    rw [hr.1,List.append_nil,List.length_reverse,hl] at hq
    exact hq
  change o.qHigh.reverse = (divide n ds).q.take qw ∧ o.r = (divide n ds).r.take rw ∧
      pre.length+2+o.actions = (divide n ds).actions
  refine ⟨?_,?_,?_⟩
  · rw [h.1,List.reverse_drop,hl,hr.1,List.append_nil]
    congr 1
    omega
  · rw [h.2.1,hr.2]
  · rw [h.2.2,ht]; rfl

/-- Two true passes: erased width-only size pass; emission-only replay with
known widths, then three pair places. No q-sized scratch is introduced. -/
def twoPass (n ds : List Bool) : Output :=
  let dry := divideSize n ds
  let out := emitPass n ds (max 1 dry.qw) (max 1 dry.rwid)
  {out with actions := dry.actions+out.actions+3}

theorem twoPass_same (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    let out := twoPass n ds
    out.q = (retainedNote n ds).q ∧ out.r = (retainedNote n ds).r ∧
    out.actions = cloudReserve n.length ds.length := by
  dsimp only [twoPass]
  have hp := divide_correct n ds h hd hne
  have hn := divideNote_exact n ds
  have he := divideSize_exact n ds
  dsimp only at hn he hp
  have hq : (divide n ds).q ≠ [] := by intro hz; rw [hz] at hp; simp at hp
  have hbound := canonical_bounds (divide n ds).q hq
  have h1 : max 1 (divideSize n ds).qw ≤ (divide n ds).q.length := by
    rw [he.1,hn.2.1,hn.1]
    exact hbound.2.1
  have hs := emitPass_exact n ds (max 1 (divideSize n ds).qw) (max 1 (divideSize n ds).rwid) h1
  dsimp only at hs
  rw [hs.1,hs.2.1,hs.2.2,retainedNote_eq]
  unfold retained
  dsimp only
  rw [(emitSlots_exact _ _).1,(emitSlots_exact _ _).1,he.1,he.2.1,he.2.2,hn.2.1,hn.2.2,hn.1]
  exact ⟨rfl,rfl,twoPass_count n ds h hd hne⟩

end LoomE4.OneSweep
