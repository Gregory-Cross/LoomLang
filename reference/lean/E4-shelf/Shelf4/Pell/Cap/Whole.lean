import Shelf4.Pell.Cap.Loop
import Shelf4.Pell.Cap.FinishBound
import Shelf4.Pell.Cap.Main
import Shelf4.Cap.Runs
/-
Program 10: a cap for the price of every question whose six fields are numbers and rows of three numbers, right or wrong.
-/
namespace LoomE4.PellCap
open PellGrant PellBody PellShape Budget PellBound PellLoop PellFinish FinishBound MainRoute Caps
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

/-- The price of the three parts, each with its two widths: a product has a factor of at most `small` digits and nothing has more than `wide`. -/
def startBill (H : Size) : Pair := ⟨bill mainCap (W H), bill mainCap (C H)⟩
def rowBill (H : Size) : Pair := ⟨bill loopCap (W H), bill loopCap (C H)⟩
def endBill (H : Size) : Pair := ⟨bill finishCap (W H), bill finishCap (C H)⟩

/-- The rows one after the other. M grows by the factor a + 1 with each, beginning with that for a0. -/
def rowsBill (B : Nat) : Nat → Nat → List PellBound.Row → Pair
  | _, _, [] => ⟨0, 0⟩
  | M, a, r :: rs => rowBill ⟨B, max (2 * B + 2) (bits (M * (a + 1)))⟩ + rowsBill B (M * (a + 1)) r.2.2 rs
/-- M after the last row: the product of all a + 1, that of a0 with them and that of the last row without. -/
def grown : Nat → Nat → List PellBound.Row → Nat
  | M, _, [] => M
  | M, a, r :: rs => grown (M * (a + 1)) r.2.2 rs

/-- The three prices in numbers, with q the digits of 4w + 4. -/
theorem bits_same (x : Nat) : PellGrant.bits x = LoomE4.bits x := by by_cases h : x = 0 <;> simp [LoomE4.bits, PellGrant.bits, h]
theorem start_page (s w : Nat) : startBill ⟨s, w⟩ = ⟨2 * (s * w) + 10 * s + 105 * w + 100 * LoomE4.bits (4 * w + 4) + 195, 2 * s + 6 * w + 42⟩ := by
  rw [← bits_same]; apply Pair.ext'
  · show 97 * 1 + 2 * (s * w + 5 * (s + w) + 8 * PellGrant.bits (4 * w + 4)) + 2 * (5 * w + 4 * PellGrant.bits (4 * w + 4) + 3) + 19 * (4 * w + 4 * PellGrant.bits (4 * w + 4) + 4) + 6 * (w + 2) +
      2 * (w + 1) + 1 * (w + 2) + 1 * 0 = _
    simp only; omega
  · show 97 * 0 + 2 * (s + w) + 2 * (w + 1) + 19 * 2 + 6 * 0 + 2 * w + 1 * 2 + 1 * 0 = _
    simp only; omega
theorem row_page (s w : Nat) : rowBill ⟨s, w⟩ = ⟨7 * (s * w) + 35 * s + 167 * w + 172 * LoomE4.bits (4 * w + 4) + 227, 7 * s + 18 * w + 50⟩ := by
  rw [← bits_same]; apply Pair.ext'
  · show 110 * 1 + 7 * (s * w + 5 * (s + w) + 8 * PellGrant.bits (4 * w + 4)) + 10 * (5 * w + 4 * PellGrant.bits (4 * w + 4) + 3) + 19 * (4 * w + 4 * PellGrant.bits (4 * w + 4) + 4) + 4 * (w + 2) +
      1 * (w + 1) + 1 * (w + 2) + 1 * 0 = _
    simp only; omega
  · show 110 * 0 + 7 * (s + w) + 10 * (w + 1) + 19 * 2 + 4 * 0 + 1 * w + 1 * 2 + 1 * 0 = _
    simp only; omega
theorem end_page (s w : Nat) : endBill ⟨s, w⟩ = ⟨4 * (s * w) + 20 * s + 64 * w + 72 * LoomE4.bits (4 * w + 4) + 79, 4 * s + 7 * w + 19⟩ := by
  rw [← bits_same]; apply Pair.ext'
  · show 40 * 1 + 4 * (s * w + 5 * (s + w) + 8 * PellGrant.bits (4 * w + 4)) + 3 * (5 * w + 4 * PellGrant.bits (4 * w + 4) + 3) + 7 * (4 * w + 4 * PellGrant.bits (4 * w + 4) + 4) + 0 * (w + 2) +
      0 * (w + 1) + 1 * (w + 2) + 0 * 0 = _
    simp only; omega
  · show 40 * 0 + 4 * (s + w) + 3 * (w + 1) + 7 * 2 + 0 * 0 + 0 * w + 1 * 2 + 0 * 0 = _
    simp only; omega

