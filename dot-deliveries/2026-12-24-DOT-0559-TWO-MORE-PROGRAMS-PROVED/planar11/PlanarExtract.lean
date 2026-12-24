import PlanarEuler
import PlanarDarts
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

theorem allDartMetaExact {G A D R H : List Value} (hD:D.length=G.length+G.length)
    (hDarts:EdgeDartFacts G A D R H 0) (d : Nat) (hd:d<D.length) :
    ∃ u, u<A.length ∧ DartMetaFact D R H d u (RotationCertificate.opposite d) := by
  have hj:d/2<G.length := by omega
  obtain ⟨u,v,ru,du,eu,rv,dv,ev,hG,hAu,hAv,hroot,hU,hV⟩ := hDarts (d/2) (by omega) hj
  have hu:A.length>u := by
    obtain ⟨hu,_⟩ := List.getElem?_eq_some_iff.mp hAu
    exact hu
  have hv:A.length>v := by
    obtain ⟨hv,_⟩ := List.getElem?_eq_some_iff.mp hAv
    exact hv
  by_cases he:d%2=0
  · have hEq:d=d/2+d/2 := by omega
    have hop:RotationCertificate.opposite d=d/2+d/2+1 := by simp [RotationCertificate.opposite,he]; omega
    refine ⟨u,hu,?_⟩
    rw [hop]
    simpa only [← hEq] using hU
  · have hEq:d=d/2+d/2+1 := by omega
    have hop:RotationCertificate.opposite d=d/2+d/2 := by simp [RotationCertificate.opposite,he]; omega
    refine ⟨v,hv,?_⟩
    rw [hop]
    simpa only [← hEq] using hV

def FaceLocal (H R D : List Value) : Prop :=
  ∀ (h j : Nat) (row : List Value), H[h]?=some (.tuple row) → j<row.length →
    ∃ (d d' u rp : Nat) (rr : List Value),
      row[j]?=some (.nat d) ∧ d<D.length ∧
      row[nextIndexSpec j row.length]?=some (.nat d') ∧
      R[u]?=some (.tuple rr) ∧ rr[rp]?=some (.nat (RotationCertificate.opposite d)) ∧
      rr[nextIndexSpec rp rr.length]?=some (.nat d') ∧
      ∃ oh ofp ot, D[RotationCertificate.opposite d]?=some (.tuple [.nat u,.nat rp,.nat oh,.nat ofp,.nat ot])

theorem faceLocal {G A D R H : List Value} (hD:D.length=G.length+G.length)
    (hDarts:EdgeDartFacts G A D R H 0) (hFaces:FaceRows H R D 0) : FaceLocal H R D := by
  intro h j row hh hj
  have hh' := List.getElem?_eq_some_iff.mp hh
  obtain ⟨row0,hh0,hpos,hslots⟩ := hFaces h (by omega) hh'.1
  have he := Option.some.inj (hh.symm.trans hh0)
  cases he
  obtain ⟨d,d',fields,hrow,hd,hDm,h2,h3,hnext,hval⟩ := hslots j (by omega) hj
  obtain ⟨u,hu,rp,fh,fp,rr,ff,hmeta,hrr,hrrd,hff,hffd⟩ := allDartMetaExact hD hDarts d hd
  have hOpp : RotationCertificate.opposite d<D.length := by
    have hd' : d<2*G.length := by omega
    have ho := RotationCertificate.oppositeBound hd'
    omega
  obtain ⟨u1,hu1,rp1,fh1,fp1,rr1,ff1,hmeta1,hrr1,hrrd1,hff1,hffd1⟩ :=
    allDartMetaExact hD hDarts (RotationCertificate.opposite d) hOpp
  have hnxt := faceNextInv D R d (RotationCertificate.opposite d) u1 rp1 fh1 fp1 u rp fh fp (RotationCertificate.opposite (RotationCertificate.opposite d)) rr1 d' hmeta hmeta1 hrr1 hval
  exact ⟨d,d',u1,rp1,rr1,hrow,hd,hnext,hrr1,hrrd1,hnxt,fh1,fp1,_,hmeta1⟩

/-- All checks recovered from actual Runs. The remaining bridge below converts
    these exact source Value rows into a Loom-free mathematical certificate. -/
def LocalCertificate (n : Nat) (G R D H A : List Value) : Prop :=
  R.length=n ∧ D.length=G.length+G.length ∧ A.length=n ∧ H.length≤D.length ∧
  EdgeRows G n 0 ∧ ForestRows A G.length 0 ∧ ForestLinks A G 0 ∧
  EdgeDartFacts G A D R H 0 ∧ RotationRows R D 0 ∧ FaceRows H R D 0 ∧ FaceLocal H R D ∧ EulerRoots A G H D 0

theorem wholeLocalCertificate {input : Value} {σ : Schedule} {grant : Pair} {o : Outcome}
    (h : Runs program σ input grant o) (hy:o.result=.returned yes) :
    ∃ (n : Nat) (G R D H A : List Value),
      input=.tuple [.nat n,.tuple G,.nat 0,.tuple [.tuple R,.tuple D,.tuple H,.tuple A]] ∧ LocalCertificate n G R D H A := by
  obtain ⟨n,G,R,D,H,A,p,hshape,he,hR,hD,hA,hH,⟨p1,hfr⟩,⟨p2,hfl⟩,⟨p3,hed⟩,⟨p4,hrot⟩,⟨p5,hface⟩,⟨p6,heu⟩⟩ := wholePlanGuards h hy
  have hG := edgesValidInv G n 0 p (by omega) he
  have hA0 := forestRowsInv A G.length 0 p1 (by omega) (by simpa only [hA] using hfr)
  have hfl0 := forestLinksInv A G 0 p2 (by omega) hA0 (by simpa only [hA] using hG) (by simpa only [hA] using hfl)
  have hDarts := edgeDartsInv G A D R H 0 p3 (by omega) hA0 (by simpa only [hA] using hG) hed
  have hR0 := rotationsInv R D 0 p4 (by omega) (by simpa only [hR,hD] using hrot)
  have hFaces := facesInv H R D 0 p5 (by omega) (by simpa only [hD] using hface)
  have hFaceLocal := faceLocal hD hDarts hFaces
  have hEuler := eulerInv A G H D R 0 p6 (by omega) hA0 (by simpa only [hA] using hG) hD hDarts hFaces (by simpa only [hA] using heu)
  exact ⟨n,G,R,D,H,A,hshape,hR,hD,hA,by omega,hG,hA0,hfl0,hDarts,hR0,hFaces,hFaceLocal,hEuler⟩
#print axioms allDartMetaExact
#print axioms faceLocal
#print axioms wholeLocalCertificate
end LoomE3.ShelfPlanar
