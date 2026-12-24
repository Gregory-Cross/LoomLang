Two programs.

D (file d.loom): how many divisors a whole number has. Input: a whole number n, at least 1. Output: how many of 1, ..., n divide it.
   Examples: 1 gives 1; 12 gives 6; 13 gives 2; 36 gives 9.
F (file f.loom): where a value stands first. Input: the tuple ⟨t, k⟩, where t is a tuple of whole numbers (perhaps empty) and k a whole number.
   Output: option.1(i) for the first position i (counted from 0) with t[i] = k; option.0(⟨⟩) if k doesn't stand in t.
   Examples: ⟨⟨5, 7, 7⟩, 7⟩ gives option.1(1); ⟨⟨5⟩, 6⟩ gives option.0(⟨⟩); ⟨⟨⟩, 0⟩ gives option.0(⟨⟩).
