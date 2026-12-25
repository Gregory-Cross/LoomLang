import Init
namespace CodeCount691
def envelope (m n q : Nat) : Nat :=
  291 + (18+20*(m+1)+17*m+26*m*(n+1)) +
  (31*(m+1)+17*m*(n+1)) +
  (39+34+26*(m+n+2)+40*(n+1)+38*n*(m+1)) +
  (69+14*(m+1)+26*(n+1)+17*(n+1)) +
  (40*(m+1)+30*(q-1+m)+58*(q-1)+42*(q-1)*(n+1))

def factor (m n q : Nat) : Nat := (m+1)*(n+1)*(q+1)

theorem envelope_le (m n q : Nat) : envelope m n q ≤ 1000 * factor m n q := by
  let F := factor m n q
  have hF : 1 ≤ F := by
    unfold F factor
    exact Nat.mul_pos (Nat.mul_pos (by omega) (by omega)) (by omega)
  have hm : m+1 ≤ F := by
    unfold F factor
    calc
      m+1 ≤ (m+1)*(n+1) := Nat.le_mul_of_pos_right _ (by omega)
      _ ≤ (m+1)*(n+1)*(q+1) := Nat.le_mul_of_pos_right _ (by omega)
  have hn : n+1 ≤ F := by
    unfold F factor
    calc
      n+1 ≤ (m+1)*(n+1) := Nat.le_mul_of_pos_left _ (by omega)
      _ ≤ (m+1)*(n+1)*(q+1) := Nat.le_mul_of_pos_right _ (by omega)
  have hmn : m*(n+1) ≤ F := by
    unfold F factor
    exact Nat.le_trans (Nat.mul_le_mul_right _ (by omega)) (Nat.le_mul_of_pos_right _ (by omega))
  have hnm : n*(m+1) ≤ F := by
    rw [Nat.mul_comm]
    unfold F factor
    exact Nat.le_trans (Nat.mul_le_mul_left _ (by omega)) (Nat.le_mul_of_pos_right _ (by omega))
  have hPow : q-1 ≤ F := by
    unfold F factor
    exact Nat.le_trans (by omega) (Nat.le_mul_of_pos_left _ (Nat.mul_pos (by omega) (by omega)))
  have hPowN : (q-1)*(n+1) ≤ F := by
    unfold F factor
    calc
      (q-1)*(n+1) ≤ (q+1)*(n+1) := Nat.mul_le_mul_right _ (by omega)
      _ = (n+1)*(q+1) := Nat.mul_comm _ _
      _ ≤ (m+1)*((n+1)*(q+1)) := Nat.le_mul_of_pos_left _ (by omega)
      _ = (m+1)*(n+1)*(q+1) := (Nat.mul_assoc _ _ _).symm
  unfold envelope
  change _ ≤ 1000*F
  simp only [Nat.mul_add, Nat.mul_assoc] at *
  omega
end CodeCount691
#print axioms CodeCount691.envelope_le
