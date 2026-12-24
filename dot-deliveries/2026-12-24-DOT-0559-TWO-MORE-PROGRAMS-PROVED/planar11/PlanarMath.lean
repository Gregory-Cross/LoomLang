import Init
/- Pure finite combinatorial part; no Loom imports, topology classification separate. -/
namespace RotationCertificate
abbrev Edge := Nat × Nat
inductive Connected (G : List Edge) : Nat → Nat → Prop where
  | refl (u) : Connected G u u
  | edge {u v} : (u,v) ∈ G ∨ (v,u) ∈ G → Connected G u v
  | trans {u v w} : Connected G u v → Connected G v w → Connected G u w

theorem Connected.symm {G : List Edge} {u v : Nat} (h : Connected G u v) : Connected G v u := by
  induction h with
  | refl u => exact .refl u
  | edge h => exact .edge h.symm
  | trans _ _ a b => exact .trans b a

structure Forest (n : Nat) (G : List Edge) where
  root : Nat → Nat
  depth : Nat → Nat
  parent : Nat → Nat
  endpoints : ∀ e ∈ G, e.1<n ∧ e.2<n
  rootBound : ∀ u<n, root u<n
  roots : ∀ u<n, depth u=0 → root u=u
  progress : ∀ u<n, depth u>0 →
    parent u<n ∧ root (parent u)=root u ∧ depth (parent u)+1=depth u ∧
    ((u,parent u) ∈ G ∨ (parent u,u) ∈ G)
  constantEdge : ∀ e ∈ G, root e.1=root e.2

theorem rootReach {n G} (F : Forest n G) (u : Nat) (hu:u<n) : Connected G u (F.root u) := by
  have aux : ∀ d u, F.depth u=d → u<n → Connected G u (F.root u) := by
    intro d
    induction d with
    | zero =>
      intro u he hu
      rw [F.roots u hu he]
      exact .refl u
    | succ d ih =>
      intro u he hu
      have hp : F.depth u>0 := by omega
      obtain ⟨hb,hr,hd,he'⟩ := F.progress u hu hp
      have hh : F.depth (F.parent u)=d := by omega
      have h := ih (F.parent u) hh hb
      rw [hr] at h
      exact .trans (.edge he') h
  exact aux _ u rfl hu

theorem rootSameOnPath {n G} (F : Forest n G) {u v} (h : Connected G u v) :
    F.root u=F.root v := by
  induction h with
  | refl => rfl
  | edge h => rcases h with h|h; exact F.constantEdge _ h; exact (F.constantEdge _ h).symm
  | trans _ _ h₁ h₂ => exact h₁.trans h₂

theorem exactComponents {n G} (F:Forest n G) {u v} (hu:u<n) (hv:v<n) :
    Connected G u v ↔ F.root u=F.root v := by
  refine ⟨rootSameOnPath F,?_⟩
  intro he
  have h₁ := rootReach F u hu
  have h₂ := rootReach F v hv
  rw [he] at h₁
  exact .trans h₁ h₂.symm

/-- General finite table with mutually inverse occurrence and lookup. -/
structure Positions (num : Nat) where
  slots : List (List Nat)
  loc : Nat → Nat × Nat
  valid : ∀ d<num, ∃ row, slots[(loc d).1]?=some row ∧ row[(loc d).2]?=some d
  inverse : ∀ (r : Nat) (row : List Nat) (i d : Nat), slots[r]?=some row → row[i]?=some d → d<num ∧ loc d=(r,i)

theorem Positions.coverage {n} (P : Positions n) {d} (hd:d<n) :
    ∃ (r : Nat) (row : List Nat) (i : Nat), P.slots[r]?=some row ∧ row[i]?=some d :=
  let ⟨row,hr,hi⟩ := P.valid d hd
  ⟨(P.loc d).1,row,(P.loc d).2,hr,hi⟩

theorem Positions.unique {n} (P : Positions n) {r s i j d : Nat} {row col : List Nat}
    (hr:P.slots[r]?=some row) (hi:row[i]?=some d)
    (hs:P.slots[s]?=some col) (hj:col[j]?=some d) : r=s ∧ i=j := by
  have h₁ := (P.inverse r row i d hr hi).2
  have h₂ := (P.inverse s col j d hs hj).2
  have h := h₁.symm.trans h₂
  exact ⟨congrArg Prod.fst h,congrArg Prod.snd h⟩

/-- Per component ledger checked by Euler guard; Nat addition avoids truncation. -/
def EulerGuard (vertices edges faces : Nat) : Prop :=
  if edges=0 then vertices=1 ∧ faces=0 else vertices+faces=edges+2

theorem isolatedEuler {v e f : Nat} (he:e=0) (h:EulerGuard v e f) : v=1 ∧ f=0 := by
  simpa [EulerGuard,he] using h

theorem edgeEuler {v e f : Nat} (he:e>0) (h:EulerGuard v e f) : v+f=e+2 := by
  have hn:e≠0 := by omega
  simpa [EulerGuard,hn] using h

/-- Alternating two loops on one vertex have one boundary component; genus-one Euler fails. -/
theorem torusEulerReject : ¬ EulerGuard 1 2 1 := by simp [EulerGuard]
#print axioms exactComponents
#print axioms Positions.coverage
#print axioms Positions.unique
#print axioms edgeEuler
#print axioms torusEulerReject
end RotationCertificate
