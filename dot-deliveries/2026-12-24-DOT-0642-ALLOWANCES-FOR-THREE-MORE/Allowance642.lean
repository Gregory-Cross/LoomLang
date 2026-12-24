import LoomE3.Width
import LoomE3.Allowance
namespace LoomE3.Allow642

def cmpB (d:Nat) := 4*d+4+4*bits (4*d+4)
def addB (d:Nat) := 5*d+3+4*bits (4*d+4)
def subB (d:Nat) := 5*d+2+4*bits (4*d+4)
theorem cmp_bound {x y d : Nat} (hx : bits x ≤ d) (hy : bits y ≤ d) :
    (compareQuote x y).work ≤ cmpB d ∧ (compareQuote x y).cons ≤ 2 := by
  have hp : pw (bits x) (bits y) ≤ bits (4*d+4) := bits_mono (by omega)
  have hm : max (bits x) (bits y) ≤ d := by omega
  unfold compareQuote cmpB
  dsimp only
  split <;> simp only [Quote.known] <;> omega
theorem add_bound {x y d : Nat} (hx : bits x ≤ d) (hy : bits y ≤ d) :
    (addQuote x y).work ≤ addB d ∧ (addQuote x y).cons ≤ d+1 := by
  have hp : pw (bits x) (bits y) ≤ bits (4*d+4) := bits_mono (by omega)
  have hm : max (bits x) (bits y) ≤ d := by omega
  have hc := (add_range x y).2
  unfold addQuote addB addHi at *
  dsimp only
  omega
theorem sub_bound {x y d : Nat} (hx : bits x ≤ d) (hy : bits y ≤ d) :
    (subQuote x y).work ≤ subB d ∧ (subQuote x y).cons ≤ d := by
  have hp : pw (bits x) (bits y) ≤ bits (4*d+4) := bits_mono (by omega)
  have hm : max (bits x) (bits y) ≤ d := by omega
  have hc := bits_mono (Nat.sub_le x y)
  unfold subQuote subB
  dsimp only
  omega

-- Pell's positive continuant envelope: multiplication by a visible a and addition.
theorem continuant_bound {a p q U : Nat} (hp:p≤U) (hq:q≤U) :
    a*p+q ≤ (a+1)*U := by
  have hm := Nat.mul_le_mul_left a hp
  rw [Nat.add_mul, Nat.one_mul]
  omega
-- Doubling ladder depth: an input below 2^d is crossed by 2^d.
theorem doubling_crosses {x d : Nat} (hx:bits x≤d) : x < 2^d := by
  exact Nat.lt_of_lt_of_le (lt_two_pow_bits x) (Nat.pow_le_pow_right (by decide) hx)

-- Bound exact committed price, not a host cost. Per-event obligations and
-- number of events supplied by the source-specific proof.
theorem total_bound (es : List Event) (w c : Nat)
 (h : ∀ e ∈ es, e.work≤w ∧ e.cons≤c) :
  (total es).W ≤ es.length*w ∧ (total es).C ≤ es.length*c := by
  induction es with
  | nil => simp [total]
  | cons e es ih =>
    have he := h e (by simp)
    have hr := ih (by intro a ha; exact h a (by simp [ha]))
    simp only [total,List.length_cons,Nat.add_mul,Nat.one_mul]
    omega

theorem price_to_grant {P : Program} {x : Value} {p : Pair}
 (hp : Price P none x p) (N w c : Nat)
 (H : ∀ k o, Runs P none x k o → o.result.finished=true →
    o.trace.length≤N ∧ ∀ e∈o.trace,e.work≤w ∧ e.cons≤c) :
    p.W ≤ N*w ∧ p.C ≤ N*c ∧ Finishes P none x ⟨N*w,N*c⟩ := by
  obtain ⟨k,o,run,fin,eq⟩ := hp
  have h := H k o run fin
  have ht := total_bound o.trace w c h.2
  have hw := Nat.mul_le_mul_right w h.1
  have hc := Nat.mul_le_mul_right c h.1
  have hp' : Price P none x p := ⟨k,o,run,fin,eq⟩
  have res : p.W≤N*w ∧ p.C≤N*c := by rw [←eq]; exact ⟨Nat.le_trans ht.1 hw,Nat.le_trans ht.2 hc⟩
  exact ⟨res.1,res.2,(finishes_iff_covers hp' _).2 res⟩

#print axioms cmp_bound
#print axioms add_bound
#print axioms sub_bound
#print axioms continuant_bound
#print axioms doubling_crosses
#print axioms total_bound
#print axioms price_to_grant
end LoomE3.Allow642
