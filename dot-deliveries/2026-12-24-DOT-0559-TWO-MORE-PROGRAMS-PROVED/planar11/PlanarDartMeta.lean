import PlanarRotation
namespace LoomE3.Invert
theorem getTuple {P : Program} {env : List Value} {s : Site} {t i : Expr} {row : List Value}
    (h:Eval P env (.get s t i) (.tuple row)) :
    ∃ xs k, Eval P env t (.tuple xs) ∧ Eval P env i (.nat k) ∧ xs[k]?=some (.tuple row) := by
  obtain ⟨a,b,ha,hb,he⟩ := getInv h
  cases a <;> cases b <;> try cases he
  case tuple.nat xs k =>
    simp only [getEvent] at he
    split at he
    · rename_i w hh
      cases he
      exact ⟨xs,k,ha,hb,hh⟩
    · cases he
#print axioms getTuple
end LoomE3.Invert

namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000
def DartMetaFact (D R H : List Value) (d u t : Nat) : Prop :=
  ∃ (rp h fp : Nat) (rr ff : List Value),
    D[d]?=some (.tuple [.nat u,.nat rp,.nat h,.nat fp,.nat t]) ∧
    R[u]?=some (.tuple rr) ∧ rr[rp]?=some (.nat d) ∧
    H[h]?=some (.tuple ff) ∧ ff[fp]?=some (.nat d)

theorem dartMetaInv (D R H : List Value) (d u t : Nat) (p : Value)
    (he:Eval program [.tuple D,.tuple R,.tuple H,.nat d,.nat u,.nat t] dartMetaBody (.case truth 1 p)) :
    DartMetaFact D R H d u t := by
  have hf := tagTrueNotFalse p
  have hn := tagTrueNotNone p
  obtain ⟨dv,hget,h⟩ := letInv he
  obtain ⟨p0,h0,h⟩ := guardInv h hf hn
  obtain ⟨l,hl,hlit,rfl⟩ := eqCallInv h0
  have he := litInv hlit
  cases he
  obtain ⟨xs,hx,hlen⟩ := lengthNatural hl
  have hin := knownLoc hx rfl
  subst dv
  obtain ⟨D0,d0,hD,hd,hDrow⟩ := getTuple hget
  have hD' := knownLoc hD rfl
  have hd' := knownLoc hd rfl
  cases hD'; cases hd'
  rcases xs with _|⟨uv,xs⟩
  · simp at hlen
  rcases xs with _|⟨rpv,xs⟩
  · simp at hlen
  rcases xs with _|⟨hv,xs⟩
  · simp at hlen
  rcases xs with _|⟨fpv,xs⟩
  · simp at hlen
  rcases xs with _|⟨tv0,xs⟩
  · simp at hlen
  have hz:xs.length=0 := by change xs.length+1+1+1+1+1=5 at hlen; omega
  have hz := List.length_eq_zero_iff.mp hz
  subst xs
  obtain ⟨p1,h1,h⟩ := guardInv h hf hn
  obtain ⟨u0,hu0,hu1,rfl⟩ := eqCallInv h1
  have hu1' := knownLoc hu1 rfl
  cases hu1'
  have huv := knownGet hu0 rfl rfl
  subst uv
  obtain ⟨p2,h2,h⟩ := guardInv h hf hn
  obtain ⟨t0,ht0,ht1,rfl⟩ := eqCallInv h2
  have ht1' := knownLoc ht1 rfl
  cases ht1'
  have htv := knownGet ht0 rfl rfl
  subst tv0
  obtain ⟨rp0,hg,h⟩ := letInv h
  have hrp0 := knownGet hg rfl rfl
  subst rp0
  obtain ⟨h0,hg,h⟩ := letInv h
  have hh0 := knownGet hg rfl rfl
  subst h0
  obtain ⟨fp0,hg,h⟩ := letInv h
  have hfp0 := knownGet hg rfl rfl
  subst fp0
  obtain ⟨rrv,hrg,h⟩ := letInv h
  obtain ⟨p3,h3,h⟩ := guardInv h hf hn
  obtain ⟨rp,rl,hrp,hrl,hlt,rfl⟩ := ltCallInv h3
  have hrp' := knownLoc hrp rfl
  subst rpv
  obtain ⟨rr,hrr,hrl⟩ := lengthNatural hrl
  have hrr' := knownLoc hrr rfl
  subst rrv
  obtain ⟨R0,u0,hR,hu,hRrow⟩ := getTuple hrg
  have hR' := knownLoc hR rfl
  have hu' := knownLoc hu rfl
  cases hR'; cases hu'
  obtain ⟨p4,h4,h⟩ := guardInv h hf hn
  obtain ⟨d1,hd1,hd2,rfl⟩ := eqCallInv h4
  have hd2' := knownLoc hd2 rfl
  cases hd2'
  obtain ⟨rr0,rp1,hrr0,hrp1,hrrd⟩ := getNatural hd1
  have hrr0' := knownLoc hrr0 rfl
  have hrp1' := knownLoc hrp1 rfl
  cases hrr0'; cases hrp1'
  obtain ⟨p5,h5,h⟩ := guardInv h hf hn
  obtain ⟨hi,hl,hhi,hhl,hlt2,rfl⟩ := ltCallInv h5
  have hhi' := knownLoc hhi rfl
  subst hv
  obtain ⟨H0,hH0,hHL⟩ := lengthNatural hhl
  have hH0' := knownLoc hH0 rfl
  cases hH0'
  obtain ⟨ffv,hfg,h⟩ := letInv h
  obtain ⟨p6,h6,h⟩ := guardInv h hf hn
  obtain ⟨fp,fl,hfp,hfl,hlt3,rfl⟩ := ltCallInv h6
  have hfp' := knownLoc hfp rfl
  subst fpv
  obtain ⟨ff,hff,hfl⟩ := lengthNatural hfl
  have hff' := knownLoc hff rfl
  subst ffv
  obtain ⟨H0,hi0,hH,hh,hHrow⟩ := getTuple hfg
  have hH' := knownLoc hH rfl
  have hh' := knownLoc hh rfl
  cases hH'; cases hh'
  obtain ⟨p7,h7,h⟩ := guardInv h hf hn
  obtain ⟨d1,hd1,hd2,rfl⟩ := eqCallInv h7
  have hd2' := knownLoc hd2 rfl
  cases hd2'
  obtain ⟨ff0,fp1,hff0,hfp1,hffd⟩ := getNatural hd1
  have hff0' := knownLoc hff0 rfl
  have hfp1' := knownLoc hfp1 rfl
  cases hff0'; cases hfp1'
  exact ⟨rp,hi,fp,rr,ff,hDrow,hRrow,hrrd,hHrow,hffd⟩
#print axioms dartMetaInv
end LoomE3.ShelfPlanar
