import Shelf.Loops
/-
Rotation systems of a graph, their faces, and Euler's count for each connected part; and how tables of the kind that program 11 reads
prove them. No Loom in this file.

NOT IN LEAN: that a graph with such a rotation system can be drawn in the plane without crossings. That is a classical theorem about surfaces
(see the README). What is here is only about lists of numbers.
-/
namespace LoomE3.ShelfPlanar

/-! ## What the theorem speaks of

A graph has the points 0, …, n − 1 and a list E of edges, each a pair of points. Loops and repeated edges are allowed. Edge e has two *darts*:
2e goes from its first point to its second, 2e + 1 goes back. -/

/-- The point that dart d leaves. -/
def tail (E : List (Nat × Nat)) (d : Nat) : Nat := let e := (E[d / 2]?).getD (0, 0); if d % 2 = 0 then e.1 else e.2
/-- The other dart of the same edge. -/
def opposite (d : Nat) : Nat := if d % 2 = 0 then d + 1 else d - 1

/-- R gives each point u the darts that leave u, each once and no others: the order in which they stand around u. -/
structure Rotation (n : Nat) (E : List (Nat × Nat)) (R : List (List Nat)) : Prop where
  rows : R.length = n
  each : ∀ u r, R[u]? = some r → r.Nodup ∧ ∀ d, d ∈ r ↔ d < 2 * E.length ∧ tail E d = u

