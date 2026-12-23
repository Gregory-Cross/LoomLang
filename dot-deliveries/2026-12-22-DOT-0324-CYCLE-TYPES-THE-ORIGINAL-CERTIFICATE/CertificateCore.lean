import Std

namespace CertificateCore

-- Zero-based outer words are used in the finite certificate, as in the paper proof.
abbrev Triple := Int × Int × Int
abbrev MapKey := Int × Int × Int × Int × Int
abbrev Support := Triple × Triple × MapKey

def move (s : Triple) (k : MapKey) : Triple :=
  let (x,h,z) := s
  let (L,a,A,C,delta) := k
  let H := h+2*A-a
  (x+L-2*delta,H,z+a*x+2*C-H*L)

def goal (s : Triple) : Bool := s.2.1 == 0 && s.2.2 == 0

def cover (src dst : List Triple) (proofs : List Support) : Bool :=
  proofs.all (fun (s,t,k) => src.contains s && dst.contains t && move s k == t) &&
  dst.all (fun t => proofs.any (fun w => w.2.1 == t))

-- A local mathematical lemma for the abstract finite transition graph.
theorem liftSupports (R : Triple → Triple → Prop) (P Q : Triple → Prop)
    (src dst : List Triple)
    (covers : ∀ t ∈ dst, ∃ s ∈ src, R s t)
    (sound : ∀ s t, P s → R s t → Q t)
    (available : ∀ s ∈ src, P s) : ∀ t ∈ dst, Q t := by
  intro t ht
  obtain ⟨s, hs, hst⟩ := covers t ht
  exact sound s t (available s hs) hst

-- Finite zero-based word checks; these do not themselves prove universal wrapping.
def value0 (p : List Nat) (i : Nat) : Nat := p[i]?.getD 0

def iterate0 (p : List Nat) : Nat → Nat → Nat
  | 0, i => i
  | k+1, i => value0 p (iterate0 p k i)

def cycleLens (p : List Nat) : List Nat :=
  ((List.range p.length).filter (fun i => (List.range p.length).all fun k => i ≤ iterate0 p k i)).map fun i =>
    (((List.range p.length).map (·+1)).find? fun k => iterate0 p k i == i).getD 0

def isPerm0 (w : List Nat) : Bool := decide w.Nodup && w.all (fun x => x < w.length)

def descs (w : List Nat) : List Nat :=
  (List.range w.length).filter fun i => 0 < i && value0 w (i-1) > value0 w i

def inv0 (w : List Nat) : Nat :=
  ((List.range w.length).map fun i => ((List.range w.length).filter fun j => i < j && value0 w i > value0 w j).length).sum

def D0 (w : List Nat) : Int := Int.ofNat (inv0 w) - Int.ofNat (descs w).sum

def sameCycleType (w parts : List Nat) : Bool :=
  let ls := cycleLens w
  ls.length == parts.length && (List.range (w.length+1)).all (fun i => ls.count i == parts.count i)

def rootOK (parts : List Nat) (s : Triple) (w : List Nat) : Bool :=
  isPerm0 w && sameCycleType w parts &&
  s.1 == Int.ofNat w.length - 2*Int.ofNat (descs w).length &&
  2*D0 w == s.2.1*Int.ofNat w.length + s.2.2

-- side: 0 no swap; 1 low boundary; 2 high boundary.
def gadgetOK (parts : List Nat) (side : Nat) (k : MapKey) (w : List Nat) (cut : Nat) (internal : Bool) : Bool :=
  let (L,a,A,C,delta) := k
  let ds := descs w
  let d : Int := if ds.contains cut then 1 else 0
  let ell : Int := if 0 < cut && value0 w (cut-1) ≥ cut then 1 else 0
  let r : Int := if cut < w.length && value0 w cut < cut then 1 else 0
  let c := Int.ofNat (((w.take cut).filter (· ≥ cut)).length)
  let j := Int.ofNat ((ds.filter (· > cut)).length)
  let ii := if side == 1 then w.idxOf (cut-1) else w.idxOf cut
  let sgn : Int := if side == 0 then 0 else if side == 1 then (if ii < cut then 1 else -1) else (if ii < cut then -1 else 1)
  let safe := side == 0 || (side ≤ 2 && parts == [4] && 0 < cut && cut < w.length && ii != cut-1 && ii != cut)
  isPerm0 w && sameCycleType w parts &&
  cut ≤ w.length && (!internal || (0 < cut && cut < w.length)) && safe &&
  L == Int.ofNat w.length && a == Int.ofNat cut &&
  A == 2*c-j-r && C == D0 w + a*(d-ell-r)+sgn &&
  delta == Int.ofNat ds.length-d+ell+r

example : rootOK [2] (0,0,0) [1,0] = true := by decide

#print axioms liftSupports
end CertificateCore
