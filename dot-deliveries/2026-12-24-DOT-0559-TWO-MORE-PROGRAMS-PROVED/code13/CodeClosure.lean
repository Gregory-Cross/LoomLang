import CodeMath
namespace CodeMath
theorem spanXor {n:Nat} {G:List (List Nat)} (hG:∀ r∈G,Good n r)
    {j:Nat} {a b:List Nat} (ha:Span n G j a) (hb:Span n G j b) :
    Span n G j (wordXor a b) := by
  induction ha generalizing b with
  | zero =>
    cases hb
    rw [wordZero (goodZero n)]
    exact .zero
  | @skip j a ha ih =>
    cases hb with
    | skip hb => exact .skip (ih hb)
    | @add _ r b hr hb =>
      rw [←wordAssoc (spanGood hG ha) (spanGood hG hb) (hG r (List.mem_of_getElem? hr))]
      exact .add hr (ih hb)
  | @add j r a hr ha ih =>
    have hrg := hG r (List.mem_of_getElem? hr)
    cases hb with
    | skip hb =>
      rw [wordAssoc (spanGood hG ha) hrg (spanGood hG hb),wordComm r b,←wordAssoc (spanGood hG ha) (spanGood hG hb) hrg]
      exact .add hr (ih hb)
    | @add _ r' b hr' hb =>
      rw [hr] at hr'
      cases hr'
      rw [xorCancel (spanGood hG ha) (spanGood hG hb) hrg]
      exact .skip (ih hb)

theorem xorZeroIff {n:Nat} {a b:List Nat} (ha:Good n a) (hb:Good n b) :
    wordXor a b=zero n ↔ a=b := by
  constructor
  · intro h
    have e := wordAssoc ha hb hb
    rw [h,wordComm (zero n) b,wordZero hb,xorSelf,hb.1,wordZero ha] at e
    exact e.symm
  · intro h
    subst b
    rw [xorSelf,ha.1]

theorem minPairFromWeight {n:Nat} {G:List (List Nat)} {d:Nat}
    (hG:∀ r∈G,Good n r)
    (witness:∃ w,rowSpan n G w ∧ weight w=d) (hd:0<d)
    (lower:∀ w,rowSpan n G w→0<weight w→d≤weight w) :
    (∃ a b,rowSpan n G a ∧ rowSpan n G b ∧ a≠b ∧ weight (wordXor a b)=d) ∧
    (∀ a b,rowSpan n G a→rowSpan n G b→a≠b→d≤weight (wordXor a b)) := by
  have hz : ∀ k,Span n G k (zero n) := by intro k;induction k with
    | zero => exact .zero
    | succ k ih => exact .skip ih
  obtain ⟨w,hw,hwt⟩ := witness
  constructor
  · refine ⟨w,zero n,hw,hz _,?_,?_⟩
    · exact (weightPositive (spanGood hG hw)).mpr (by omega)
    · rw [wordZero (spanGood hG hw)]
      exact hwt
  · intro a b ha hb hne
    have hx := spanXor hG ha hb
    apply lower _ hx
    exact (weightPositive (spanGood hG hx)).mp (fun h => hne ((xorZeroIff (spanGood hG ha) (spanGood hG hb)).mp h))

#print axioms minPairFromWeight
end CodeMath
