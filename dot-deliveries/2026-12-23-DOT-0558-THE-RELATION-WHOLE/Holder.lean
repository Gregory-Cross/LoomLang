import Init
/- Exact projection of machine.py Heap.move: check unique slot+generation and
old holder, update only holder. This does not prove C pointer or transit cursor.
Pool/slot edge counts are fixed in this move; ticket count for any block stays. -/
structure Ticket where
  slot : Nat
  generation : Nat
  block : Nat
  holder : Nat
  deriving DecidableEq

def move (ts : List Ticket) (s g src dst : Nat) : List Ticket :=
  ts.map fun t => if t.slot = s ∧ t.generation = g ∧ t.holder = src
    then {t with holder := dst} else t

def handles (ts : List Ticket) := ts.map fun t => (t.slot,t.generation,t.block)

def refs (b : Nat) : List Ticket → Nat
  | [] => 0
  | t :: ts => (if t.block = b then 1 else 0) + refs b ts

theorem move_handles (ts : List Ticket) (s g src dst : Nat) :
    handles (move ts s g src dst) = handles ts := by
  induction ts with
  | nil => rfl
  | cons t ts ih =>
    simp only [handles, move, List.map_cons]
    split <;> simp_all [handles, move]

theorem move_refs (ts : List Ticket) (s g src dst b : Nat) :
    refs b (move ts s g src dst) = refs b ts := by
  induction ts with
  | nil => rfl
  | cons t ts ih =>
    simp only [move, List.map_cons]
    split <;> simp_all [refs, move]

theorem moved_ticket (t : Ticket) (ts : List Ticket) (dst : Nat) :
    move (t :: ts) t.slot t.generation t.holder dst =
    {t with holder := dst} :: move ts t.slot t.generation t.holder dst := by
  simp [move]

-- Real Heap.move ordinary argument transfer is a holder change only. The
-- retained pool and slot contributions are unchanged. Therefore total refs:
theorem move_total (ts : List Ticket) (s g src dst b retained : Nat) :
    retained + refs b (move ts s g src dst) = retained + refs b ts := by
  rw [move_refs]
#print axioms move_handles
#print axioms move_refs
#print axioms moved_ticket
#print axioms move_total
