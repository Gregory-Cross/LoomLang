# Allowance for Euclid

Let n=a+b, m=bits(n), p=bits(2(2m+2)), with bits(0)=1.
Grant W=12+(n+1)(17m+16p+25), C=(n+1)(m+6).

The entry costs 12 work and 0 construction: one entry, two field
reads (5 each), one call. Each recursive step reduces the positive
sum by at least one, so at most n+1 visits including the last.
Throughout, operands have at most m digits; p bounds the price's
field width. Each visit has at most three comparisons, one
subtraction and eleven unit-work reads/call. From E3's price table
one comparison costs at most 4m+4p+4 work and 2 construction; a
subtraction at most 5m+4p+2 work and m construction. The sum of
these four maximum quotes and the unit events is
17m+16p+25 work and m+6 construction. Multiply by the visit bound
and add entry. All prefixes fit this grant on both axes.

This is enough for admitted pairs of naturals without interruption,
in the logical reference rules; it is not a host memory/time limit.
Euclid's exact price on (15,6) is 469 work and 32 construction,
whereas this deliberately loose bound gives 4192 and 242.