theorem le_grown (M a : Nat) (rs : List PellBound.Row) : M ≤ grown M a rs := by
  induction rs generalizing M a with
  | nil => exact Nat.le_refl _
  | cons r rs ih => exact Nat.le_trans (Nat.le_mul_of_pos_right _ (by omega)) (ih _ _)

theorem start_budget (H : Size) (K : Pair) : budget H K actualMain = startBill H + K := by
  unfold budget; rw [actual_main_cap]; have h : mainCap 7 = 1 := rfl
  rw [h]; apply Pair.ext' <;> simp [startBill, Pair.add_W, Pair.add_C]
theorem row_budget (H : Size) (K : Pair) : budget H K actualLoop = rowBill H + K := by
  unfold budget; rw [actual_loop_cap]; have h : loopCap 7 = 1 := rfl
  rw [h]; apply Pair.ext' <;> simp [rowBill, Pair.add_W, Pair.add_C]

theorem end_covered {F x y p q odd mode Z : Nat} (h3 : 3 ≤ F) (hx : bits x ≤ F) (hy : bits y ≤ F) (hm : bits mode ≤ F) (ho : odd ≤ 1)
    (hp : bits p ≤ Z) (hq : bits q ≤ Z) (hF : 2 * Z + 2 ≤ F) : (finishModel x y p q odd mode).2 ≤ endBill ⟨Z, F⟩ := by
  have h1 : bits 1 = 1 := by decide
  have pp := mul_width hp hp
  have pq := mul_width hp hq
  have s1 := add_width pp pp
  have s2 := add_width pq pq
  have s3 : bits (sx p) ≤ 2 * Z + 2 := by have := add_width s1 (show bits 1 ≤ Z + Z + 1 by omega); unfold sx; omega
  have o1 := bits_mono ho
  have h := finish_bound (H := ⟨Z, F⟩) h3 hp hx hy (show bits p ≤ F by omega) (show bits q ≤ F by omega) (show bits odd ≤ F by omega) hm
    (show bits (p * p) ≤ F by omega) (show bits (p * q) ≤ F by omega) (show bits (p * p + p * p) ≤ F by omega) (show bits (sx p) ≤ F by omega)
    (show bits (sy p q) ≤ F by unfold sy; omega)
  rwa [full_bill] at h

