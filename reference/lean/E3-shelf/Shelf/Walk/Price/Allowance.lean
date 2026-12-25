import Shelf.Walk.Price.Sharp
set_option linter.all false
namespace LoomE3.WalkAllowance
open Bounds Rounds ShortestShelf
set_option maxRecDepth 100000
set_option maxHeartbeats 4000000
/-- One short form for all three kinds: n points, m edges, p edges named in the certificate, no number above M. -/
def allowance (n m p M : Nat) : Pair :=
  let B := bits (max 6 (max m ((p + 3) * M)))
  let k := 9 * m + 3 * n + 2 * p + 10
  ⟨k * (25 * B + 18 * bits (4 * B + 4) + 55), k * (2 * B + 6)⟩

/-- A certificate of the right form with p edges named in it. Its numbers may be anything up to M: marks other than 0 and 1, edges that aren't there. -/
inductive Formed (n M : Nat) : Value → Nat → Prop
  | distance (S T : List Nat) (P : List (Nat × Nat)) (path : List Nat) (h : finiteForm n M S T P path) : Formed n M (.tuple [.nat 0, nv S, nv T, pvs P, nv path]) path.length
  | noWalk (S : List Nat) (h : noPathForm n M S) : Formed n M (.tuple [.nat 1, nv S]) 0
  | noLeast (v : Nat) (pre cycle post : List Nat) (h : negativeForm M v pre cycle post) :
      Formed n M (.tuple [.nat 2, .nat v, nv pre, nv cycle, nv post]) (pre.length + cycle.length + post.length)

theorem width_le {n m k p M : Nat} (h1 : 1 ≤ n) (hn : n ≤ M) (hk : k ≤ p) : width n m k M ≤ bits (max 6 (max m ((p + 3) * M))) := by
  apply bits_mono
  have a : (k + 1) * M ≤ (p + 3) * M := Nat.mul_le_mul_right _ (by omega)
  have b : 3 * M ≤ (p + 3) * M := Nat.mul_le_mul_right _ (by omega)
  have c : (p + 3) * 1 ≤ (p + 3) * M := Nat.mul_le_mul_left _ (by omega)
  omega

/-- The short form at a smaller width is smaller. -/
theorem widen {B D k : Nat} (h : B ≤ D) : (⟨k * (25 * B + 18 * bits (4 * B + 4) + 55), k * (2 * B + 6)⟩ : Pair) ≤ ⟨k * (25 * D + 18 * bits (4 * D + 4) + 55), k * (2 * D + 6)⟩ := by
  have := bits_mono (show 4 * B + 4 ≤ 4 * D + 4 by omega)
  exact ⟨Nat.mul_le_mul_left _ (by omega), Nat.mul_le_mul_left _ (by omega)⟩

theorem least {n m k M : Nat} : 3 ≤ width n m k M ∧ 5 ≤ bits (4 * width n m k M + 4) := by
  have h : 3 ≤ width n m k M := Nat.le_trans (by decide : 3 ≤ bits 6) (bits_mono (Nat.le_max_left _ _))
  exact ⟨h, Nat.le_trans (by decide : 5 ≤ bits 16) (bits_mono (by omega))⟩

theorem distance_le {n m p M : Nat} (h1 : 1 ≤ n) (hn : n ≤ M) : sharpFinite n m p M ≤ allowance n m p M := by
  refine leT ?_ (widen (width_le (m := m) h1 hn (Nat.le_refl p)))
  obtain ⟨hB, hc⟩ := @least n m p M
  unfold sharpFinite; dsimp only
  generalize width n m p M = B at *
  simp only [finiteBill, maskBill, maskScanBill, maskStep, potBill, potScanBill, potStep, edgesFiniteBill, finiteStep, finiteEdgeBill, forwardBill, backwardBill, ineqBill, boundedBill, walkBill, walkStep, walkEnd, checkBill, dispatchBill, edgesValidBill, edgesValidStep, edgeValidBill, splitBill, arrEnd, edgeEnd, vertexBill, natokBill, signedBill, scalarBill, bill, scale, U, Q, A, S, J, L, T3, F, entryQuote, Quote.price, Quote.known, Pair.le_def, Pair.add_W, Pair.add_C]
  generalize bits (4 * B + 4) = c at *
  obtain ⟨b, rfl⟩ : ∃ b, B = b + 3 := ⟨B - 3, by omega⟩
  obtain ⟨e, rfl⟩ : ∃ e, c = e + 5 := ⟨c - 5, by omega⟩
  -- what the short form has over
  constructor
  · exact Nat.le.intro (k := 7*b*m + 9*b*n + 20*b + 14*e*m + 2*e*n + 4*e*p + 20*e + 143*m + 39*n + 28*p + 129) (by grind)
  · exact Nat.le.intro (k := 2*b*n + 2*b + 12*m + 4*n + 4*p) (by grind)

