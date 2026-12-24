import PlanarExtract
import PlanarCertificate
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

def decodeRow : Value → List Nat
  | .tuple xs => xs.map asNat
  | _ => []
def decodeRows (xs : List Value) : List (List Nat) := xs.map decodeRow
def encodeRow (xs : List Nat) : Value := .tuple (xs.map Value.nat)
def encodeRows (xs : List (List Nat)) : List Value := xs.map encodeRow

theorem decodedLength (xs : List Value) : (decodeRows xs).length=xs.length := by simp [decodeRows]

theorem decodeLookup {V row : List Value} {i : Nat}
    (h:V[i]?=some (.tuple row)) :
    (decodeRows V)[i]?=some (row.map asNat) := by
  simp [decodeRows,List.getElem?_map,h,decodeRow]

theorem decodeNatLookup {row : List Value} {i a : Nat}
    (h:row[i]?=some (.nat a)) :
    (row.map asNat)[i]?=some a := by simp [List.getElem?_map,h,asNat]

theorem cellDecode (V : List Value) (i j : Nat) :
    RotationCertificate.cell (decodeRows V) i j = asNat (field (field (.tuple V) i) j) := by
  unfold RotationCertificate.cell decodeRows field
  simp only [List.getElem?_map]
  cases hv:V[i]? with
  | none => rfl
  | some a =>
    cases a with
    | nat n => rfl
    | «case» c k w => rfl
    | tuple xs =>
      simp [decodeRow,List.getElem?_map]
      cases hi:xs[j]? <;> rfl

theorem rootDecode (A : List Value) (i : Nat) :
    RotationCertificate.root (decodeRows A) i=rootOf A i := cellDecode A i 0

theorem edgeRootDecode (A G : List Value) (i : Nat) :
    RotationCertificate.edgeRoot (decodeRows A) (decodeRows G) i=edgeRoot A G i := by
  unfold RotationCertificate.edgeRoot edgeRoot
  rw [cellDecode,rootDecode]

theorem faceRootDecode (A H D : List Value) (i : Nat) :
    RotationCertificate.faceRoot (decodeRows A) (decodeRows H) (decodeRows D) i=faceRoot A H D i := by
  unfold RotationCertificate.faceRoot faceRoot
  rw [cellDecode,cellDecode,rootDecode]

theorem countFromDecode (f : Nat→Nat) (rt i k : Nat) :
    RotationCertificate.countFrom f rt i k=countFrom f rt i k := by
  induction k generalizing i with
  | zero => rfl
  | succ k ih => simp [RotationCertificate.countFrom,countFrom,ih]

theorem natRowRound (row : List Value)
    (h : ∀ i<row.length, ∃ a, row[i]?=some (.nat a)) :
    (row.map asNat).map Value.nat=row := by
  apply List.ext_getElem?
  intro i
  simp only [List.getElem?_map]
  by_cases hi:i<row.length
  · obtain ⟨a,ha⟩ := h i hi; rw [ha]; rfl
  · have hn:row[i]?=none := List.getElem?_eq_none (by omega)
    rw [hn]; rfl

theorem rowsRound (V : List Value)
    (h:∀ i<V.length, ∃ row : List Value, V[i]?=some (.tuple row) ∧
      ∀ j<row.length, ∃ a, row[j]?=some (.nat a)) :
    encodeRows (decodeRows V)=V := by
  apply List.ext_getElem?
  intro i
  simp only [encodeRows,decodeRows,List.getElem?_map]
  by_cases hi:i<V.length
  · obtain ⟨row,hr,hn⟩ := h i hi
    simp [hr,encodeRow,decodeRow,natRowRound row hn]
  · have hn:V[i]?=none := List.getElem?_eq_none (by omega)
    rw [hn]; rfl

theorem edgeRound {G : List Value} {n : Nat} (hG:EdgeRows G n 0) :
    encodeRows (decodeRows G)=G := by
  apply rowsRound
  intro i hi
  obtain ⟨a,b,h,_,_⟩ := hG i (by omega) hi
  refine ⟨[.nat a,.nat b],h,?_⟩
  intro j hj
  have hlt:j<2 := by simpa using hj
  rcases j with _|j
  · exact ⟨a,rfl⟩
  rcases j with _|j
  · exact ⟨b,rfl⟩
  omega

theorem forestRound {A : List Value} {m : Nat} (hA:ForestRows A m 0) :
    encodeRows (decodeRows A)=A := by
  apply rowsRound
  intro i hi
  obtain ⟨a,b,c,h,_,_,_⟩ := hA i (by omega) hi
  refine ⟨[.nat a,.nat b,.nat c],h,?_⟩
  intro j hj
  have hlt:j<3 := by simpa using hj
  rcases j with _|j
  · exact ⟨a,rfl⟩
  rcases j with _|j
  · exact ⟨b,rfl⟩
  rcases j with _|j
  · exact ⟨c,rfl⟩
  omega

theorem dartRound {G A D R H : List Value} (hD:D.length=G.length+G.length)
    (hDarts:EdgeDartFacts G A D R H 0) : encodeRows (decodeRows D)=D := by
  apply rowsRound
  intro i hi
  obtain ⟨u,t,rp,h,fp,_,_,hrow⟩ := allDartMeta hD hDarts i hi
  refine ⟨[.nat u,.nat rp,.nat h,.nat fp,.nat t],hrow,?_⟩
  intro j hj
  have hlt:j<5 := by simpa using hj
  rcases j with _|j
  · exact ⟨u,rfl⟩
  rcases j with _|j
  · exact ⟨rp,rfl⟩
  rcases j with _|j
  · exact ⟨h,rfl⟩
  rcases j with _|j
  · exact ⟨fp,rfl⟩
  rcases j with _|j
  · exact ⟨t,rfl⟩
  omega

theorem rotRound {R D : List Value} (hR:RotationRows R D 0) :
    encodeRows (decodeRows R)=R := by
  apply rowsRound
  intro i hi
  obtain ⟨row,hr,hslots⟩ := hR i (by omega) hi
  refine ⟨row,hr,?_⟩
  intro j hj
  obtain ⟨d,fields,hd,_,_,_,_⟩ := hslots j (by omega) hj
  exact ⟨d,hd⟩

theorem faceRound {H R D : List Value} (hH:FaceRows H R D 0) :
    encodeRows (decodeRows H)=H := by
  apply rowsRound
  intro i hi
  obtain ⟨row,hr,_,hslots⟩ := hH i (by omega) hi
  refine ⟨row,hr,?_⟩
  intro j hj
  obtain ⟨d,d',fields,hd,_,_,_,_,_,_⟩ := hslots j (by omega) hj
  exact ⟨d,hd⟩

#print axioms cellDecode
#print axioms rowsRound
#print axioms edgeRound
#print axioms forestRound
#print axioms dartRound
#print axioms rotRound
#print axioms faceRound
end LoomE3.ShelfPlanar