theorem rows_covered {B d a0 x y mode F : Nat} {rows : List PellBound.Row} (h3 : 3 ≤ F) (hx : bits x ≤ F) (hy : bits y ≤ F) (hm : bits mode ≤ F) (n : Nat) :
    ∀ {i M mp dp ap p2 p1 q2 q1 odd : Nat}, State B d a0 rows M mp dp ap p2 p1 q2 q1 odd → rows.length = i + (n + 1) →
    2 * bits (grown M ap (rows.drop i)) + 2 ≤ F →
    ∃ v p, close prog 100 (n + 1 + 3) 4 (ShelfPell.loopArgs d a0 (rowsV rows) i mp dp ap p2 p1 q2 q1 odd mode x y) = some (v, p) ∧
      p ≤ rowsBill B M ap (rows.drop i) + endBill ⟨bits (grown M ap (rows.drop i)), F⟩ := by
  induction n with
  | zero =>
    intro i M mp dp ap p2 p1 q2 q1 odd h hn hF
    have hi : i < rows.length := by omega
    rcases hrow : rows[i] with ⟨m, z, a⟩
    have hmem : (m, z, a) ∈ rows := by rw [← hrow]; exact List.getElem_mem hi
    have hd : rows.drop i = [(m, z, a)] := by rw [List.drop_eq_getElem_cons hi, hrow, List.drop_eq_nil_of_le (by omega)]
    rw [hd] at hF ⊢
    have hs := h.next hmem
    have hw := h.temps hi hmem
    obtain ⟨hrm, hrz, _⟩ := h.hrows _ hmem
    have hend := end_covered h3 hx hy hm hs.hodd (bits_mono hs.hp1) (bits_mono hs.hq1) hF
    have hfin : ∃ v p, close prog 100 (1 + 2) 3 [.nat x, .nat y, .nat (ap * p1 + p2), .nat (ap * q1 + q2), .nat (1 - odd), .nat mode] = some (v, p) ∧
        p ≤ endBill ⟨bits (M * (ap + 1)), F⟩ := ⟨_, _, finish_exact 1 .., hend⟩
    obtain ⟨v, p, he, hp⟩ := loop_body (H := ⟨B, max (2 * B + 2) (bits (M * (ap + 1)))⟩) (k := 1) (show 1 ≤ max (2 * B + 2) _ by omega) hw
      (by simp only [List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]; exact ⟨h.hap, hrm, h.hdp, hrz⟩) hi
      (by rw [List.getElem?_eq_getElem hi, hrow]) (fun hc => absurd hc (by omega)) hfin
    refine ⟨v, p, he, ?_⟩
    change p ≤ budget _ _ actualLoop at hp
    rw [row_budget] at hp
    simpa [rowsBill, grown, Pair.le_def, Pair.add_W, Pair.add_C] using hp
  | succ n ih =>
    intro i M mp dp ap p2 p1 q2 q1 odd h hn hF
    have hi : i < rows.length := by omega
    rcases hrow : rows[i] with ⟨m, z, a⟩
    have hmem : (m, z, a) ∈ rows := by rw [← hrow]; exact List.getElem_mem hi
    have hd : rows.drop i = (m, z, a) :: rows.drop (i + 1) := by rw [List.drop_eq_getElem_cons hi, hrow]
    rw [hd] at hF ⊢
    have hs := h.next hmem
    have hw := h.temps hi hmem
    obtain ⟨hrm, hrz, _⟩ := h.hrows _ hmem
    let G := grown (M * (ap + 1)) a (rows.drop (i + 1))
    let K := rowsBill B (M * (ap + 1)) a (rows.drop (i + 1)) + endBill ⟨bits G, F⟩
    have hG : M * (ap + 1) ≤ G := le_grown _ _ _
    have hend := end_covered h3 hx hy hm hs.hodd (bits_mono (Nat.le_trans hs.hp1 hG)) (bits_mono (Nat.le_trans hs.hq1 hG)) hF
    have hfin : ∃ v p, close prog 100 (n + 2 + 2) 3 [.nat x, .nat y, .nat (ap * p1 + p2), .nat (ap * q1 + q2), .nat (1 - odd), .nat mode] = some (v, p) ∧ p ≤ K :=
      ⟨_, _, finish_exact (n + 2) .., Nat.le_trans hend.1 (Nat.le_add_left _ _), Nat.le_trans hend.2 (Nat.le_add_left _ _)⟩
    have hnext := ih hs (show rows.length = i + 1 + (n + 1) by omega) hF
    obtain ⟨v, p, he, hp⟩ := loop_body (H := ⟨B, max (2 * B + 2) (bits (M * (ap + 1)))⟩) (k := n + 2) (K := K) (show 1 ≤ max (2 * B + 2) _ by omega) hw
      (by simp only [List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]; exact ⟨h.hap, hrm, h.hdp, hrz⟩) hi
      (by rw [List.getElem?_eq_getElem hi, hrow]) (fun _ => hnext) hfin
    refine ⟨v, p, he, ?_⟩
    change p ≤ budget _ _ actualLoop at hp
    rw [row_budget] at hp
    simp only [rowsBill, grown, Pair.le_def, Pair.add_W, Pair.add_C, K, G] at hp ⊢
    omega

theorem entry_returns {P : Program} {x v : Value} {p : Pair} {n m : Nat} (h : close P n m P.entry [x] = some (v, p))
    (hplain : ∃ d e, P.defs[P.entry]? = some d ∧ d.body = .plain e) : Returns P x v (entryQuote.price + p) := by
  obtain ⟨d, e, hd, he⟩ := hplain
  rcases close_sound P n m P.entry [x] v p h with ⟨d', e', hd', he', hc⟩ | ⟨d', rs, bs, e', hd', he', _, hc⟩
  · cases hd.symm.trans hd'
    cases he.symm.trans he'
    exact program_returns_whole hd he hc
  · cases hd.symm.trans hd'
    rw [he] at he'
    contradiction

/-- The input that run.py hands over; `mode` is 0 there. -/
def input (d x y mode a0 : Nat) (rows : List PellBound.Row) : Value := 
  .tuple [.nat d, .nat x, .nat y, .nat mode, .nat a0, .tuple (rows.map fun r => .tuple [.nat r.1, .nat r.2.1, .nat r.2.2])]
/-- The digits of the longest of d, a0, the numbers of the rows and their count, at least 3. -/
def raw (d a0 : Nat) (rows : List PellBound.Row) : Nat := bits (maxOf ([4, d, a0, rows.length] ++ rows.flatMap fun r => [r.1, r.2.1, r.2.2]))
/-- Room for x, y and mode too. -/
def room (d x y mode a0 : Nat) (rows : List PellBound.Row) : Nat := max (2 * raw d a0 rows + 2) (bits (max x (max y mode)))
/-- The cap: the start, each row, and the comparison at the end with the two squares and the two products before it. -/
def cap (d x y mode a0 : Nat) (rows : List PellBound.Row) : Pair :=
  let B := raw d a0 rows
  let Z := bits (grown 1 a0 rows)
  entryQuote.price + startBill ⟨B + 1, room d x y mode a0 rows⟩ + rowsBill B 1 a0 rows + endBill ⟨Z, max (room d x y mode a0 rows) (2 * Z + 2)⟩

