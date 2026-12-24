import Init
/- Kernel lemma for the byte-slicing core of the cutter. The recognizer supplies
   positive span lengths, not arbitrary byte strings. Word/trivia tags do not
   modify bytes. The Python lexical recognizer is not formalized here. -/
inductive Tag where | word | trivia deriving DecidableEq
abbrev Span := Tag × List UInt8

def cut : List UInt8 → List (Tag × Nat) → Option (List Span)
  | bs, [] => if bs.isEmpty then some [] else none
  | bs, (t,n)::ns =>
    if n > 0 ∧ n ≤ bs.length then
      match cut (bs.drop n) ns with
      | none => none
      | some rest => some ((t, bs.take n)::rest)
    else none

def join : List Span → List UInt8
  | [] => []
  | s::ss => s.2 ++ join ss

theorem cut_join (bs : List UInt8) (shape : List (Tag × Nat))
    (out : List Span) (h : cut bs shape = some out) : join out = bs := by
  induction shape generalizing bs out with
  | nil =>
    cases bs with
    | nil => simp [cut] at h; subst out; rfl
    | cons a b => simp [cut] at h
  | cons s ss ih =>
    rcases s with ⟨t,n⟩
    simp only [cut] at h
    split at h
    next hn =>
      cases hx : cut (List.drop n bs) ss with
      | none => simp [hx] at h
      | some rest =>
        rw [hx] at h
        injection h with he
        subst out
        simp only [join, ih _ _ hx]
        exact List.take_append_drop n bs
    next hn => simp at h
#print axioms cut_join