theorem noWalk_le {n m M : Nat} (h1 : 1 ≤ n) (hn : n ≤ M) : sharpNoPath n m M ≤ allowance n m 0 M := by
  refine leT ?_ (widen (width_le (m := m) h1 hn (Nat.le_refl 0)))
  obtain ⟨hB, hc⟩ := @least n m 0 M
  unfold sharpNoPath; dsimp only
  generalize width n m 0 M = B at *
  simp only [noPathBill, maskBill, maskScanBill, maskStep, edgesForwardBill, forwardStep, forwardBill, checkBill, dispatchBill, edgesValidBill, edgesValidStep, edgeValidBill, splitBill, arrEnd, edgeEnd, vertexBill, natokBill, signedBill, scalarBill, bill, scale, U, Q, A, S, J, L, T3, F, entryQuote, Quote.price, Quote.known, Pair.le_def, Pair.add_W, Pair.add_C]
  generalize bits (4 * B + 4) = c at *
  obtain ⟨b, rfl⟩ : ∃ b, B = b + 3 := ⟨B - 3, by omega⟩
  obtain ⟨e, rfl⟩ : ∃ e, c = e + 5 := ⟨c - 5, by omega⟩
  -- what the short form has over
  constructor
  · exact Nat.le.intro (k := 125*b*m + 60*b*n + 150*b + 90*e*m + 42*e*n + 104*e + 1063*m + 523*n + 1212) (by grind)
  · exact Nat.le.intro (k := 12*b*m + 5*b*n + 14*b + 62*m + 29*n + 68) (by grind)

theorem noLeast_le {n m p q r M : Nat} (h1 : 1 ≤ n) (hn : n ≤ M) : sharpNegative n m M p q r ≤ allowance n m (p + q + r) M := by
  refine leT ?_ (widen (width_le (m := m) h1 hn (show longest p q r ≤ p + q + r by unfold longest; omega)))
  obtain ⟨hB, hc⟩ := @least n m (longest p q r) M
  unfold sharpNegative; dsimp only
  generalize width n m (longest p q r) M = B at *
  simp only [negativeBill, boundedBill, walkBill, walkStep, walkEnd, checkBill, dispatchBill, edgesValidBill, edgesValidStep, edgeValidBill, splitBill, arrEnd, edgeEnd, vertexBill, natokBill, signedBill, scalarBill, bill, scale, U, Q, A, S, J, L, T3, F, entryQuote, Quote.price, Quote.known, Pair.le_def, Pair.add_W, Pair.add_C]
  generalize bits (4 * B + 4) = c at *
  obtain ⟨b, rfl⟩ : ∃ b, B = b + 3 := ⟨B - 3, by omega⟩
  obtain ⟨e, rfl⟩ : ∃ e, c = e + 5 := ⟨c - 5, by omega⟩
  -- what the short form has over
  constructor
  · exact Nat.le.intro (k := 162*b*m + 75*b*n + 77*b + 114*e*m + 54*e*n + 4*e*(p + q + r) + 60*e + 1361*m + 660*n + 28*(p + q + r) + 534) (by grind)
  · exact Nat.le.intro (k := 15*b*m + 6*b*n + 8*b + 77*m + 36*n + 4*(p + q + r) + 16) (by grind)

/-- Whatever the certificate of the right form says: with this much, a run that nobody interrupts returns an answer. -/
theorem enough {n M s t p : Nat} {G : List Edges.Edge} {c : Value} (hM : n ≤ M) (hG : graphForm n M s t G) (hc : Formed n M c p) {k : Pair}
    (hk : allowance n G.length p M ≤ k) :
    ∃ o v, Runs program none (entryInput n s t G c) k o ∧ (∀ o', Runs program none (entryInput n s t G c) k o' → o' = o) ∧
      o.result = .returned v ∧ total o.trace ≤ allowance n G.length p M := by
  cases hc with
  | distance S T P path h =>
    have le := distance_le (m := G.length) (p := path.length) hG.1 hM
    obtain ⟨o, v, _, h1, h2, h3, rfl, h5⟩ := enoughFinite n M s t G S T P path hG h k (leT le hk)
    exact ⟨o, v, h1, h2, h3, leT h5 le⟩
  | noWalk S h =>
    have le := noWalk_le (m := G.length) hG.1 hM
    obtain ⟨o, v, _, h1, h2, h3, rfl, h5⟩ := enoughNoPath n M s t G S hG h k (leT le hk)
    exact ⟨o, v, h1, h2, h3, leT h5 le⟩
  | noLeast v pre cycle post h =>
    have le := noLeast_le (m := G.length) (p := pre.length) (q := cycle.length) (r := post.length) hG.1 hM
    obtain ⟨o, v, _, h1, h2, h3, rfl, h5⟩ := enoughNegative n M s t v G pre cycle post hG h k (leT le hk)
    exact ⟨o, v, h1, h2, h3, leT h5 le⟩
end LoomE3.WalkAllowance
