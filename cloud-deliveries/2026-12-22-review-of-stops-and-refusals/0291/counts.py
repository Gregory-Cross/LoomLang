"""The author's table of comparison counts, computed again another way. python3 -B counts.py SYMBOLIC-COUNTS.json"""
import json, sys
from functools import lru_cache
table = json.load(open(sys.argv[1]))
# the greatest height of a balanced tree of i entries, from the split of the entries between the two sides, for i <= 400; then the least-size rule against it
@lru_cache(None)
def possible(n, h): # is there a balanced tree of n entries and height h?
    if h == 0: return n == 0
    return n >= 1 and any(possible(a, h-1) and any(possible(n-1-a, g) for g in (h-1, h-2) if g >= 0) for a in range(n))
def tall(n, least): return max(h for h, s in enumerate(least) if s <= n)
least = [0, 1]
while least[-1] < 10**7: least.append(1 + least[-1] + least[-2])
top = 60
assert all(max(h for h in range(9) if possible(n, h)) == tall(n, least) for n in range(top+1)); print("least-size rule agrees with every split up to", top)
def merges(n): return 0 if n < 2 else merges(n//2) + merges(n - n//2) + n - 1
for row in table:
    n = row["n"]
    mine = dict(linear_distinct=n*(n-1)//2, avl_insert_upper=sum(tall(i, least) for i in range(n)), max_avl_height=tall(n, least), mergesort_compare_upper=merges(n))
    print(n, mine, "agrees" if all(row[k] == v for k, v in mine.items()) and row["source_hash_insert_upper_only"] == mine["linear_distinct"] else "DIFFERS from %s" % row)
print("tallest tree for 700,000 entries:", tall(700000, least), "; the path of the fragment holds", 2*8*8+3)
