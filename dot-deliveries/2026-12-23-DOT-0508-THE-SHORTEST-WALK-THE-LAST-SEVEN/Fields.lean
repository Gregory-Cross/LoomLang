import WalkLoop
namespace LoomE3.ShortestShelf
open Edges

theorem fieldsOfGoodLengths (q : Input)
    (hg : q.G.all (Edge.good q.n) = true)
    (hs : q.S.length = q.n) (ht : q.T.length = q.n) (hp : q.P.length = q.n) :
    HasFields q := by
  intro e he
  obtain ⟨⟨hu,hu'⟩,⟨hv,hv'⟩,hn⟩ := Edge.good_iff.1 (List.all_eq_true.1 hg e he)
  have hsu : e.u-1 < q.S.length := by omega
  have hsv : e.v-1 < q.S.length := by omega
  have htu : e.u-1 < q.T.length := by omega
  have htv : e.v-1 < q.T.length := by omega
  have hpu : e.u-1 < q.P.length := by omega
  have hpv : e.v-1 < q.P.length := by omega
  exact ⟨q.S[e.u-1], q.S[e.v-1],q.T[e.u-1],q.T[e.v-1],q.P[e.u-1],q.P[e.v-1],
    List.getElem?_eq_getElem hsu,List.getElem?_eq_getElem hsv,List.getElem?_eq_getElem htu,
    List.getElem?_eq_getElem htv,List.getElem?_eq_getElem hpu,List.getElem?_eq_getElem hpv⟩

theorem fieldsOfActualEdges (q : Input)
    (hg : done edgesValidBody (Edges.env q.n q.G 0) Edges.yes)
    (hs : q.S.length = q.n) (ht : q.T.length = q.n) (hp : q.P.length = q.n) :
    HasFields q := by
  obtain ⟨p,hp'⟩ := hg
  have ha := edgesValid_computes edges_has q.n q.G
  have he := computesValueUnique hp' ha
  have hw : q.G.all (Edge.good q.n) = true := by
    cases h : q.G.all (Edge.good q.n) <;> simp [h,Edges.yes,Edges.bool] at he ⊢
  exact fieldsOfGoodLengths q hw hs ht hp

/-- Actual mask body rejects before its loop if its length does not equal n. -/
theorem maskWrongLength (A : List Nat) (n : Nat) (h : A.length ≠ n) :
    done maskBody [maskVal A,.nat n] Edges.no := by
  have hlen : Computes program [maskVal A,.nat n]
      (.len ⟨"mask","s002"⟩ (.loc ⟨"mask","s003"⟩ 0)) (.nat A.length) (localQuote.price + Edges.lenOf A.length) := by
    simpa [maskVal] using (computes_len_tuple (P := program) (s := ⟨"mask","s002"⟩)
      (computes_loc (env := [maskVal A,.nat n]) (s := ⟨"mask","s003"⟩) (i := 0) (v := maskVal A) rfl))
  have hc : Computes program [maskVal A,.nat n]
      (.call ⟨"mask","s001"⟩ 8 [.len ⟨"mask","s002"⟩ (.loc ⟨"mask","s003"⟩ 0),.loc ⟨"mask","s004"⟩ 1])
      (Edges.bool (A.length == n)) _ :=
    computes_call (obtains_two hlen (computes_loc rfl)) rfl rfl (eq_computes _ _)
  rw [show (A.length == n) = false by simp [h]] at hc
  exact ⟨_,computes_caseOf hc rfl computes_lit⟩

theorem maskYesLength (A : List Nat) (n : Nat)
    (hy : done maskBody [maskVal A,.nat n] Edges.yes) : A.length = n := by
  by_cases h : A.length = n
  · exact h
  · obtain ⟨p,hp⟩ := hy
    obtain ⟨r,hr⟩ := maskWrongLength A n h
    have he := computesValueUnique hp hr
    cases he

theorem potWrongLength (A : List (Nat × Nat)) (n : Nat) (h : A.length ≠ n) :
    done potBody [potsVal A,.nat n] Edges.no := by
  have hlen : Computes program [potsVal A,.nat n]
      (.len ⟨"pot","s002"⟩ (.loc ⟨"pot","s003"⟩ 0)) (.nat A.length) (localQuote.price + Edges.lenOf A.length) := by
    simpa [potsVal] using (computes_len_tuple (P := program) (s := ⟨"pot","s002"⟩)
      (computes_loc (env := [potsVal A,.nat n]) (s := ⟨"pot","s003"⟩) (i := 0) (v := potsVal A) rfl))
  have hc : Computes program [potsVal A,.nat n]
      (.call ⟨"pot","s001"⟩ 8 [.len ⟨"pot","s002"⟩ (.loc ⟨"pot","s003"⟩ 0),.loc ⟨"pot","s004"⟩ 1])
      (Edges.bool (A.length == n)) _ :=
    computes_call (obtains_two hlen (computes_loc rfl)) rfl rfl (eq_computes _ _)
  rw [show (A.length == n) = false by simp [h]] at hc
  exact ⟨_,computes_caseOf hc rfl computes_lit⟩

theorem potYesLength (A : List (Nat × Nat)) (n : Nat)
    (hy : done potBody [potsVal A,.nat n] Edges.yes) : A.length = n := by
  by_cases h : A.length = n
  · exact h
  · obtain ⟨p,hp⟩ := hy
    obtain ⟨r,hr⟩ := potWrongLength A n h
    have he := computesValueUnique hp hr
    cases he

theorem fieldsFromPrechecks (q : Input)
    (hg : done edgesValidBody (Edges.env q.n q.G 0) Edges.yes)
    (hs : done maskBody [maskVal q.S,.nat q.n] Edges.yes)
    (ht : done maskBody [maskVal q.T,.nat q.n] Edges.yes)
    (hp : done potBody [potsVal q.P,.nat q.n] Edges.yes) :
    HasFields q :=
  fieldsOfActualEdges q hg (maskYesLength _ _ hs) (maskYesLength _ _ ht) (potYesLength _ _ hp)

#print axioms fieldsFromPrechecks
#print axioms maskYesLength
#print axioms potYesLength
end LoomE3.ShortestShelf
