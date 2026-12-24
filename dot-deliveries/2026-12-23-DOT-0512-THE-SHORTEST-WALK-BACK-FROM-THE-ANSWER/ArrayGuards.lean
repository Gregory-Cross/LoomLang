import OuterGuards
namespace LoomE3.ShortestShelf
open Edges

def maskGood (x : Nat) : Bool := decide (x ≤ 1)
def potGood (x : Nat × Nat) : Bool := x.1 == 0 || x.2 == 0

theorem maskLoopComputes (A : List Nat) (i k : Nat) (h : i+k = A.length) :
  done maskLoopBody [maskVal A,.nat A.length,.nat i] (Edges.bool ((A.drop i).all maskGood)) := by
  let env := [maskVal A,.nat A.length,.nat i]
  have ht : Computes program env (.prim ⟨"maskLoop","s001"⟩ .compare (.loc ⟨"maskLoop","s002"⟩ 2)
    (.loc ⟨"maskLoop","s003"⟩ 1)) (orderOf i A.length) _ :=
    computes_compare (computes_loc rfl) (computes_loc rfl)
  induction k generalizing i with
  | zero =>
    have hi : i = A.length := by omega
    subst i
    simp [env] at ht
    rw [orderOf_eq] at ht
    simpa [env,Edges.bool,Edges.yes] using (show done maskLoopBody [maskVal A,.nat A.length,.nat A.length] Edges.yes from
      ⟨_,computes_caseOf ht rfl computes_lit⟩)
  | succ k ih =>
    have hi : i < A.length := by omega
    let x := A[i]
    have hx : (A.map Value.nat)[i]? = some (.nat x) := by simp [x,List.getElem?_eq_getElem hi]
    rw [orderOf_lt hi] at ht
    have hc : Computes program (.empty :: env)
        (.call ⟨"maskLoop","s005"⟩ 13 [.get ⟨"maskLoop","s006"⟩ (.loc ⟨"maskLoop","s007"⟩ 1)
          (.loc ⟨"maskLoop","s008"⟩ 3),.lit ⟨"maskLoop","s009"⟩ (.nat 1)])
        (Edges.bool (maskGood x)) _ :=
      computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_loc rfl) hx)
        computes_lit) rfl rfl (le_computes x 1)
    have hl : A.drop i = x :: A.drop (i+1) := List.drop_eq_getElem_cons hi
    rw [hl]
    simp only [List.all_cons]
    cases hg : maskGood x
    · rw [hg] at hc
      exact ⟨_,computes_caseOf ht rfl (computes_caseOf hc rfl computes_lit)⟩
    · rw [hg] at hc
      obtain ⟨_,hr⟩ := ih (i+1) (by omega) (computes_compare (computes_loc rfl) (computes_loc rfl))
      exact ⟨_,computes_caseOf ht rfl (computes_caseOf hc rfl (computes_call
        (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_add (computes_loc rfl) computes_lit)))
        rfl rfl hr))⟩

theorem maskComputes (A : List Nat) (n : Nat) :
  done maskBody [maskVal A,.nat n] (Edges.bool ((A.length == n) && A.all maskGood)) := by
  by_cases hl : A.length = n
  · subst n
    simp
    have hlen : Computes program [maskVal A,.nat A.length]
      (.len ⟨"mask","s002"⟩ (.loc ⟨"mask","s003"⟩ 0)) (.nat A.length) (localQuote.price + lenOf A.length) := by
        simpa [maskVal] using (computes_len_tuple (P := program) (s := ⟨"mask","s002"⟩)
          (computes_loc (env := [maskVal A,.nat A.length]) (s := ⟨"mask","s003"⟩) (i := 0) (v := maskVal A) rfl))
    have hc : Computes program [maskVal A,.nat A.length]
        (.call ⟨"mask","s001"⟩ 8 [.len ⟨"mask","s002"⟩ (.loc ⟨"mask","s003"⟩ 0),.loc ⟨"mask","s004"⟩ 1])
        Edges.yes ((localQuote.price + lenOf A.length) + localQuote.price + callQuote.price + cmpPrice A.length A.length) := by
      simpa [Edges.bool,Edges.yes] using (computes_call (obtains_two hlen (computes_loc rfl)) (P := program) rfl rfl (eq_computes A.length A.length))
    obtain ⟨_,hr⟩ := maskLoopComputes A 0 A.length (by simp)
    simp at hr
    exact ⟨_,computes_caseOf hc rfl (computes_call (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) computes_lit)) rfl rfl hr)⟩
  · rw [show (A.length == n) = false by simp [hl]]
    exact maskWrongLength A n hl

