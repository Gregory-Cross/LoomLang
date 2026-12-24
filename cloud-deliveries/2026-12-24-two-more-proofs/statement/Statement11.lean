import Mine.Rotation
import Mine.Program11
import Shelf.Planar
/- The frozen sentence on program 11, derived from the worker's theorem `ordinaryYesCertificate`; and the worker's program is that of my own reader. -/
namespace Statement11
open LoomE3 MinePlanar
open RotationCertificate (Rows cell Certificate)

theorem same_program : MinePlanar.program = ShelfPlanar.program := rfl

theorem countFrom_eq (f : Nat → Nat) (r n : Nat) (i : Nat) : RotationCertificate.countFrom f r i n = count (fun k => f (i + k) = r) n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    rw [RotationCertificate.countFrom, ih, ← sumTo_count, ← sumTo_count]
    have shift : ∀ (g : Nat → Nat) m, sumTo g (m + 1) = g 0 + sumTo (fun k => g (k + 1)) m := by
      intro g m; induction m with
      | zero => simp [sumTo_succ, sumTo_zero]
      | succ m ih => rw [sumTo_succ, ih, sumTo_succ]; omega
    rw [shift]; simp only [Nat.add_zero, show ∀ k, i + 1 + k = i + (k + 1) by omega]

variable {n : Nat} {G R D H A : Rows}
theorem tables (C : Certificate n G R D H A) :
    Tables n (RotationCertificate.edgesOf G) R H (cell D · 1) (cell D · 2) (cell D · 3) (cell A · 0) (cell A · 1) := by
  have hm : (RotationCertificate.edgesOf G).length = G.length := by simp [RotationCertificate.edgesOf]
  have hD : D.length = 2 * G.length := by have := C.dlen; omega
  have hop : ∀ d, RotationCertificate.opposite d = opposite d := fun _ => rfl
  have ends : ∀ j u v, G[j]? = some [u, v] → tail (RotationCertificate.edgesOf G) (2 * j) = u ∧ tail (RotationCertificate.edgesOf G) (2 * j + 1) = v := by
    intro j u v h; simp [tail, RotationCertificate.edgesOf, h, show (2 * j + 1) / 2 = j by omega]
  have fact : ∀ d, d < 2 * G.length → RotationCertificate.DartFact D R H d (tail (RotationCertificate.edgesOf G) d) (opposite d) := by
    intro d hd
    obtain ⟨u, v, hG, _, h, h'⟩ := C.edgeDarts (d / 2) (by omega)
    obtain ⟨e, e'⟩ := ends _ _ _ hG
    rcases Nat.mod_two_eq_zero_or_one d with hp | hp
    · have : 2 * (d / 2) = d := by omega
      rw [this] at e; rw [e, opposite, ite_eq_left hp]; rwa [show d / 2 + d / 2 = d by omega] at h
    · have : 2 * (d / 2) + 1 = d := by omega
      rw [this] at e'; rw [e', opposite, ite_eq_right (by omega)]
      rwa [show d / 2 + d / 2 + 1 = d by omega, show d / 2 + d / 2 = d - 1 by omega] at h'
  have read : ∀ d, d < 2 * G.length → cell D d 0 = tail (RotationCertificate.edgesOf G) d ∧ (∃ r, R[tail (RotationCertificate.edgesOf G) d]? = some r ∧ r[cell D d 1]? = some d) ∧
      ∃ f, H[cell D d 2]? = some f ∧ f[cell D d 3]? = some d := by
    intro d hd
    obtain ⟨rp, h, fp, rr, ff, h1, h2, h3, h4, h5⟩ := fact d hd
    simp only [cell, h1]
    exact ⟨rfl, ⟨rr, h2, h3⟩, ff, h4, h5⟩
  constructor
  case inside => intro e he; obtain ⟨_, _, _, h⟩ := RotationCertificate.indexedEdge C e he; exact h
  case rows => exact C.rlen
  case rot =>
    intro u r i d hr hi
    obtain ⟨h, h0, h1⟩ := C.rotInverse u i d r hr hi
    exact ⟨by omega, (read d (by omega)).1 ▸ h0, h1⟩
  case rot_all => intro d hd; exact (read d (by omega)).2.1
  case face_all => intro d hd; exact (read d (by omega)).2.2
  case circle =>
    intro h f i d hf hi
    obtain ⟨hd, h2, h3⟩ := C.faceInverse h i d f hf hi
    refine ⟨by omega, h2, h3, ?_⟩
    obtain ⟨x, d', u, rp, rr, hx, _, hn, hr, hrr, hn', oh, ofp, ot, hm'⟩ := C.faceCycle h i f hf (List.getElem?_eq_some_iff.1 hi).1
    rw [hi] at hx; cases hx
    rw [hop] at hrr hm'
    have hu := (read (opposite d) (opposite_lt (by omega))).1
    simp only [cell, hm'] at hu
    refine ⟨d', rr, hn, ?_, ?_⟩
    · rw [← hu]; exact hr
    · simp only [cell, hm']; exact hn'
  case nonempty => intro f hf; obtain ⟨h, hh⟩ := List.mem_iff_getElem?.1 hf; exact C.faceNonempty h f hh
  case root_lt => exact C.forestWitness.rootBound
  case link =>
    intro u hu
    by_cases h : cell A u 1 = 0
    · exact .inl ⟨h, C.forestWitness.roots u hu h⟩
    · obtain ⟨a, b, c, d⟩ := C.forestWitness.progress u hu (Nat.pos_of_ne_zero h)
      exact .inr ⟨_, a, d, b, c⟩
  case edge_root => exact C.forestWitness.constantEdge
  case euler =>
    intro i hi hr
    have h := C.euler i hi hr
    rw [countFrom_eq, countFrom_eq, countFrom_eq, RotationCertificate.EulerGuard] at h
    simp only [Nat.zero_add] at h
    have e1 : count (fun k => RotationCertificate.edgeRoot A G k = i) G.length =
        count (fun e => cell A (tail (RotationCertificate.edgesOf G) (2 * e)) 0 = i) (RotationCertificate.edgesOf G).length := by
      rw [hm]; refine count_congr fun k hk => ?_
      obtain ⟨u, v, hG, _⟩ := C.edges k hk
      rw [(ends _ _ _ hG).1]; simp [RotationCertificate.edgeRoot, RotationCertificate.root, cell, hG]
    have e2 : count (fun k => RotationCertificate.faceRoot A H D k = i) H.length =
        count (fun h => cell A (tail (RotationCertificate.edgesOf G) (at_ (H[h]?.getD []) 0)) 0 = i) H.length := by
      refine count_congr fun k hk => ?_
      have hf := List.getElem?_eq_getElem hk
      have h0 : H[k][0]? = some (H[k][0]'(C.faceNonempty k _ hf)) := List.getElem?_eq_getElem _
      have hd := (C.faceInverse k 0 _ _ hf h0).1
      have := (read _ (hD ▸ hd)).1
      simp only [RotationCertificate.faceRoot, RotationCertificate.root]
      rw [show cell H k 0 = H[k][0]'(C.faceNonempty k _ hf) by simp [cell, hf, h0], this]
      simp [at_, hf, h0]
    rw [e1, e2] at h
    split at h
    · exact .inl (by assumption)
    · exact .inr h

/-- **The frozen sentence.** -/
theorem frozen11 {v : Value} {σ : Schedule} {k : Pair} {o : Outcome} (h : Runs MinePlanar.program σ v k o)
    (hy : o.result = .returned (.case ⟨"planar", 3⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (E : List (Nat × Nat)) (R : List (List Nat)) (rest : List Value),
      v = .tuple [.nat n, .tuple (E.map fun e => .tuple [.nat e.1, .nat e.2]), .nat 0, .tuple (rows R :: rest)] ∧
      (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧ Spherical n E R := by
  obtain ⟨n, G, R, D, H, A, hv, C⟩ := ShelfPlanar.ordinaryYesCertificate (same_program ▸ h) hy
  refine ⟨n, RotationCertificate.edgesOf G, R, [.tuple (ShelfPlanar.encodeRows D), .tuple (ShelfPlanar.encodeRows H), .tuple (ShelfPlanar.encodeRows A)], hv.trans ?_, (tables C).inside, (tables C).spherical⟩
  have : ShelfPlanar.encodeRows G = (RotationCertificate.edgesOf G).map fun e => .tuple [.nat e.1, .nat e.2] := by
    refine List.ext_getElem (by simp [ShelfPlanar.encodeRows, RotationCertificate.edgesOf]) fun i h₁ h₂ => ?_
    have hi : i < G.length := by simpa [ShelfPlanar.encodeRows] using h₁
    obtain ⟨u, w, hG, _⟩ := C.edges i hi
    have hG := (List.getElem?_eq_some_iff.1 hG).2
    simp [ShelfPlanar.encodeRows, ShelfPlanar.encodeRow, RotationCertificate.edgesOf, hG]
  rw [this]; rfl
#print axioms frozen11
end Statement11
