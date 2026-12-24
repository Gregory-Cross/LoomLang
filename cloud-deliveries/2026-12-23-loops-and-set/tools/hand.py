"""Six answers of the second set, worked out from EDITION.md E3-b alone (no evaluator, no reading of a program).
Each line below is a price of the page with the widths put in by hand; the sums are only added up here."""
import json
bits = lambda n: max(1, n.bit_length()); p = lambda a, b: bits(2 * (a + b + 2))
A = {}
# wide-add-work: x = 2^66 has 67 digits, 0 has 1. Grant 3 / 1. Entry 1, local 1, literal 1: work 0 is left.
# add: 67+1 + 68 + 4*bits(140)=32 + 2*68 = 304. Sum has 67 or 68 digits, C is 1: short by 66 or 67, so not determined.
A["wide-add-work"] = dict(end="cut", paid=[3, 0], deficits=[67 + 1 + 68 + 32 + 136, None])
# both-deficits-one: grant 1 / 0. Entry takes 1. The empty tuple costs 0+0+1 / 0+1, nothing is left.
A["both-deficits-one"] = dict(end="cut", paid=[1, 0], deficits=[1, 1])
# get-15-14-hold: entry, local, literal are paid; the stop comes under the hold, so the get isn't.
A["get-15-14-hold"] = dict(end="interrupted", paid=[3, 0], selected_debit=[0, 0], available=[999997, 1000000])
# nested-12: entry 1, local 1, then twelve tuples of one field, h = 1 each time: 1+1+1 / 2.
A["nested-12"] = dict(end="returned", paid=[2 + 12 * 3, 12 * 2], result="⟨" * 12 + "0" + "⟩" * 12)
# counter-1001: x of a digits against 0 (1 digit), then x - 1. a = 1 (x = 1): compare 1+1+3+4*4+1+2 = 24, sub 1+1+1+16+4 = 23.
W = 1 + 2 + 24 + 1; C = 2                       # entry; the last turn x = 0: two reads, compare 24 / 2, literal zero
W += 2 + 24 + 2 + 23 + 1; C += 2 + 1            # x = 1: two reads, compare, two reads, sub to 0, call
for a in range(2, 11):                          # numbers of a digits up to 1001: 2^(a-1) .. min(2^a - 1, 1001)
    n = min(2 ** a - 1, 1001) - 2 ** (a - 1) + 1
    W += n * (2 + (a + 1 + 3 + 4 * p(a, 1) + 1) + 2 + (a + 1 + a + 4 * p(a, 1) + 2 * (a + 1)) + 1)
    C += n * (2 + a) - 1                        # x - 1 has a digits too, except from x = 2^(a-1): one less
A["counter-1001"] = dict(end="returned", paid=[W, C], result=0)
# all-edges: for k = 8..27 a length, a tuple of k twos, 2^(k-1) + 1 and 2^(k-1) - 1, all in one tuple of 80 fields
W, C, s, r = 1, 0, 0, []
for k in range(8, 28):
    W += 1 + 1 + bits(k); C += bits(k); s += bits(k)
    W += k + 2 * k + k + 1; C += k + 1; s += 1
    W += 2 + k + 1 + k + 1 + 4 * p(k, 1) + 2 * (k + 1); C += k; s += k
    W += 2 + k + 1 + k + 4 * p(k, 1) + 2 * (k + 1); C += k - 1; s += k - 1
    r += [str(k), "⟨" + ",".join("2" * k) + "⟩", str(2 ** (k - 1) + 1), str(2 ** (k - 1) - 1)]
A["all-edges"] = dict(end="returned", paid=[W + s + 80 + 1, C + 80 + 1], result="⟨" + ",".join(r) + "⟩")
print(json.dumps(A, ensure_ascii=False, indent=1))