theorem potLoopComputes (A : List (Nat × Nat)) (i k : Nat) (h : i+k = A.length) :
  done potLoopBody [potsVal A,.nat A.length,.nat i] (Edges.bool ((A.drop i).all potGood)) := by
  let env := [potsVal A,.nat A.length,.nat i]
  have ht : Computes program env (.prim ⟨"potLoop","s001"⟩ .compare (.loc ⟨"potLoop","s002"⟩ 2)
    (.loc ⟨"potLoop","s003"⟩ 1)) (orderOf i A.length) _ :=
    computes_compare (computes_loc rfl) (computes_loc rfl)
  induction k generalizing i with
  | zero =>
    have hi : i = A.length := by omega
    subst i
    simp [env] at ht
    rw [orderOf_eq] at ht
    simpa [env,Edges.bool,Edges.yes] using (show done potLoopBody [potsVal A,.nat A.length,.nat A.length] Edges.yes from
      ⟨_,computes_caseOf ht rfl computes_lit⟩)
  | succ k ih =>
    have hi : i < A.length := by omega
    let x := A[i]
    have hx : (A.map pairVal)[i]? = some (pairVal x) := by simp [x,List.getElem?_eq_getElem hi]
    rw [orderOf_lt hi] at ht
    have hc : Computes program (.empty :: env)
        (.call ⟨"potLoop","s005"⟩ 22 [.get ⟨"potLoop","s006"⟩ (.loc ⟨"potLoop","s007"⟩ 1)
          (.loc ⟨"potLoop","s008"⟩ 3)])
        (Edges.bool (potGood x)) _ :=
      computes_call (obtains_one (computes_get_inside (computes_loc rfl) (computes_loc rfl) hx))
        rfl rfl (signed_computes edges_has x.1 x.2)
    have hl : A.drop i = x :: A.drop (i+1) := List.drop_eq_getElem_cons hi
    rw [hl]
    simp only [List.all_cons]
    cases hg : potGood x
    · rw [hg] at hc
      exact ⟨_,computes_caseOf ht rfl (computes_caseOf hc rfl computes_lit)⟩
    · rw [hg] at hc
      obtain ⟨_,hr⟩ := ih (i+1) (by omega) (computes_compare (computes_loc rfl) (computes_loc rfl))
      exact ⟨_,computes_caseOf ht rfl (computes_caseOf hc rfl (computes_call
        (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_add (computes_loc rfl) computes_lit)))
        rfl rfl hr))⟩

theorem potComputes (A : List (Nat × Nat)) (n : Nat) :
  done potBody [potsVal A,.nat n] (Edges.bool ((A.length == n) && A.all potGood)) := by
  by_cases hl : A.length = n
  · subst n
    simp
    have hlen : Computes program [potsVal A,.nat A.length]
      (.len ⟨"pot","s002"⟩ (.loc ⟨"pot","s003"⟩ 0)) (.nat A.length) (localQuote.price + lenOf A.length) := by
        simpa [potsVal] using (computes_len_tuple (P := program) (s := ⟨"pot","s002"⟩)
          (computes_loc (env := [potsVal A,.nat A.length]) (s := ⟨"pot","s003"⟩) (i := 0) (v := potsVal A) rfl))
    have hc : Computes program [potsVal A,.nat A.length]
        (.call ⟨"pot","s001"⟩ 8 [.len ⟨"pot","s002"⟩ (.loc ⟨"pot","s003"⟩ 0),.loc ⟨"pot","s004"⟩ 1])
        Edges.yes ((localQuote.price + lenOf A.length) + localQuote.price + callQuote.price + cmpPrice A.length A.length) := by
      simpa [Edges.bool,Edges.yes] using (computes_call (obtains_two hlen (computes_loc rfl)) (P := program) rfl rfl (eq_computes A.length A.length))
    obtain ⟨_,hr⟩ := potLoopComputes A 0 A.length (by simp)
    simp at hr
    exact ⟨_,computes_caseOf hc rfl (computes_call (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) computes_lit)) rfl rfl hr)⟩
  · rw [show (A.length == n) = false by simp [hl]]
    exact potWrongLength A n hl
#print axioms maskComputes
#print axioms potComputes
end LoomE3.ShortestShelf