/-- For all numbers, right evidence or wrong: no run pays more than the cap, and with as much there is an answer. -/
theorem capped (d x y mode a0 : Nat) (rows : List PellBound.Row) : Capped ShelfPell.program (input d x y mode a0 rows) (cap d x y mode a0 rows) := by
  let B := raw d a0 rows
  let X := room d x y mode a0 rows
  let Z := bits (grown 1 a0 rows)
  let F := max X (2 * Z + 2)
  have near : ∀ v, v ∈ [4, d, a0, rows.length] ++ rows.flatMap (fun r => [r.1, r.2.1, r.2.2]) → bits v ≤ B := fun v hv => bits_mono (le_maxOf hv)
  have hB : 3 ≤ B := near 4 (by simp)
  have hd : bits d ≤ B := near _ (by simp)
  have ha : bits a0 ≤ B := near _ (by simp)
  have hL : bits rows.length ≤ B := near _ (by simp)
  have hrs : ∀ r ∈ rows, RowFits B r := fun r hr =>
    ⟨near _ (List.mem_append_right _ (List.mem_flatMap.2 ⟨r, hr, by simp⟩)), near _ (List.mem_append_right _ (List.mem_flatMap.2 ⟨r, hr, by simp⟩)),
      near _ (List.mem_append_right _ (List.mem_flatMap.2 ⟨r, hr, by simp⟩))⟩
  have hXB : 2 * B + 2 ≤ X := Nat.le_max_left _ _
  have hXm : bits (max x (max y mode)) ≤ X := Nat.le_max_right _ _
  have hx : bits x ≤ X := Nat.le_trans (bits_mono (by omega)) hXm
  have hy : bits y ≤ X := Nat.le_trans (bits_mono (by omega)) hXm
  have hm : bits mode ≤ X := Nat.le_trans (bits_mono (by omega)) hXm
  have hF1 : X ≤ F := Nat.le_max_left _ _
  have hF2 : 2 * Z + 2 ≤ F := Nat.le_max_right _ _
  have n0 : bits 0 = 1 := by decide
  have n1 : bits 1 = 1 := by decide
  have n2 : bits 2 = 2 := by decide
  have n3 : bits 3 = 2 := by decide
  have n4 : bits 4 = 3 := by decide
  have n5 : bits 5 = 3 := by decide
  have n6 : bits 6 = 3 := by decide
  have t1 := mul_width ha ha
  have t2 := add_width ha (show bits 1 ≤ B by omega)
  have t3 := mul_width t2 t2
  have hlen : (rowsV rows).length = rows.length := by simp [rowsV]
  have hw : ∀ v ∈ mainTemps d x y mode a0 (rowsV rows).length, bits v ≤ X := by
    rw [hlen]
    simp only [mainTemps, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> first | assumption | omega
  have hnext : 0 < (rowsV rows).length → ∃ v p, close prog 100 (rows.length + 1 + 2) 4 (ShelfPell.loopArgs d a0 (rowsV rows) 0 0 1 a0 0 1 1 0 0 mode x y) = some (v, p) ∧
      p ≤ rowsBill B 1 a0 rows + endBill ⟨Z, F⟩ := by
    intro hl
    rw [hlen] at hl
    obtain ⟨n, hn⟩ : ∃ n, rows.length = n + 1 := ⟨rows.length - 1, by omega⟩
    have h := rows_covered (F := F) (by omega) (by omega) (by omega) (by omega) n (State.seed hB hd ha hL hrs) (i := 0) (x := x) (y := y) (mode := mode) (by omega) hF2
    rw [hn]
    exact h
  obtain ⟨v, p, he, hp⟩ := main_body (H := ⟨B + 1, X⟩) (k := rows.length + 1) (show 1 ≤ X by omega) t2 hw hnext
  have hc : close prog 100 (rows.length + 4) prog.entry [input d x y mode a0 rows] = some (v, p) := he
  change p ≤ budget _ _ actualMain at hp
  rw [start_budget] at hp
  refine capped_of_returns (entry_returns hc ⟨_, _, rfl, rfl⟩) ?_
  show _ ≤ entryQuote.price + startBill ⟨B + 1, X⟩ + rowsBill B 1 a0 rows + endBill ⟨Z, F⟩
  simp only [Pair.le_def, Pair.add_W, Pair.add_C] at hp ⊢
  omega
end LoomE4.PellCap
