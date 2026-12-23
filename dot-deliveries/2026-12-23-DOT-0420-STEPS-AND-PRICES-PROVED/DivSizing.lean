import DivCounted
import ColumnCount
namespace Digit
namespace CountedDivision

-- Descending width summary: zero has default one, higher true slots
-- are retained in a scalar, not a raw quotient array.
def widthFrom : List Bool → Nat → Nat
  | [],_ => 1
  | b::bs,k => if b then max (k+1) (widthFrom bs (k+1)) else widthFrom bs (k+1)
theorem widthFrom_pos (xs : List Bool) (k : Nat) : 1≤widthFrom xs k := by
  induction xs generalizing k with
  | nil=>simp [widthFrom]
  | cons b bs ih=> cases b <;> simp [widthFrom,ih] <;> omega
theorem widthFrom_scan (xs : List Bool) (k w : Nat) (hw:1≤w) (hk:w≤k+1) :
    ColumnCount.widthScan xs k w=max w (widthFrom xs k) := by
  induction xs generalizing k w with
  | nil=>simp [ColumnCount.widthScan,widthFrom,Nat.max_eq_left hw]
  | cons b bs ih=>
    cases b
    · simp only [ColumnCount.widthScan,widthFrom,if_false]
      exact ih (k+1) w hw (by omega)
    · simp only [ColumnCount.widthScan,widthFrom,if_true]
      rw [ih (k+1) (k+1) (by omega) (by omega)]
      omega
theorem widthFrom_exact (xs : List Bool) :
    widthFrom xs 0 = (canon xs).length := by
  have h:=widthFrom_scan xs 0 1 (by omega) (by omega)
  rw [Nat.max_eq_right (widthFrom_pos xs 0),ColumnCount.widthScan_exact] at h
  unfold canon
  cases hs:strip xs <;> simp [hs] at h ⊢ <;> exact h.symm

-- C first pass: only width scalar, rolling remainder, counted visits.
def roundsSize (ds s : List Bool) : List Bool → Nat → Nat × List Bool × Nat
  | [],_ => (1,s,0)
  | b::bs,k =>
    let u:=roundsSize ds s bs (k+1)
    let t:=roundSlots u.2.1 ds b
    (if t.1.1 then max (k+1) u.1 else u.1,t.1.2,u.2.2+t.2)
theorem rounds_size (ds s xs : List Bool) (k : Nat) :
    roundsSize ds s xs k =
      (widthFrom (rounds ds s xs).1.1 k,(rounds ds s xs).1.2,(rounds ds s xs).2) := by
  induction xs generalizing k with
  | nil=>rfl
  | cons b bs ih=>simp [roundsSize,rounds,ih,widthFrom]

-- Second pass: each decision is counted even when k is outside exact
-- room. Only in-range quotient digits are materialized.
def roundsEmit (ds s : List Bool) : List Bool → Nat → Nat → (List Bool × List Bool) × Nat
  | [],_,_ => (([],s),0)
  | b::bs,k,room =>
    let u:=roundsEmit ds s bs (k+1) room
    let t:=roundSlots u.1.2 ds b
    ((if k<room then t.1.1::u.1.1 else u.1.1,t.1.2),u.2+t.2)
theorem rounds_emit (ds s xs : List Bool) (k room : Nat) :
    roundsEmit ds s xs k room =
      (((rounds ds s xs).1.1.take (room-k),(rounds ds s xs).1.2),(rounds ds s xs).2) := by
  induction xs generalizing k with
  | nil=>cases room-k <;> rfl
  | cons b bs ih=>
    simp only [roundsEmit,rounds,ih]
    by_cases hk:k<room
    · rw [if_pos hk,show room-k=(room-(k+1))+1 by omega]
      rfl
    · rw [if_neg hk,show room-k=0 by omega,show room-(k+1)=0 by omega]
      simp

theorem count_q_length (ds s xs : List Bool) : (rounds ds s xs).1.1.length=xs.length := by
  induction xs with
  | nil=>rfl
  | cons b bs ih=>simp [rounds,ih]

-- Descending visits to the low b remainder slots: width-only or clipped
-- writes, with every slot charged and no extra full output vector.
def remWidth : Nat → List Bool → Nat → Nat × Nat
  | 0,_,_ => (1,0)
  | n+1,[],k => let u:=remWidth n [] (k+1);(u.1,u.2+1)
  | n+1,b::bs,k =>
    let u:=remWidth n bs (k+1)
    (if b then max (k+1) u.1 else u.1,u.2+1)
theorem rem_width (n : Nat) (xs : List Bool) (k : Nat) :
    remWidth n xs k=(widthFrom (load n xs).1 k,(load n xs).2) := by
  induction n generalizing xs k with
  | zero=>rfl
  | succ n ih=>cases xs <;> simp [remWidth,load,widthFrom,ih]

def remEmit : Nat → List Bool → Nat → Nat → List Bool × Nat
  | 0,_,_,_ => ([],0)
  | n+1,[],k,rw =>
    let u:=remEmit n [] (k+1) rw
    (if k<rw then false::u.1 else u.1,u.2+1)
  | n+1,b::bs,k,rw =>
    let u:=remEmit n bs (k+1) rw
    (if k<rw then b::u.1 else u.1,u.2+1)
