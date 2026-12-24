import PlanarNonplan
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 10000000

theorem checkInv (input : Value) (h : Eval program [input] checkBody yes) :
    ∃ (n : Nat) (G : List Value) (cert p : Value), input=.tuple [.nat n,.tuple G,.nat 0,cert] ∧
      Eval program [.tuple G,.nat n,.nat G.length,.nat 0] edgesValidBody (.case truth 1 p) ∧
      Eval program [.tuple G,.nat n,.nat G.length,cert] planBody yes := by
  have hf := yesNotFalse
  have hn := yesNotNone
  obtain ⟨p0,h0,h⟩ := guardInv h hf hn
  obtain ⟨l,hl,hlit,rfl⟩ := eqCallInv h0
  have he := litInv hlit
  cases he
  obtain ⟨xs,hx,hlen⟩ := lengthNatural hl
  have hin := knownLoc hx rfl
  subst input
  rcases xs with _|⟨nv,xs⟩
  · simp at hlen
  rcases xs with _|⟨G,xs⟩
  · simp at hlen
  rcases xs with _|⟨mode,xs⟩
  · simp at hlen
  rcases xs with _|⟨cert,xs⟩
  · simp at hlen
  have hz:xs.length=0 := by change xs.length+1+1+1+1=4 at hlen; omega
  have hz := List.length_eq_zero_iff.mp hz
  subst xs
  obtain ⟨n0,hg,h⟩ := letInv h
  have hn0 := knownGet hg rfl rfl
  subst n0
  obtain ⟨g0,hg,h⟩ := letInv h
  have hg0 := knownGet hg rfl rfl
  subst g0
  obtain ⟨mo,hg,h⟩ := letInv h
  have hmo := knownGet hg rfl rfl
  subst mo
  obtain ⟨c0,hg,h⟩ := letInv h
  have hc0 := knownGet hg rfl rfl
  subst c0
  obtain ⟨mv,hmv,h⟩ := letInv h
  obtain ⟨p1,h1,h⟩ := guardInv h hf hn
  obtain ⟨n,hnv,rfl⟩ := natokCallInv h1
  have hn' := knownLoc hnv rfl
  subst nv
  obtain ⟨p2,h2,h⟩ := guardInv h hf hn
  obtain ⟨m,hm,rfl⟩ := natokCallInv h2
  have hm' := knownLoc hm rfl
  subst mv
  obtain ⟨gs,hgs,hml⟩ := lengthNatural hmv
  have hG := knownLoc hgs rfl
  subst G
  subst m
  obtain ⟨p3,h3,h⟩ := guardInv h hf hn
  obtain ⟨md,z,hmd,hz,hle,rfl⟩ := leCallInv h3
  have hmd' := knownLoc hmd rfl
  subst mode
  obtain ⟨p4,h4,h⟩ := guardInv h hf hn
  obtain ⟨args,ha,ht⟩ := callInv h4
  have he : args=[.tuple gs,.nat n,.nat gs.length,.nat 0] := by
    apply argsValues ha
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil)))
  subst args
  have hEdges := plainInv (d:=edgesValidDef) rfl rfl ht
  obtain ⟨j,payload,body,h6,harm,hbody⟩ := choiceInv h hn
  cases j with
  | zero =>
    simp [findArm] at harm
    subst body
    obtain ⟨ws,_,hr⟩ := callInv hbody
    exact False.elim (nonplanNoYes ws (plainInv (d:=nonplanDef) rfl rfl hr))
  | succ j =>
    cases j with
    | zero =>
      simp [findArm] at harm
      subst body
      obtain ⟨md0,hm0,hz0,rfl⟩ := eqCallInv h6
      have hh := knownLoc hm0 rfl
      cases hh
      have hz' := litInv hz0
      cases hz'
      obtain ⟨ws,hw,hr⟩ := callInv hbody
      have he : ws=[.tuple gs,.nat n,.nat gs.length,cert] := by
        apply argsValues hw
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil)))
      subst ws
      exact ⟨n,gs,cert,p4,rfl,hEdges,plainInv (d:=planDef) rfl rfl hr⟩
    | succ j => simp [findArm] at harm

theorem wholeCheckInv {input : Value} {σ : Schedule} {grant : Pair} {o : Outcome}
    (h : Runs program σ input grant o) (hy:o.result=.returned yes) :
    ∃ (n : Nat) (G : List Value) (cert p : Value), input=.tuple [.nat n,.tuple G,.nat 0,cert] ∧
      Eval program [.tuple G,.nat n,.nat G.length,.nat 0] edgesValidBody (.case truth 1 p) ∧
      Eval program [.tuple G,.nat n,.nat G.length,cert] planBody yes := by
  have h := runsVal h hy
  cases h with
  | enter h => exact checkInv input (plainInv (d:=checkDef) rfl rfl h)
#print axioms wholeCheckInv
end LoomE3.ShelfPlanar
