import PlanarDecodeRows
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

theorem decodeCell {T : List Value} {row : List Value} {i j a : Nat}
    (ht:T[i]?=some (.tuple row)) (hj:row[j]?=some (.nat a)) :
    RotationCertificate.cell (decodeRows T) i j=a := by
  simp [RotationCertificate.cell,decodeLookup ht,decodeNatLookup hj]

theorem decodeDartFact {D R H : List Value} {d u t : Nat} (h:DartMetaFact D R H d u t) :
    RotationCertificate.DartFact (decodeRows D) (decodeRows R) (decodeRows H) d u t := by
  obtain ⟨rp,h,fp,rr,ff,hd,hr,hrr,hf,hff⟩ := h
  exact ⟨rp,h,fp,rr.map asNat,ff.map asNat,by simpa [asNat] using decodeLookup hd,decodeLookup hr,decodeNatLookup hrr,decodeLookup hf,decodeNatLookup hff⟩

theorem decodeLinkFact {A G : List Value} {u r dep pe : Nat} (h:LinkFact A G u r dep pe) :
    RotationCertificate.LinkFact (decodeRows A) (decodeRows G) u r dep pe := by
  rcases h with h | ⟨w,rw,dw,ew,hp,hg,ha,h1,h2⟩
  · exact Or.inl (by simpa [decodedLength] using h)
  · refine Or.inr ⟨w,rw,dw,ew,by simpa [decodedLength] using hp,?_,?_,h1,h2⟩
    · rcases hg with hg|hg
      · exact Or.inl (by simpa [asNat] using decodeLookup hg)
      · exact Or.inr (by simpa [asNat] using decodeLookup hg)
    · simpa [asNat] using decodeLookup ha

theorem decodedIndexBound {V : List Value} {i : Nat} {row : List Nat}
    (h:(decodeRows V)[i]?=some row) : i<V.length := by
  obtain ⟨hb,_⟩ := List.getElem?_eq_some_iff.mp h
  simpa [decodedLength] using hb