theorem rem_emit (n : Nat) (xs : List Bool) (k rw : Nat) :
    remEmit n xs k rw=((load n xs).1.take (rw-k),(load n xs).2) := by
  induction n generalizing xs k with
  | zero=>cases rw-k <;> rfl
  | succ n ih=>
    cases xs <;> simp only [remEmit,load,ih] <;>
    by_cases h:k<rw
    all_goals first
    | rw [if_pos h,show rw-k=(rw-(k+1))+1 by omega];rfl
    | rw [if_neg h,show rw-k=0 by omega,show rw-(k+1)=0 by omega];simp

-- End-of-pass remainder slot width summary (the raw B-buffer already
-- exists). Reuse descending width summary on the low b read-only slots.
def sizePass (x y : List Bool) : Nat × Nat × Nat :=
  let B:=y.length+1
  let K:=lowCount x.length y.length
  let init:=load B (x.drop K)
  let ds:=(load B y).1
  let qs:=roundsSize ds init.1 (x.take K) 0
  let r:=remWidth y.length qs.2.1 0
  (qs.1,r.1,init.2+qs.2.2+r.2)

theorem size_pass (x y : List Bool) :
    sizePass x y =
      ((canon (runPass x y).1.1).length,(canon (runPass x y).1.2).length,(runPass x y).2) := by
  simp only [sizePass,runPass,rounds_size,rem_width,widthFrom_exact,Prod.fst,Prod.snd]

def emitPass (x y : List Bool) (qw rw : Nat) : (List Bool × List Bool) × Nat :=
  let B:=y.length+1
  let K:=lowCount x.length y.length
  let init:=load B (x.drop K)
  let ds:=(load B y).1
  let qr:=roundsEmit ds init.1 (x.take K) 0 qw
  let r:=remEmit y.length qr.1.2 0 rw
  ((qr.1.1,r.1),init.2+qr.2+r.2)

theorem emit_pass (x y : List Bool) (qw rw : Nat) :
    emitPass x y qw rw =
      (((runPass x y).1.1.take qw,(runPass x y).1.2.take rw),(runPass x y).2) := by
  simp only [emitPass,runPass,rounds_emit,rem_emit,Nat.sub_zero,Prod.fst,Prod.snd]

theorem take_room_canon (xs : List Bool) (h:xs≠[]) :
    xs.take (canon xs).length=canon xs := by
  have he:=ColumnCount.exact_emit xs h
  have h1:=widthFrom_scan xs 0 1 (by omega) (by omega)
  rw [Nat.max_eq_right (widthFrom_pos xs 0),widthFrom_exact] at h1
  rw [←h1]
  exact he

def sizedLongRun (x y : List Bool) : (List Bool × List Bool) × Nat :=
  let s:=sizePass x y
  let e:=emitPass x y s.1 s.2.1
  (e.1,s.2.2+e.2+3)

theorem sized_long_eq (x y : List Bool) (hb:0<y.length) (hab:y.length≤x.length) :
    sizedLongRun x y=longRun x y := by
  have hq:(runPass x y).1.1≠[] := by
    intro h
    have hlen : (runPass x y).1.1.length=(x.take (lowCount x.length y.length)).length := by
      unfold runPass
      rw [count_q_length]
    rw [h,take_len] at hlen
    simp only [List.length_nil,lowCount] at hlen
    omega
  have hr:(runPass x y).1.2≠[] := by
    intro h
    have hl:(runPass x y).1.2.length=y.length := by unfold runPass; exact (load_len _ _).1
    rw [h,List.length_nil] at hl;omega
  simp [sizedLongRun,size_pass,emit_pass,take_room_canon _ hq,take_room_canon _ hr,longRun]

theorem sized_long_result (x y : List Bool) (hy:Canonical y) (hd:0<value y) (hab:y.length≤x.length) :
    (sizedLongRun x y).1=divmod x y ∧ (sizedLongRun x y).2≤priceLong x.length y.length := by
  have hb:=canonical_minwidth hy
  rw [sized_long_eq x y (by omega) hab]
  exact ⟨long_result x y hy hd hab,long_price x y hy hd hab⟩
theorem rounds_emit_room (ds s xs : List Bool) (k room : Nat) :
    (roundsEmit ds s xs k room).1.1.length≤room-k := by
  rw [rounds_emit,take_len];omega
theorem rem_emit_room (n : Nat) (xs : List Bool) (k room : Nat) :
    (remEmit n xs k room).1.length≤room-k := by
  rw [rem_emit,take_len];omega
theorem emit_pass_room (x y : List Bool) (qw rw : Nat) :
    (emitPass x y qw rw).1.1.length≤qw ∧ (emitPass x y qw rw).1.2.length≤rw := by
  rw [emit_pass,take_len,take_len];omega
theorem sized_output_room (x y : List Bool) (hx:Canonical x) (hy:Canonical y)
    (hd:0<value y) (hab:y.length≤x.length) :
    (sizedLongRun x y).1.1.length+(sizedLongRun x y).1.2.length+3≤x.length+4 := by
  rw [sized_long_eq x y (canonical_minwidth hy) hab]
  exact output_room x y hx hy hd hab
end CountedDivision
end Digit
