"""From which k on is the product of two numbers of k digits cheaper on edition 4 than any edition 3 program that returns it as a number?
Whole price of the edition 4 program mul.E4 by the price table, against the floor for the shortest product, 2k - 1 digits."""
from mul import floor
b = int.bit_length
def e4(k): R = 2*k; return 11 + 2*k + R + (R + 8*b(2*(2*k+2))) + k*k + 2*R     # 11: entry, four reads, two gets
bad = [k for k in range(2, 1500) if floor(k, 2*k-1) <= e4(k)]
print("edition 4 at 8, 16, 32, 64:", [e4(k) for k in (8, 16, 32, 64)], "| not cheaper at k =", bad, "| checked to 1499; ratio there", round(floor(1499, 2997)/e4(1499), 2))
