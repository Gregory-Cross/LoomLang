import PlanarCertificate
namespace RotationCertificate

def rowLength (T : Rows) (u : Nat) := ((T[u]?).getD []).length
def rotSucc (R D : Rows) (d : Nat) :=
  cell R (cell D d 0) (nextIndex (cell D d 1) (rowLength R (cell D d 0)))
def rotPred (R D : Rows) (d : Nat) :=
  cell R (cell D d 0) (prevIndex (cell D d 1) (rowLength R (cell D d 0)))

theorem nextSpecEq {i n : Nat} (hi:i<n) : nextSpec i n=nextIndex i n := by
  unfold nextSpec nextIndex
  split <;> split <;> omega

theorem Certificate.rotSuccBound {n G R D H A} (C:Certificate n G R D H A) {d:Nat} (hd:d<D.length) :
    rotSucc R D d<D.length ∧ cell D (rotSucc R D d) 0=cell D d 0 ∧ rotPred R D (rotSucc R D d)=d := by
  obtain ⟨u,_,rp,h,fp,rr,ff,hm,hr,hrr,hf,hff⟩ := C.allDarts d hd
  have hb := (List.getElem?_eq_some_iff.mp hrr).1
  have hb' := nextBound hb
  let k := nextIndex rp rr.length
  have hs : ∃ w, rr[k]?=some w := ⟨_,List.getElem?_eq_getElem hb'⟩
  obtain ⟨w,hw⟩ := hs
  have hD0 : cell D d 0=u := by simp [cell,hm]
  have hD1 : cell D d 1=rp := by simp [cell,hm]
  have hw' : rr[nextIndex rp rr.length]?=some w := hw
  have he : rotSucc R D d=w := by rw [rotSucc,hD0,hD1]; simp [cell,rowLength,hr,hw']
  obtain ⟨hbw,h0,h1⟩ := C.rotInverse u k w rr hr hw
  rw [he]
  refine ⟨hbw,h0.trans hD0.symm,?_⟩
  rw [rotPred,h0,h1]
  simp [rowLength,hr,k,nextPrev hb,cell,hrr]

theorem Certificate.rotPredBound {n G R D H A} (C:Certificate n G R D H A) {d:Nat} (hd:d<D.length) :
    rotPred R D d<D.length ∧ rotSucc R D (rotPred R D d)=d := by
  obtain ⟨u,_,rp,h,fp,rr,ff,hm,hr,hrr,hf,hff⟩ := C.allDarts d hd
  have hb := (List.getElem?_eq_some_iff.mp hrr).1
  have hb' := prevBound hb
  let k := prevIndex rp rr.length
  have hs : ∃ w, rr[k]?=some w := ⟨_,List.getElem?_eq_getElem hb'⟩
  obtain ⟨w,hw⟩ := hs
  have hD0 : cell D d 0=u := by simp [cell,hm]
  have hD1 : cell D d 1=rp := by simp [cell,hm]
  have hw' : rr[prevIndex rp rr.length]?=some w := hw
  have he : rotPred R D d=w := by rw [rotPred,hD0,hD1]; simp [cell,rowLength,hr,hw']
  obtain ⟨hbw,h0,h1⟩ := C.rotInverse u k w rr hr hw
  rw [he]
  refine ⟨hbw,?_⟩
  rw [rotSucc,h0,h1]
  simp [rowLength,hr,k,prevNext hb,cell,hrr]

def Certificate.system {n G R D H A} (C:Certificate n G R D H A) : DartSystem G.length where
  rotations := by
    have hd : D.length=2*G.length := by have h := C.dlen; omega
    exact hd ▸ C.rotPositions
  faces := by
    have hd : D.length=2*G.length := by have h := C.dlen; omega
    exact hd ▸ C.facePositions
  rotSucc := rotSucc R D
  rotPred := rotPred R D
  bounded d hd := by
    have hdl:d<D.length := by have h := C.dlen; omega
    have hs := (C.rotSuccBound hdl).1
    have hp := (C.rotPredBound hdl).1
    have h := C.dlen
    omega
  inv d hd := by
    have hdl:d<D.length := by have h := C.dlen; omega
    exact ⟨(C.rotSuccBound hdl).2.2,(C.rotPredBound hdl).2⟩

/-- Every listed face follows exactly the permutation obtained by taking the
    opposite dart and then its rotation successor. -/
theorem Certificate.faceStep {n G R D H A} (C:Certificate n G R D H A) {h i d : Nat} {row : List Nat}
    (hh:H[h]?=some row) (hi:row[i]?=some d) :
    row[nextIndex i row.length]?=some (rotSucc R D (opposite d)) := by
  have hib := (List.getElem?_eq_some_iff.mp hi).1
  obtain ⟨d0,d',u,rp,rr,hd,hdb,hnext,hr,hrr,hrot,oh,ofp,ot,hm⟩ := C.faceCycle h i row hh hib
  have he := Option.some.inj (hi.symm.trans hd)
  subst d0
  have hb := (List.getElem?_eq_some_iff.mp hrr).1
  have hn : rotSucc R D (opposite d)=d' := by
    simp [rotSucc,cell,hm,rowLength,hr,← nextSpecEq hb,hrot]
  rw [hn,←nextSpecEq hib]
  exact hnext

#print axioms Certificate.rotSuccBound
#print axioms Certificate.rotPredBound
#print axioms Certificate.faceStep
end RotationCertificate
