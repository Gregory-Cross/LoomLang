"""Healthy ordinary multiplication desk model vs integer oracle; frozen panels."""
from collections import Counter
from itertools import product
from random import Random
import json

B = 1 << 32
M = B - 1
MAX64 = (1 << 64) - 1

def canonical(words):
    return bool(words) and all(0 <= x <= M for x in words) and (len(words) == 1 or words[-1] != 0)

def as_int(words):
    # Independent radix value decoding; no partial products.
    return sum(word << (32 * i) for i, word in enumerate(words))

def encode(value):
    # Independent canonical encoding.
    result = []
    while value:
        value, digit = divmod(value, B)
        result.append(digit)
    return result or [0]

def model(x, y):
    assert canonical(x) and canonical(y)
    nx, ny = len(x), len(y)
    n = nx + ny
    stats = Counter(init_writes=n)
    z = [0] * n
    partial_x = 0
    yv = as_int(y)
    for i in range(nx):
        assert i < nx
        assert all(v == 0 for v in z[i + ny:])
        carry = 0
        for j in range(ny):
            assert j < ny and 0 <= i + j < n
            assert 0 <= carry <= M
            v = x[i] * y[j] + z[i + j] + carry
            assert 0 <= v <= MAX64
            z[i + j] = v & M
            carry = v >> 32
            assert 0 <= carry <= M
            stats["product_steps"] += 1
            stats["nonzero_inner_carries"] += carry != 0
            stats["max_accumulator"] = max(stats["max_accumulator"], v)
        assert i + ny < n and z[i + ny] == 0
        z[i + ny] = carry
        stats["row_carry_stores"] += 1
        stats["nonzero_row_carries"] += carry != 0
        partial_x += x[i] << (32 * i)
        # Full outer invariant independently checked at each completed row.
        assert as_int(z) == partial_x * yv
    stats["final_top_nonzero"] += z[-1] != 0
    count = n
    while count > 1 and z[count - 1] == 0:
        count -= 1
        stats["trimmed_words"] += 1
    result = z[:count]
    assert canonical(result)
    stats["cases"] = 1
    stats["zero_product"] += result == [0]
    stats["no_trim"] += count == n
    stats["trimmed_cases"] += count < n
    assert stats["product_steps"] == nx * ny
    assert stats["row_carry_stores"] == nx
    assert stats["trimmed_words"] == n - count
    return result, stats

def check(panel_stats, x, y):
    got, stats = model(x, y)
    assert got == encode(as_int(x) * as_int(y))
    for key, value in stats.items():
        if key == "max_accumulator":
            panel_stats[key] = max(panel_stats[key], value)
        else:
            panel_stats[key] += value

def random_words(rng, n):
    if n == 1:
        return [rng.randrange(B)]
    return [rng.randrange(B) for _ in range(n - 1)] + [rng.randrange(1, B)]

def main():
    rng = Random(24620261222)
    random_stats = Counter()
    omitted = Counter()
    by_lengths = {}
    for nx in range(13):
        for ny in range(13):
            if nx == 0 or ny == 0:
                for _ in range(50):
                    assert not (nx > 0 and ny > 0)
                    omitted["zero_length_domain_classifications"] += 1
                continue
            per = Counter()
            for _ in range(50):
                x, y = random_words(rng, nx), random_words(rng, ny)
                check(per, x, y)
            assert per["cases"] == 50
            by_lengths[f"{nx},{ny}"] = per
            for k, v in per.items():
                random_stats[k] = max(random_stats[k], v) if k == "max_accumulator" else random_stats[k] + v
    alphabet = (0, 1, B//2, B-2, M)
    arrays = [list(w) for n in (1, 2, 3) for w in product(alphabet, repeat=n) if n == 1 or w[-1] != 0]
    assert len(arrays) == 125 and all(canonical(w) for w in arrays)
    exhaustive = Counter()
    for x in arrays:
        for y in arrays:
            check(exhaustive, x, y)
    assert random_stats["cases"] == 7200
    assert exhaustive["cases"] == 15625
    assert omitted["zero_length_domain_classifications"] == 1250
    assert exhaustive["max_accumulator"] == MAX64
    total = Counter()
    for group in (random_stats, exhaustive):
        for k, v in group.items():
            total[k] = max(total[k], v) if k == "max_accumulator" else total[k] + v
    for group in (random_stats, exhaustive, total):
        group["final_top_zero"] = group["cases"] - group["final_top_nonzero"]
        assert group["no_trim"] == group["final_top_nonzero"]
        assert group["trimmed_cases"] == group["final_top_zero"]
    result = {
        "random_seed": 24620261222,
        "random": random_stats,
        "random_by_length_pair": by_lengths,
        "exhaustive": exhaustive,
        "total": total,
        "domain_only": omitted,
        "independent_positive_or_zero_value_oracle_equal": total["cases"]
    }
    print(json.dumps(result, sort_keys=True, indent=2))

if __name__ == "__main__":
    main()