theorem decodeCertificate {n : Nat} {G R D H A : List Value}
    (hc:LocalCertificate n G R D H A) :
    RotationCertificate.Certificate n (decodeRows G) (decodeRows R) (decodeRows D) (decodeRows H) (decodeRows A) := by
  obtain ⟨hR,hD,hA,hH,hG,hAr,hLinks,hDarts,hRot,hFaces,hFaceLocal,hEuler⟩ := hc
  refine ⟨by simpa [decodedLength] using hR,by simpa [decodedLength] using hD,by simpa [decodedLength] using hA,by simpa [decodedLength] using hH,?_,?_,?_,?_,?_,?_,?_,?_,?_,?_⟩
  · intro j hj
    obtain ⟨u,v,hg,hu,hv⟩ := hG j (by omega) (by simpa [decodedLength] using hj)
    exact ⟨u,v,by simpa [asNat] using decodeLookup hg,hu,hv⟩
  · intro j hj
    obtain ⟨r,dep,pe,ha,hr,hd,hpe⟩ := hAr j (by omega) (by omega)
    exact ⟨r,dep,pe,by simpa [asNat] using decodeLookup ha,by omega,by omega,by simpa [decodedLength] using hpe⟩
  · intro j hj
    obtain ⟨r,dep,pe,ha,h⟩ := hLinks j (by omega) (by omega)
    exact ⟨r,dep,pe,by simpa [asNat] using decodeLookup ha,decodeLinkFact h⟩
  · intro j hj
    obtain ⟨u,v,ru,du,eu,rv,dv,ev,hg,ha,hb,hroot,hdu,hdv⟩ := hDarts j (by omega) (by simpa [decodedLength] using hj)
    have hua : RotationCertificate.root (decodeRows A) u=ru := decodeCell ha rfl
    have hva : RotationCertificate.root (decodeRows A) v=rv := decodeCell hb rfl
    exact ⟨u,v,by simpa [asNat] using decodeLookup hg,hua.trans (hroot.trans hva.symm),decodeDartFact hdu,decodeDartFact hdv⟩
  · intro d hd
    obtain ⟨u,hu,h⟩ := allDartMetaExact hD hDarts d (by simpa [decodedLength] using hd)
    exact ⟨u,by omega,decodeDartFact h⟩
  · intro u i d row hu hi
    have hub := decodedIndexBound hu
    obtain ⟨rr,hrr,hslots⟩ := hRot u (by omega) hub
    have hre := Option.some.inj (hu.symm.trans (decodeLookup hrr))
    subst row
    obtain ⟨hib,_⟩ := List.getElem?_eq_some_iff.mp hi
    obtain ⟨d0,fields,hd0,hdb,hD0,h0,h1⟩ := hslots i (by omega) (by simpa using hib)
    have hde := Option.some.inj (hi.symm.trans (decodeNatLookup hd0))
    rw [hde]
    exact ⟨by simpa [decodedLength] using hdb,decodeCell hD0 h0,decodeCell hD0 h1⟩
  · intro h row hh
    have hb := decodedIndexBound hh
    obtain ⟨ff,hff,hpos,_⟩ := hFaces h (by omega) hb
    have he := Option.some.inj (hh.symm.trans (decodeLookup hff))
    subst row
    simpa using hpos
  · intro u i d row hu hi
    have hub := decodedIndexBound hu
    obtain ⟨ff,hff,_,hslots⟩ := hFaces u (by omega) hub
    have hre := Option.some.inj (hu.symm.trans (decodeLookup hff))
    subst row
    obtain ⟨hib,_⟩ := List.getElem?_eq_some_iff.mp hi
    obtain ⟨d0,d',fields,hd0,hdb,hD0,h2,h3,_,_⟩ := hslots i (by omega) (by simpa using hib)
    have hde := Option.some.inj (hi.symm.trans (decodeNatLookup hd0))
    rw [hde]
    exact ⟨by simpa [decodedLength] using hdb,decodeCell hD0 h2,decodeCell hD0 h3⟩
  · intro h j row hh hj
    have hb := decodedIndexBound hh
    obtain ⟨ff,hff,_,_⟩ := hFaces h (by omega) hb
    have he := Option.some.inj (hh.symm.trans (decodeLookup hff))
    subst row
    obtain ⟨d,d',u,rp,rr,hd,hdb,hnext,hr,hrrd,hrnext,oh,ofp,ot,hmeta⟩ := hFaceLocal h j ff hff (by simpa using hj)
    refine ⟨d,d',u,rp,rr.map asNat,decodeNatLookup hd,by simpa [decodedLength] using hdb,?_,decodeLookup hr,decodeNatLookup hrrd,?_,oh,ofp,ot,?_⟩
    · simpa [RotationCertificate.nextSpec,nextIndexSpec] using decodeNatLookup hnext
    · simpa [RotationCertificate.nextSpec,nextIndexSpec] using decodeNatLookup hrnext
    · simpa [asNat] using decodeLookup hmeta
  · intro u hu hroot
    have hroot' : rootOf A u=u := by rwa [rootDecode] at hroot
    have he := hEuler u (by omega) (by omega) hroot'
    unfold eulerSpec at he
    have f1 : RotationCertificate.root (decodeRows A)=rootOf A := funext (rootDecode A)
    have f2 : RotationCertificate.edgeRoot (decodeRows A) (decodeRows G)=edgeRoot A G := funext (edgeRootDecode A G)
    have f3 : RotationCertificate.faceRoot (decodeRows A) (decodeRows H) (decodeRows D)=faceRoot A H D := funext (faceRootDecode A H D)
    simpa [f1,f2,f3,decodedLength,countFromDecode,hA] using he

theorem ordinaryYesCertificate {input : Value} {σ : Schedule} {grant : Pair} {o : Outcome}
    (h : Runs program σ input grant o) (hy:o.result=.returned yes) :
    ∃ (n : Nat) (G R D H A : RotationCertificate.Rows),
      input=.tuple [.nat n,.tuple (encodeRows G),.nat 0,
         .tuple [.tuple (encodeRows R),.tuple (encodeRows D),.tuple (encodeRows H),.tuple (encodeRows A)]] ∧
      RotationCertificate.Certificate n G R D H A := by
  obtain ⟨n,G,R,D,H,A,hshape,hc⟩ := wholeLocalCertificate h hy
  obtain ⟨hR,hD,hA,hH,hG,hAr,hLinks,hDarts,hRot,hFaces,hFaceLocal,hEuler⟩ := hc
  refine ⟨n,decodeRows G,decodeRows R,decodeRows D,decodeRows H,decodeRows A,?_,?_⟩
  · rw [edgeRound hG,rotRound hRot,dartRound hD hDarts,faceRound hFaces,forestRound hAr]
    exact hshape
  · exact decodeCertificate ⟨hR,hD,hA,hH,hG,hAr,hLinks,hDarts,hRot,hFaces,hFaceLocal,hEuler⟩
#print axioms decodeCertificate
#print axioms ordinaryYesCertificate
end LoomE3.ShelfPlanar
