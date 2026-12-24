namespace Generated
-- Deliberately false: kernel must refuse, even though the recursive equation alone is self-equality.
example (x : Value) : program.value 0 [x] = some (.nat 7) := by
  rw [loop_none]
end Generated
