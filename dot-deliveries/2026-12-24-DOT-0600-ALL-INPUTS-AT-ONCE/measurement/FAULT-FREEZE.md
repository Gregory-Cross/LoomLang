# Frozen definition fault controls (R1 source SHA 2bcba9635371d045be29491f9ad378cf94285eef5570caf24bbeb26858518f97)

1. step: swap low/high bit operations (AND↔OR, one comparator definition mutated). n=2 with sole comparator [0,1]: healthy yes, mutant no (reverse sorts).
2. bad: change its outer OR (accumulation) to AND. n=2 empty comparator sequence: healthy no witness1; mutant yes (zero accumulator stays zero).
3. find: return literal zero instead of lo at base span=1. n=2 empty comparator sequence: healthy no witness1; mutant no witness0, which is sorted, so invalid witness.
4. valid: replace strict pair comparison lt(i,j) by eq(i,j). n=2 comparator [0,1]: healthy yes; mutant invalid. Same-index input is additionally the malformed positive-control discriminator.
These are targeted isolated definition mutations, not claims about compiler correctness. Four malformed starts fixed in network freeze. Same source binary, grants and cap as panel, no raw stream retention.

Frozen exact sites: step.s12 AND→OR and s16 OR→AND; bad.s25 OR→AND; find.s6 local find.lo→literal zero; valid.s28 call lt→eq. No unreachable-site pruning required.
