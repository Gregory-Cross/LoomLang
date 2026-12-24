import Meaning
import BitMask
/- The ten statements of A with `binary`, `unary`, `yes`, `Value.none` and the signs `>>>`, `&&&` written out. P is any program, f any place, s any name. -/
namespace Unfolded
open LoomE4 LoomE4.Drawer613
def Wrong (a b : Value) : Prop := ∀ x y : Nat, a = .nat x → b = .nat y → False
theorem outside {a b : Value} (h : Wrong a b) (g : Nat → Nat → Value) : binary g a b = .case ⟨"option", 2⟩ 0 (.tuple []) := by
  cases a <;> cases b <;> first | rfl | exact (h _ _ rfl rfl).elim
variable (P : Program) (f : Nat) (s : String)
example (hd : P.defs[f]? = some (def_eq s)) :
    (∀ x y : Nat, P.value f [.nat x, .nat y] = some (.case ⟨"option", 2⟩ 1 (.nat (if x = y then 1 else 0)))) ∧
    ∀ a b, Wrong a b → P.value f [a, b] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun x y => ?_, fun a b h => ?_⟩ <;> rw [contextual_eq P f s _ _ hd]
  · rfl
  · rw [outside h]
example (hd : P.defs[f]? = some (def_lt s)) :
    (∀ x y : Nat, P.value f [.nat x, .nat y] = some (.case ⟨"option", 2⟩ 1 (.nat (if x < y then 1 else 0)))) ∧
    ∀ a b, Wrong a b → P.value f [a, b] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun x y => ?_, fun a b h => ?_⟩ <;> rw [contextual_lt P f s _ _ hd]
  · rfl
  · rw [outside h]
example (hd : P.defs[f]? = some (def_le s)) :
    (∀ x y : Nat, P.value f [.nat x, .nat y] = some (.case ⟨"option", 2⟩ 1 (.nat (if x ≤ y then 1 else 0)))) ∧
    ∀ a b, Wrong a b → P.value f [a, b] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun x y => ?_, fun a b h => ?_⟩ <;> rw [contextual_le P f s _ _ hd]
  · rfl
  · rw [outside h]
example (hd : P.defs[f]? = some (def_min s)) :
    (∀ x y : Nat, P.value f [.nat x, .nat y] = some (.case ⟨"option", 2⟩ 1 (.nat (if x ≤ y then x else y)))) ∧
    ∀ a b, Wrong a b → P.value f [a, b] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun x y => ?_, fun a b h => ?_⟩ <;> rw [contextual_min P f s _ _ hd]
  · simp only [binary, yes]; grind
  · rw [outside h]
example (hd : P.defs[f]? = some (def_max s)) :
    (∀ x y : Nat, P.value f [.nat x, .nat y] = some (.case ⟨"option", 2⟩ 1 (.nat (if x ≤ y then y else x)))) ∧
    ∀ a b, Wrong a b → P.value f [a, b] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun x y => ?_, fun a b h => ?_⟩ <;> rw [contextual_max P f s _ _ hd]
  · simp only [binary, yes]; grind
  · rw [outside h]
example (hd : P.defs[f]? = some (def_mul s)) :
    (∀ x y : Nat, P.value f [.nat x, .nat y] = some (.case ⟨"option", 2⟩ 1 (.nat (x * y)))) ∧
    ∀ a b, Wrong a b → P.value f [a, b] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun x y => ?_, fun a b h => ?_⟩ <;> rw [contextual_mul P f s _ _ hd]
  · rfl
  · rw [outside h]
example (hd : P.defs[f]? = some (def_bit s)) :
    (∀ x y : Nat, P.value f [.nat x, .nat y] = some (.case ⟨"option", 2⟩ 1 (.nat (x / 2 ^ y % 2)))) ∧
    ∀ a b, Wrong a b → P.value f [a, b] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun x y => ?_, fun a b h => ?_⟩ <;> rw [contextual_bit P f s _ _ hd]
  · simp only [binary, yes]; rw [Nat.and_one_is_mod, Nat.shiftRight_eq_div_pow]
  · rw [outside h]
example (hd : P.defs[f]? = some (def_quotient s)) :
    (∀ x y q r : Nat, x = y * q + r ∧ r < y → P.value f [.nat x, .nat y] = some (.case ⟨"option", 2⟩ 1 (.nat q))) ∧
    (∀ x : Nat, P.value f [.nat x, .nat 0] = some (.case ⟨"option", 2⟩ 0 (.tuple []))) ∧
    ∀ a b, Wrong a b → P.value f [a, b] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun x y q r h => ?_, fun x => ?_, fun a b h => ?_⟩ <;> rw [contextual_quotient P f s _ _ hd]
  · obtain ⟨rfl, hr⟩ := h
    have hy : 0 < y := by omega
    simp [binary, yes, Nat.ne_of_gt hy, Nat.mul_add_div hy, Nat.div_eq_of_lt hr]
  · rfl
  · rw [outside h]
example (hd : P.defs[f]? = some (def_remainder s)) :
    (∀ x y q r : Nat, x = y * q + r ∧ r < y → P.value f [.nat x, .nat y] = some (.case ⟨"option", 2⟩ 1 (.nat r))) ∧
    (∀ x : Nat, P.value f [.nat x, .nat 0] = some (.case ⟨"option", 2⟩ 0 (.tuple []))) ∧
    ∀ a b, Wrong a b → P.value f [a, b] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun x y q r h => ?_, fun x => ?_, fun a b h => ?_⟩ <;> rw [contextual_remainder P f s _ _ hd]
  · obtain ⟨rfl, hr⟩ := h
    have hy : 0 < y := by omega
    simp [binary, yes, Nat.ne_of_gt hy, Nat.mod_eq_of_lt hr]
  · rfl
  · rw [outside h]
example (hd : P.defs[f]? = some (def_mask s)) :
    (∀ i : Nat, P.value f [.nat i] = some (.case ⟨"option", 2⟩ 1 (.nat (2 ^ i - 1)))) ∧
    ∀ a, (∀ i : Nat, a ≠ .nat i) → P.value f [a] = some (.case ⟨"option", 2⟩ 0 (.tuple [])) := by
  refine ⟨fun i => ?_, fun a h => ?_⟩ <;> rw [contextual_mask P f s _ hd]
  · rfl
  · cases a <;> first | rfl | exact (h _ rfl).elim
end Unfolded
