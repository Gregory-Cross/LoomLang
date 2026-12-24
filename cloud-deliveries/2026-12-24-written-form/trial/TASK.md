Two programs to write.

P1 (file p1): the greatest common divisor of two numbers. Input: the tuple ⟨a, b⟩ of two whole numbers, both at least 1. Output: the number.
   Examples: ⟨12, 18⟩ gives 6; ⟨7, 3⟩ gives 1.
P2 (file p2): Input: the tuple ⟨t, m⟩, where t is a tuple of numbers (perhaps empty) and m a number. Output: truth.1(⟨⟩) if t is
   strictly increasing (each entry larger than the one before) and every entry is smaller than m; otherwise truth.0(⟨⟩).
   Examples: ⟨⟨1, 4, 6⟩, 7⟩ gives truth.1; ⟨⟨1, 4, 4⟩, 7⟩ gives truth.0; ⟨⟨⟩, 0⟩ gives truth.1.