/-- The number after i among 0, …, n − 1 in a circle. -/
def next (i n : Nat) : Nat := if i + 1 = n then 0 else i + 1
/-- Along a face, dart d is followed by d': in the row where the opposite of d stands, d' comes after it, the first after the last. -/
def Step (E : List (Nat × Nat)) (R : List (List Nat)) (d d' : Nat) : Prop :=
  ∃ r i, R[tail E (opposite d)]? = some r ∧ r[i]? = some (opposite d) ∧ r[next i r.length]? = some d'

/-- From a to b in any number of steps, zero included. -/
inductive Chain (S : Nat → Nat → Prop) (a : Nat) : Nat → Prop where
  | refl : Chain S a a
  | step {b c} : Chain S a b → S b c → Chain S a c

/-- u and v lie in one connected part: a walk along edges, in either direction, leads from u to v. -/
def Joined (E : List (Nat × Nat)) : Nat → Nat → Prop := Chain fun a b => (a, b) ∈ E ∨ (b, a) ∈ E
/-- d and e lie on one face. -/
def SameFace (E : List (Nat × Nat)) (R : List (List Nat)) : Nat → Nat → Prop := Chain (Step E R)

open Classical in
/-- How many points the part of u has. -/
noncomputable def points (n : Nat) (E : List (Nat × Nat)) (u : Nat) : Nat := count (Joined E u) n
open Classical in
/-- How many edges it has. -/
noncomputable def edges (E : List (Nat × Nat)) (u : Nat) : Nat := count (fun e => Joined E u (tail E (2 * e))) E.length
open Classical in
/-- How many faces it has. Each face is counted once, at its least dart. -/
noncomputable def faces (E : List (Nat × Nat)) (R : List (List Nat)) (u : Nat) : Nat :=
  count (fun d => Joined E u (tail E d) ∧ ∀ e, SameFace E R d e → d ≤ e) (2 * E.length)

/-- A rotation system in which points − edges + faces is 2 for every connected part that has an edge. -/
def EulerTwo (n : Nat) (E : List (Nat × Nat)) (R : List (List Nat)) : Prop :=
  Rotation n E R ∧ ∀ u, u < n → 0 < edges E u → points n E u + faces E R u = edges E u + 2

/-! ## Chains -/

theorem Chain.trans {S : Nat → Nat → Prop} {a b c} (h : Chain S a b) (h' : Chain S b c) : Chain S a c := by
  induction h' with
  | refl => exact h
  | step _ hs ih => exact ih.step hs
theorem Joined.symm {E a b} (h : Joined E a b) : Joined E b a := by
  induction h with
  | refl => exact .refl
  | step _ hs ih => exact (Chain.refl.step hs.symm).trans ih
/-- What each step keeps is the same at both ends. -/
theorem Chain.keeps {α : Type} {S : Nat → Nat → Prop} {P : Nat → Prop} {f : Nat → α} (hS : ∀ a b, P a → S a b → P b ∧ f b = f a) {a b}
    (h : Chain S a b) (ha : P a) : P b ∧ f b = f a := by
  induction h with
  | refl => exact ⟨ha, rfl⟩
  | step _ hs ih => have := hS _ _ ih.1 hs; exact ⟨this.1, this.2.trans ih.2⟩

theorem opposite_lt {d m} (h : d < 2 * m) : opposite d < 2 * m := by unfold opposite; split <;> omega
theorem opposite_opposite {d} : opposite (opposite d) = d := by unfold opposite; split <;> split <;> omega
theorem next_lt {i n} (h : i < n) : next i n < n := by unfold next; split <;> omega

/-- The two ends of a dart. -/
theorem dart_edge {E d} (h : d < 2 * E.length) : (tail E d, tail E (opposite d)) ∈ E ∨ (tail E (opposite d), tail E d) ∈ E := by
  have hd : d / 2 < E.length := by omega
  have he : opposite d / 2 = d / 2 := by unfold opposite; split <;> omega
  have hm : E[d / 2] ∈ E := List.getElem_mem hd
  unfold tail
  rw [he, List.getElem?_eq_getElem hd]
  by_cases h : d % 2 = 0
  · rw [show opposite d % 2 = 1 by unfold opposite; split <;> omega]; simp [h, hm]
  · rw [show opposite d % 2 = 0 by unfold opposite; split <;> omega]; simp [h, hm]

/-- In a rotation system each dart is followed along its face by exactly one dart, and follows exactly one. So the faces are circles.
That `SameFace`, which only goes forward, is then the same in both directions is proved for accepted tables (`Tables.same_face`). -/
theorem Rotation.one_step {n E R} (h : Rotation n E R) (hE : ∀ e ∈ E, e.1 < n ∧ e.2 < n) {d : Nat} (hd : d < 2 * E.length) :
    (∃ d', d' < 2 * E.length ∧ ∀ e, Step E R d e ↔ e = d') ∧ ∃ d', d' < 2 * E.length ∧ ∀ e, e < 2 * E.length → (Step E R e d ↔ e = d') := by
  have place : ∀ e, e < 2 * E.length → ∃ r, ∃ i, R[tail E e]? = some r ∧ r[i]? = some e ∧ i < r.length := fun e he => by
    have ht : tail E e < R.length := by
      rw [h.rows]; rcases dart_edge he with h | h; exact (hE _ h).1; exact (hE _ h).2
    have hr : R[tail E e]? = some R[tail E e] := List.getElem?_eq_getElem ht
    obtain ⟨i, hi⟩ := List.mem_iff_getElem?.1 (((h.each _ _ hr).2 e).2 ⟨he, rfl⟩)
    exact ⟨_, i, hr, hi, (List.getElem?_eq_some_iff.1 hi).1⟩
  have once : ∀ {u r i j} {a : Nat}, R[u]? = some r → r[i]? = some a → r[j]? = some a → i = j := fun {u r i j a} hr hi hj => by
    obtain ⟨hi', hi⟩ := List.getElem?_eq_some_iff.1 hi
    obtain ⟨hj', hj⟩ := List.getElem?_eq_some_iff.1 hj
    exact (h.each u r hr).1.getElem_inj.1 (hi.trans hj.symm)
  constructor
  · obtain ⟨r, i, hr, hi, hl⟩ := place _ (opposite_lt hd)
    have hn : r[next i r.length]? = some (r[next i r.length]'(next_lt hl)) := List.getElem?_eq_getElem _
    refine ⟨_, (((h.each _ _ hr).2 _).1 (List.mem_of_getElem? hn)).1, fun e => ⟨?_, ?_⟩⟩
    · rintro ⟨r', j, hr', hj, he⟩
      rw [hr] at hr'; cases hr'
      rw [← once hr hi hj, hn] at he; exact (Option.some.inj he).symm
    · rintro rfl; exact ⟨r, i, hr, hi, hn⟩
  · obtain ⟨r, i, hr, hi, hl⟩ := place _ hd
    -- the place before i
    obtain ⟨j, hj, hji⟩ : ∃ j, j < r.length ∧ next j r.length = i := by
      by_cases h0 : i = 0
      · exact ⟨r.length - 1, by omega, by unfold next; split <;> omega⟩
      · exact ⟨i - 1, by omega, by unfold next; split <;> omega⟩
    have hj' : r[j]? = some r[j] := List.getElem?_eq_getElem hj
    obtain ⟨ha, hu⟩ := ((h.each _ _ hr).2 _).1 (List.mem_of_getElem? hj')
    refine ⟨opposite r[j], opposite_lt ha, fun e he => ⟨?_, ?_⟩⟩
    · rintro ⟨r', k, hr', hk, hd'⟩
      have hu' := (((h.each _ _ hr').2 _).1 (List.mem_of_getElem? hd')).2
      rw [hu', hr'] at hr; cases hr
      have hk' := (List.getElem?_eq_some_iff.1 hk).1
      have : next k r.length = next j r.length := (once hr' hd' (by rw [hji]; exact hi))
      have : k = j := by unfold next at this; split at this <;> split at this <;> omega
      subst this
      rw [hj'] at hk; rw [Option.some.inj hk, opposite_opposite]
    · rintro rfl
      exact ⟨r, j, by rw [opposite_opposite, hu]; exact hr, by rw [opposite_opposite]; exact hj', by rw [hji]; exact hi⟩

/-! ## Tables -/

/-- What the lists of a certificate say when program 11 accepts them. H are the faces; dart d stands at place `pos d` of its rotation and
at place `place d` of face number `face d`; `root u` and `depth u` are the root of the tree in which u stands, and the way to it. -/
structure Tables (n : Nat) (E : List (Nat × Nat)) (R H : List (List Nat)) (pos face place root depth : Nat → Nat) : Prop where
  inside : ∀ e ∈ E, e.1 < n ∧ e.2 < n
  rows : R.length = n
  rot : ∀ u r i d, R[u]? = some r → r[i]? = some d → d < 2 * E.length ∧ tail E d = u ∧ pos d = i
  rot_all : ∀ d, d < 2 * E.length → ∃ r, R[tail E d]? = some r ∧ r[pos d]? = some d
  circle : ∀ h f i d, H[h]? = some f → f[i]? = some d → d < 2 * E.length ∧ face d = h ∧ place d = i ∧
    ∃ d' r, f[next i f.length]? = some d' ∧ R[tail E (opposite d)]? = some r ∧ r[next (pos (opposite d)) r.length]? = some d'
  face_all : ∀ d, d < 2 * E.length → ∃ f, H[face d]? = some f ∧ f[place d]? = some d
  nonempty : ∀ f ∈ H, 0 < f.length
  root_lt : ∀ u, u < n → root u < n
  link : ∀ u, u < n → depth u = 0 ∧ root u = u ∨ ∃ w, w < n ∧ ((u, w) ∈ E ∨ (w, u) ∈ E) ∧ root w = root u ∧ depth w + 1 = depth u
  edge_root : ∀ e ∈ E, root e.1 = root e.2
  euler : ∀ i, i < n → root i = i → count (fun e => root (tail E (2 * e)) = i) E.length = 0 ∨
    count (fun v => root v = i) n + count (fun h => root (tail E (at_ (H[h]?.getD []) 0)) = i) H.length =
      count (fun e => root (tail E (2 * e)) = i) E.length + 2

section
variable {n : Nat} {E : List (Nat × Nat)} {R H : List (List Nat)} {pos face place root depth : Nat → Nat} (T : Tables n E R H pos face place root depth)
include T

theorem Tables.tail_lt {d} (h : d < 2 * E.length) : tail E d < n := by
  rcases dart_edge h with h | h
  · exact (T.inside _ h).1
  · exact (T.inside _ h).2

theorem Tables.rotation : Rotation n E R := by
  refine ⟨T.rows, fun u r hr => ⟨?_, fun d => ⟨fun hd => ?_, fun ⟨hd, hu⟩ => ?_⟩⟩⟩
  · refine List.pairwise_iff_getElem.2 fun i j hi hj hij he => ?_
    have h1 := (T.rot u r i r[i] hr (List.getElem?_eq_getElem hi)).2.2
    have h2 := (T.rot u r j r[j] hr (List.getElem?_eq_getElem hj)).2.2
    rw [he] at h1; omega
  · obtain ⟨i, hi⟩ := List.mem_iff_getElem?.1 hd
    exact ⟨(T.rot u r i d hr hi).1, (T.rot u r i d hr hi).2.1⟩
  · obtain ⟨r', hr', hp⟩ := T.rot_all d hd
    rw [hu, hr] at hr'; cases hr'
    exact List.mem_of_getElem? hp

theorem Tables.to_root (k u : Nat) (hk : depth u = k) (hu : u < n) : Joined E u (root u) := by
  induction k generalizing u with
  | zero =>
    rcases T.link u hu with ⟨_, h⟩ | ⟨w, _, _, _, h⟩
    · rw [h]; exact .refl
    · omega
  | succ k ih =>
    rcases T.link u hu with ⟨h, _⟩ | ⟨w, hw, he, hr, h⟩
    · omega
    · have := ih w (by omega) hw
      rw [hr] at this
      exact (Chain.refl.step he).trans this

/-- The parts are the trees. -/
theorem Tables.joined {u v} (hu : u < n) (hv : v < n) : Joined E u v ↔ root v = root u := by
  constructor
  · intro h
    refine (h.keeps (P := fun _ => True) (fun a b _ hs => ⟨trivial, ?_⟩) trivial).2
    rcases hs with h | h
    · exact (T.edge_root _ h).symm
    · exact T.edge_root _ h
  · intro h
    have := T.to_root _ v rfl hv
    rw [h] at this
    exact (T.to_root _ u rfl hu).trans this.symm

/-- A step along a face goes to the next place of the face's row. -/
theorem Tables.step {d d'} (hd : d < 2 * E.length) : Step E R d d' ↔ ∃ f, H[face d]? = some f ∧ f[next (place d) f.length]? = some d' := by
  obtain ⟨f, hf, hp⟩ := T.face_all d hd
  obtain ⟨_, _, _, e, r, he, hr, hn⟩ := T.circle _ f _ d hf hp
  constructor
  · rintro ⟨r', i, hr', hi, hn'⟩
    rw [hr] at hr'; cases hr'
    rw [← (T.rot _ r i _ hr hi).2.2, hn] at hn'
    exact ⟨f, hf, he.trans hn'⟩
  · rintro ⟨f', hf', he'⟩
    rw [hf] at hf'; cases hf'
    obtain ⟨r', hr', hp'⟩ := T.rot_all _ (opposite_lt hd)
    rw [hr] at hr'; cases hr'
    exact ⟨r, _, hr, hp', hn.trans (he.symm.trans he')⟩

theorem Tables.row_chain {h i j d e : Nat} {f : List Nat} (hf : H[h]? = some f) (hi : f[i]? = some d) (hij : i ≤ j) (hj : f[j]? = some e) : SameFace E R d e := by
  induction j generalizing e with
  | zero => obtain rfl : i = 0 := by omega
            rw [hi] at hj; cases hj; exact .refl
  | succ j ih =>
    by_cases hij' : i = j + 1
    · subst hij'; rw [hi] at hj; cases hj; exact .refl
    · have hl := (List.getElem?_eq_some_iff.1 hj).1
      have hj' : f[j]? = some f[j] := List.getElem?_eq_getElem (by omega)
      obtain ⟨hd, hh, hp, _⟩ := T.circle h f j _ hf hj'
      refine (ih (by omega) hj').step ((T.step hd).2 ⟨f, hh ▸ hf, ?_⟩)
      rw [hp, show next j f.length = j + 1 by unfold next; split <;> omega]; exact hj

/-- The faces are the rows of H. -/
theorem Tables.same_face {d e} (hd : d < 2 * E.length) : SameFace E R d e ↔ e < 2 * E.length ∧ face e = face d := by
  constructor
  · intro h
    refine h.keeps (P := (· < 2 * E.length)) (fun a b ha hs => ?_) hd
    obtain ⟨f, hf, hb⟩ := (T.step ha).1 hs
    have := T.circle _ f _ b hf hb
    exact ⟨this.1, this.2.1⟩
  · rintro ⟨he, hh⟩
    obtain ⟨f, hf, hp⟩ := T.face_all d hd
    obtain ⟨f', hf', hq⟩ := T.face_all e he
    rw [hh, hf] at hf'; cases hf'
    have hl := (List.getElem?_eq_some_iff.1 hp).1
    -- on to the last place, then to the first, then to e
    have hlast : f[f.length - 1]? = some f[f.length - 1] := List.getElem?_eq_getElem (by omega)
    have h0 : f[0]? = some f[0] := List.getElem?_eq_getElem (by omega)
    obtain ⟨hz, hh', hp', _⟩ := T.circle _ f _ _ hf hlast
    refine (T.row_chain hf hp (by omega) hlast).trans (.trans (Chain.refl.step ((T.step hz).2 ⟨f, hh' ▸ hf, ?_⟩)) (T.row_chain hf h0 (by omega) hq))
    rw [hp', show next (f.length - 1) f.length = 0 by unfold next; split <;> omega]; exact h0

theorem Tables.face_joined {d e} (hd : d < 2 * E.length) (h : SameFace E R d e) : root (tail E e) = root (tail E d) := by
  refine (h.keeps (P := (· < 2 * E.length)) (f := fun d => root (tail E d)) (fun a b ha hs => ?_) hd).2
  have hb := ((T.same_face ha).1 (Chain.refl.step hs)).1
  obtain ⟨r, i, hr, _, hb'⟩ := hs
  refine ⟨hb, ?_⟩
  have := (T.rot _ r _ b hr hb').2.1
  show root (tail E b) = root (tail E a)
  rw [this]
  rcases dart_edge ha with h | h
  · exact (T.edge_root _ h).symm
  · exact T.edge_root _ h

/-- So counting faces is counting the rows of H. -/
theorem Tables.faces_eq {u} (hu : u < n) : count (fun h => root (tail E (at_ (H[h]?.getD []) 0)) = root u) H.length = faces E R u := by
  classical
  -- the first dart of a row, and the least
  have first : ∀ h, h < H.length → at_ (H[h]?.getD []) 0 < 2 * E.length ∧ face (at_ (H[h]?.getD []) 0) = h := by
    intro h hh
    have h0 : H[h][0]? = some (H[h][0]'(T.nonempty _ (List.getElem_mem hh))) := List.getElem?_eq_getElem _
    obtain ⟨hd, hf, _⟩ := T.circle h _ 0 _ (List.getElem?_eq_getElem hh) h0
    rw [List.getElem?_eq_getElem hh, Option.getD_some, at_, h0]
    exact ⟨hd, hf⟩
  have least : ∀ h, ∃ d, h < H.length → (d < 2 * E.length ∧ face d = h) ∧ ∀ e, e < 2 * E.length ∧ face e = h → d ≤ e := by
    intro h
    by_cases hh : h < H.length
    · obtain ⟨d, hd⟩ := exists_least (P := fun d => d < 2 * E.length ∧ face d = h) _ (first h hh)
      exact ⟨d, fun _ => hd⟩
    · exact ⟨0, fun h => absurd h hh⟩
  obtain ⟨f, hf⟩ := Classical.axiomOfChoice least
  have same : ∀ h, h < H.length → root (tail E (f h)) = root (tail E (at_ (H[h]?.getD []) 0)) := fun h hh =>
    T.face_joined (first h hh).1 ((T.same_face (first h hh).1).2 ⟨(hf h hh).1.1, (hf h hh).1.2.trans (first h hh).2.symm⟩)
  refine count_map (f := f) (fun h hh hr => ⟨(hf h hh).1.1, ?_, fun e he => ?_⟩) (fun h h' hh hh' _ _ e => ?_) fun d hd ⟨hj, hm⟩ => ?_
  · rw [T.joined hu (T.tail_lt (hf h hh).1.1), same h hh]; exact hr
  · have := (T.same_face (hf h hh).1.1).1 he
    exact (hf h hh).2 e ⟨this.1, this.2.trans (hf h hh).1.2⟩
  · rw [← (hf h hh).1.2, e, (hf h' hh').1.2]
  · obtain ⟨r, hr, _⟩ := T.face_all d hd
    have hh := (List.getElem?_eq_some_iff.1 hr).1
    have e : f (face d) = d := Nat.le_antisymm ((hf _ hh).2 d ⟨hd, rfl⟩) (hm _ ((T.same_face hd).2 (hf _ hh).1))
    refine ⟨face d, hh, ?_, e⟩
    rw [← same _ hh, e]; exact (T.joined hu (T.tail_lt hd)).1 hj

/-- **Tables that program 11 accepts prove a rotation system in which each part has Euler's count.** -/
theorem Tables.eulerTwo : EulerTwo n E R := by
  classical
  refine ⟨T.rotation, fun u hu he => ?_⟩
  have hr := T.root_lt u hu
  have hrr : root (root u) = root u := (T.joined hu hr).1 (T.to_root _ u rfl hu)
  have hp : points n E u = count (fun v => root v = root u) n := count_congr fun v hv => T.joined hu hv
  have hk : edges E u = count (fun e => root (tail E (2 * e)) = root u) E.length := count_congr fun e he => T.joined hu (T.tail_lt (by omega))
  rw [hp, hk, ← T.faces_eq hu]
  rcases T.euler _ hr hrr with h | h
  · rw [hk] at he; omega
  · exact h
end

end LoomE3.ShelfPlanar
