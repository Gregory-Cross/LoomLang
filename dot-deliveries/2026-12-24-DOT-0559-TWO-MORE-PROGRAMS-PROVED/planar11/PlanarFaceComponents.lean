import PlanarComponents
import PlanarPermutation
namespace RotationCertificate

def dartRoot (A D : Rows) (d : Nat) := root A (cell D d 0)

theorem Certificate.oppositeRoot {n G R D H A} (C:Certificate n G R D H A) {d : Nat} (hd:d<D.length) :
    dartRoot A D (opposite d)=dartRoot A D d := by
  have hj:d/2<G.length := by have h := C.dlen; omega
  obtain ⟨u,v,hG,hroot,hU0,hV0⟩ := C.edgeDarts (d/2) hj
  obtain ⟨rp,h,fp,rr,ff,hU,_,_,_,_⟩ := hU0
  obtain ⟨rp1,h1,fp1,rr1,ff1,hV,_,_,_,_⟩ := hV0
  have hdu : dartRoot A D (d/2+d/2)=root A u := by simp [dartRoot,cell,hU]
  have hdv : dartRoot A D (d/2+d/2+1)=root A v := by simp [dartRoot,cell,hV]
  by_cases h:d%2=0
  · have hEq:d=d/2+d/2 := by omega
    have hop:opposite d=d/2+d/2+1 := by simp [opposite,h]; omega
    calc
      dartRoot A D (opposite d) = root A v := by rw [hop]; exact hdv
      _ = root A u := hroot.symm
      _ = dartRoot A D d := by simpa only [←hEq] using hdu.symm
  · have hEq:d=d/2+d/2+1 := by omega
    have hop:opposite d=d/2+d/2 := by simp [opposite,h]; omega
    calc
      dartRoot A D (opposite d) = root A u := by rw [hop]; exact hdu
      _ = root A v := hroot
      _ = dartRoot A D d := by simpa only [←hEq] using hdv.symm

theorem Certificate.faceSuccRoot {n G R D H A} (C:Certificate n G R D H A) {d : Nat} (hd:d<D.length) :
    dartRoot A D (rotSucc R D (opposite d))=dartRoot A D d := by
  have hOpp : opposite d<D.length := by
    have hd' : d<2*G.length := by have h := C.dlen; omega
    have ho := oppositeBound hd'
    have h := C.dlen
    omega
  have h := (C.rotSuccBound hOpp).2.1
  calc
    dartRoot A D (rotSucc R D (opposite d))=dartRoot A D (opposite d) := congrArg (root A) h
    _=dartRoot A D d := C.oppositeRoot hd

theorem Certificate.faceAllOneComponent {n G R D H A} (C:Certificate n G R D H A) {h : Nat} {row : List Nat}
    (hh : H[h]?=some row) {f : Nat} (hf:row[0]?=some f) :
    ∀ i d : Nat, row[i]?=some d → dartRoot A D d=dartRoot A D f := by
  intro i
  induction i with
  | zero =>
    intro d hd
    have he := Option.some.inj (hd.symm.trans hf)
    subst d
    rfl
  | succ i ih =>
    intro d hd
    have hib := (List.getElem?_eq_some_iff.mp hd).1
    have hip : i<row.length := by omega
    obtain ⟨w,hw⟩ : ∃ w, row[i]?=some w := ⟨_,List.getElem?_eq_getElem hip⟩
    have hwb := (C.faceInverse h i w row hh hw).1
    have hnext := C.faceStep hh hw
    have hidx : nextIndex i row.length=i+1 := by unfold nextIndex; split <;> omega
    rw [hidx] at hnext
    have he := Option.some.inj (hd.symm.trans hnext)
    rw [he,C.faceSuccRoot hwb,ih w hw]

theorem Certificate.rootIdempotent {n G R D H A} (C:Certificate n G R D H A) {u : Nat} (hu:u<n) :
    root A (root A u)=root A u := by
  have h := rootSameOnPath C.forestWitness (rootReach C.forestWitness u hu)
  exact h.symm

#print axioms Certificate.oppositeRoot
#print axioms Certificate.faceAllOneComponent
#print axioms Certificate.rootIdempotent
end RotationCertificate
