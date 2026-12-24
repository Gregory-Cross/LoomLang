import Borrow
import LoomE4.Refused
import LoomE4.Admission
borrow "E3/LoomE3/Rules.lean" until computes_prim

/-- Every `prim` operation, on operands of any kind. -/
theorem computes_prim {P env s op l r v w p q} (hl : Computes P env l v p) (hr : Computes P env r w q) :
    Computes P env (.prim s op l r) (primEvent op v w).2 (p + q + (primEvent op v w).1.price) := by
  intro k b t
  obtain ⟨t', h'⟩ := obtains_event (s := s) (op := .prim op) (obtains_two hl hr) rfl k b t
  exact ⟨t', reach_move rfl h'⟩

borrow "E3/LoomE3/Rules.lean" from computes_add until computes_len

/-- The bitwise and of two naturals. -/
theorem computes_and {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .band l r) (.nat (x &&& y)) (p + q + (andQuote x y).price) :=
  computes_prim hl hr

/-- The bitwise or of two naturals. -/
theorem computes_or {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .bor l r) (.nat (x ||| y)) (p + q + (orQuote x y).price) :=
  computes_prim hl hr

/-- The bitwise exclusive or of two naturals. -/
theorem computes_xor {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .bxor l r) (.nat (x ^^^ y)) (p + q + (xorQuote x y).price) :=
  computes_prim hl hr

/-- The left shift: x·2^y (`Nat.shiftLeft_eq`). -/
theorem computes_shl {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .shl l r) (.nat (x <<< y)) (p + q + (shlQuote x y).price) :=
  computes_prim hl hr

/-- The right shift: ⌊x/2^y⌋ (`Nat.shiftRight_eq_div_pow`). -/
theorem computes_shr {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .shr l r) (.nat (x >>> y)) (p + q + (shrQuote x y).price) :=
  computes_prim hl hr

/-- The product of two naturals. -/
theorem computes_mul {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .mul l r) (.nat (x * y)) (p + q + (mulQuote x y).price) :=
  computes_prim hl hr

/-- Quotient with remainder of two naturals, for every divisor (`divmod_right`). -/
theorem computes_divmod {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .divmod l r) (.tuple [.nat (x / y), .nat (x % y)]) (p + q + (divmodQuote x y).price) :=
  computes_prim hl hr

borrow "E3/LoomE3/Rules.lean" from computes_len
