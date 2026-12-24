import PlanarDarts
namespace RotationCertificate
abbrev Rows := List (List Nat)
def cell (T : Rows) (i j : Nat) : Nat := (((T[i]?).getD [])[j]?).getD 0
def root (A : Rows) (u : Nat) := cell A u 0
def depth (A : Rows) (u : Nat) := cell A u 1
def parentEdge (A : Rows) (u : Nat) := cell A u 2
def edgeRoot (A G : Rows) (i : Nat) := root A (cell G i 0)
def faceRoot (A H D : Rows) (i : Nat) := root A (cell D (cell H i 0) 0)
def nextSpec (i n : Nat) : Nat := if i+1=n then 0 else i+1
def countFrom (f : Nat → Nat) (rt i : Nat) : Nat → Nat
  | 0 => 0
  | k+1 => (if f i=rt then 1 else 0)+countFrom f rt (i+1) k

def DartFact (D R H : Rows) (d u t : Nat) : Prop :=
  ∃ (rp h fp : Nat) (rr ff : List Nat),
    D[d]?=some [u,rp,h,fp,t] ∧ R[u]?=some rr ∧ rr[rp]?=some d ∧
    H[h]?=some ff ∧ ff[fp]?=some d

def LinkFact (A G : Rows) (u r dep pe : Nat) : Prop :=
  (dep=0 ∧ r=u ∧ pe=G.length) ∨
  ∃ w rw dw ew : Nat, pe<G.length ∧ (G[pe]?=some [u,w] ∨ G[pe]?=some [w,u]) ∧
    A[w]?=some [rw,dw,ew] ∧ rw=r ∧ dw+1=dep

def FaceCycle (H R D : Rows) : Prop :=
  ∀ (h j : Nat) (row : List Nat), H[h]?=some row → j<row.length →
    ∃ (d d' u rp : Nat) (rr : List Nat),
      row[j]?=some d ∧ d<D.length ∧ row[nextSpec j row.length]?=some d' ∧
      R[u]?=some rr ∧ rr[rp]?=some (opposite d) ∧
      rr[nextSpec rp rr.length]?=some d' ∧
      ∃ oh ofp ot, D[opposite d]?=some [u,rp,oh,ofp,ot]

/-- Pure mathematical facts, independent of Loom; ordered lists keep edge IDs.
    Coverage and inverse occurrence witnesses ensure rotations and faces
    partition the dart universe. Forest links and equal roots on every edge
    certify connected components. Euler counts use natural addition. -/
structure Certificate (n : Nat) (G R D H A : Rows) : Prop where
  rlen : R.length=n
  dlen : D.length=G.length+G.length
  alen : A.length=n
  hlen : H.length≤D.length
  edges : ∀ j<G.length, ∃ u v, G[j]?=some [u,v] ∧ u<n ∧ v<n
  forestRows : ∀ j<n, ∃ r dep pe, A[j]?=some [r,dep,pe] ∧ r<n ∧ dep<n ∧ pe≤G.length
  forestLinks : ∀ u<n, ∃ r dep pe, A[u]?=some [r,dep,pe] ∧ LinkFact A G u r dep pe
  edgeDarts : ∀ j<G.length, ∃ u v, G[j]?=some [u,v] ∧
    root A u=root A v ∧ DartFact D R H (j+j) u (j+j+1) ∧ DartFact D R H (j+j+1) v (j+j)
  allDarts : ∀ d<D.length, ∃ u, u<n ∧ DartFact D R H d u (opposite d)
  rotInverse : ∀ (u i d : Nat) (row : List Nat), R[u]?=some row → row[i]?=some d →
    d<D.length ∧ cell D d 0=u ∧ cell D d 1=i
  faceNonempty : ∀ (h : Nat) (row : List Nat), H[h]?=some row → 0<row.length
  faceInverse : ∀ (h i d : Nat) (row : List Nat), H[h]?=some row → row[i]?=some d →
    d<D.length ∧ cell D d 2=h ∧ cell D d 3=i
  faceCycle : FaceCycle H R D
  euler : ∀ u<n, root A u=u → EulerGuard
    (countFrom (root A) u 0 n) (countFrom (edgeRoot A G) u 0 G.length)
    (countFrom (faceRoot A H D) u 0 H.length)

/-- The two slot maps' global coverage and unique occurrence follow from the
    actual inverse tables, not merely equality of list sizes. -/
def Certificate.rotPositions {n G R D H A} (C : Certificate n G R D H A) : Positions D.length where
  slots := R
  loc d := (cell D d 0,cell D d 1)
  valid d hd := by
    obtain ⟨u,_,rp,h,fp,rr,ff,hm,hr,hrr,hf,hff⟩ := C.allDarts d hd
    exact ⟨rr,by simpa [cell,hm] using hr,by simpa [cell,hm] using hrr⟩
  inverse u row i d hr hi := by
    obtain ⟨hd,h0,h1⟩ := C.rotInverse u i d row hr hi
    exact ⟨hd,by simp [h0,h1]⟩

def Certificate.facePositions {n G R D H A} (C : Certificate n G R D H A) : Positions D.length where
  slots := H
  loc d := (cell D d 2,cell D d 3)
  valid d hd := by
    obtain ⟨u,_,rp,h,fp,rr,ff,hm,hr,hrr,hf,hff⟩ := C.allDarts d hd
    exact ⟨ff,by simpa [cell,hm] using hf,by simpa [cell,hm] using hff⟩
  inverse u row i d hr hi := by
    obtain ⟨hd,h0,h1⟩ := C.faceInverse u i d row hr hi
    exact ⟨hd,by simp [h0,h1]⟩

theorem Certificate.rotUnique {n G R D H A} (C : Certificate n G R D H A) {u v i j d : Nat} {row col : List Nat}
    (hu:R[u]?=some row) (hv:R[v]?=some col) (hi:row[i]?=some d) (hj:col[j]?=some d) :
    u=v ∧ i=j := C.rotPositions.unique hu hi hv hj

theorem Certificate.faceUnique {n G R D H A} (C : Certificate n G R D H A) {u v i j d : Nat} {row col : List Nat}
    (hu:H[u]?=some row) (hv:H[v]?=some col) (hi:row[i]?=some d) (hj:col[j]?=some d) :
    u=v ∧ i=j := C.facePositions.unique hu hi hv hj

#print axioms Certificate.rotUnique
#print axioms Certificate.faceUnique
end RotationCertificate
