import LoomE4.Decode
namespace LoomE4.Reader656
open LoomE4.Decode
set_option maxHeartbeats 4000000
theorem patternDepth_pos (p:J): 0<patternDepth p := by
  fun_cases patternDepth p <;> simp [patternDepth] <;> omega

-- For a pattern, the runtime depth is the exact unary constructor chain
-- bound, including terminal inspection. The wrapper gives one extra.
theorem patternFuel_stable (cx:Ctx)(n m:Nat)(p:J)
    (h:patternDepth p≤n)(hm:n≤m):
    patternFuel n cx p=patternFuel m cx p := by
  induction n generalizing m p with
  | zero=>have hp:=patternDepth_pos p;omega
  | succ n ih=>
    cases m with
    | zero=>omega
    | succ m=>
      have hnm:n≤m:=by omega
      simp only [patternFuel,patternStep]
      split
      · rfl
      · rename_i name j ps
        cases ps with
        | nil=>rfl
        | cons p ps=>
          cases ps with
          | cons a b=>rfl
          | nil=>
            have hp:patternDepth p≤n:=by
              change patternDepth (.arr [.str "con",.str name,.num j,.arr [p]])≤n+1 at h
              rw [patternDepth] at h
              omega
            simp [ih m p hp hnm]
      · rfl

theorem pattern_wrapper_stable (cx:Ctx)(p:J)(m:Nat)
    (h:patternDepth p+1≤m):
    pattern cx p=patternFuel m cx p :=
  patternFuel_stable cx (patternDepth p+1) m p (by omega) h
#print axioms patternDepth_pos
#print axioms patternFuel_stable
#print axioms pattern_wrapper_stable
end LoomE4.Reader656
