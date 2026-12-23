import FiniteLoop
namespace LoomE3.ShortestShelf
open Edges
def markedForward (x y : Nat) : Bool := !(x == 1) || (y == 1)
def ck (A : List Nat) (u : Nat) (x : Nat) : Prop := A[u-1]? = some x
theorem forward_computes (A : List Nat) (u v x y : Nat) (hx : ck A u x) (hy : ck A v y) :
    done forwardBody [maskVal A,.nat u,.nat v] (Edges.bool (markedForward x y)) := by
  have hgetu : (A.map Value.nat)[u-1]? = some (.nat x) := by simp [ck] at hx; simp [hx]
  have hgetv : (A.map Value.nat)[v-1]? = some (.nat y) := by simp [ck] at hy; simp [hy]
  let env := [maskVal A,.nat u,.nat v]
  have h₁ : Computes program env
    (.call ⟨"forward","s001"⟩ 8
      [.get ⟨"forward","s002"⟩ (.loc ⟨"forward","s003"⟩ 0)
        (.prim ⟨"forward","s004"⟩ .sub (.loc ⟨"forward","s005"⟩ 1) (.lit ⟨"forward","s006"⟩ (.nat 1))),
       .lit ⟨"forward","s007"⟩ (.nat 1)])
    (Edges.bool (x == 1)) _ :=
    computes_call (obtains_two (computes_get_inside (computes_loc rfl)
      (computes_sub (computes_loc rfl) computes_lit) hgetu) computes_lit) rfl rfl (eq_computes x 1)
  have h₂ : Computes program (.empty :: env)
    (.call ⟨"forward","s009"⟩ 8
      [.get ⟨"forward","s010"⟩ (.loc ⟨"forward","s011"⟩ 1)
        (.prim ⟨"forward","s012"⟩ .sub (.loc ⟨"forward","s013"⟩ 3) (.lit ⟨"forward","s014"⟩ (.nat 1))),
       .lit ⟨"forward","s015"⟩ (.nat 1)])
    (Edges.bool (y == 1)) _ :=
    computes_call (obtains_two (computes_get_inside (computes_loc rfl)
      (computes_sub (computes_loc rfl) computes_lit) hgetv) computes_lit) rfl rfl (eq_computes y 1)
  cases h : (x == 1)
  · rw [h] at h₁
    simp [markedForward,h]
    exact ⟨_, computes_caseOf h₁ rfl computes_lit⟩
  · rw [h] at h₁
    simp [markedForward,h]
    exact ⟨_, computes_caseOf h₁ rfl h₂⟩

theorem backward_computes (A : List Nat) (u v x y : Nat) (hx : ck A u x) (hy : ck A v y) :
    done backwardBody [maskVal A,.nat v,.nat u] (Edges.bool (markedForward x y)) := by
  have hgetu : (A.map Value.nat)[u-1]? = some (.nat x) := by simp [ck] at hx; simp [hx]
  have hgetv : (A.map Value.nat)[v-1]? = some (.nat y) := by simp [ck] at hy; simp [hy]
  let env := [maskVal A,.nat v,.nat u]
  have h₁ : Computes program env
    (.call ⟨"backward","s001"⟩ 8
      [.get ⟨"backward","s002"⟩ (.loc ⟨"backward","s003"⟩ 0)
        (.prim ⟨"backward","s004"⟩ .sub (.loc ⟨"backward","s005"⟩ 2) (.lit ⟨"backward","s006"⟩ (.nat 1))),
       .lit ⟨"backward","s007"⟩ (.nat 1)])
    (Edges.bool (x == 1)) _ :=
    computes_call (obtains_two (computes_get_inside (computes_loc rfl)
      (computes_sub (computes_loc rfl) computes_lit) hgetu) computes_lit) rfl rfl (eq_computes x 1)
  have h₂ : Computes program (.empty :: env)
    (.call ⟨"backward","s009"⟩ 8
      [.get ⟨"backward","s010"⟩ (.loc ⟨"backward","s011"⟩ 1)
        (.prim ⟨"backward","s012"⟩ .sub (.loc ⟨"backward","s013"⟩ 2) (.lit ⟨"backward","s014"⟩ (.nat 1))),
       .lit ⟨"backward","s015"⟩ (.nat 1)])
    (Edges.bool (y == 1)) _ :=
    computes_call (obtains_two (computes_get_inside (computes_loc rfl)
      (computes_sub (computes_loc rfl) computes_lit) hgetv) computes_lit) rfl rfl (eq_computes y 1)
  cases h : (x == 1)
  · rw [h] at h₁
    simp [markedForward,h]
    exact ⟨_, computes_caseOf h₁ rfl computes_lit⟩
  · rw [h] at h₁
    simp [markedForward,h]
    exact ⟨_, computes_caseOf h₁ rfl h₂⟩

#print axioms forward_computes
#print axioms backward_computes
end LoomE3.ShortestShelf

namespace LoomE3.ShortestShelf
theorem eq_wrong_returns_none (x y : Value) (h : (primEvent .compare x y).2 = .none) :
    done eqBody [x,y] .none := by
  have hc : Computes program [x,y]
    (.prim ⟨"eq","s001"⟩ .compare (.loc ⟨"eq","s002"⟩ 0) (.loc ⟨"eq","s003"⟩ 1))
    (primEvent .compare x y).2 _ :=
    computes_prim (computes_loc rfl) (computes_loc rfl)
  rw [h] at hc
  exact ⟨_,computes_caseOf_outside hc rfl⟩

theorem outside_guard_never_yes {env : List Value} {s : Site} {e : Expr} {arms : List (Nat × Expr)} {v : Value} {p : Pair}
  (h : Computes program env e v p)
  (ha : analyse env truth arms none v = some (.ret .none)) :
    ¬ done (.caseOf s e truth arms none) env Edges.yes := by
  intro hy
  obtain ⟨q,hq⟩ := hy
  have he := computesValueUnique hq (computes_caseOf_outside h ha)
  simp [Edges.yes, Value.none, option, truth] at he
#print axioms eq_wrong_returns_none
#print axioms outside_guard_never_yes
end LoomE3.ShortestShelf
