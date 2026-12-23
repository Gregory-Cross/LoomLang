"""Mathematical desk model; never runs or modifies the runtime."""
import json


B = 1 << 32


def beta(n):
    return max(1, n.bit_length())


def words(n):
    out = []
    while n:
        out.append(n % B)
        n //= B
    return out or [0]


def unwords(a):
    return sum(v * (B ** i) for i, v in enumerate(a))


def scan(add, x, y):
    a, b = beta(x), beta(y)
    m = max(a, b)
    width, carry = 1, 0
    for i in range(m):
        u = (x >> i) & 1 if i < a else 0
        v = (y >> i) & 1 if i < b else 0
        if (u ^ v ^ carry) & 1:
            width = i + 1
        carry = (u + v + carry) >> 1 if add else int(u < v + carry)
    return m + carry if add else (1 if carry else width)


def compare_words(a, b):
    if len(a) != len(b):
        return (len(a) > len(b)) - (len(a) < len(b))
    for u, v in zip(reversed(a), reversed(b)):
        if u != v:
            return (u > v) - (u < v)
    return 0


def at(a, i):
    return a[i] if i < len(a) else 0


def fill(add, x, y, width):
    """Only healthy arithmetic, with successful mathematical capacity."""
    a, b = words(x), words(y)
    n = (width - 1) // 32 + 1
    z = [0] * n
    if add:
        assert n >= max(len(a), len(b))
        carry = 0
        for i in range(n):
            v = at(a, i) + at(b, i) + carry
            z[i], carry = v % B, v // B
        assert carry == 0
    elif compare_words(a, b) <= 0:
        z = [0]
    else:
        borrow = 0
        for i in range(len(a)):
            av, bv = a[i], at(b, i) + borrow
            v = (av - bv) % B
            if i < n:
                z[i] = v
            else:
                assert v == 0
            borrow = int(av < bv)
        assert borrow == 0
    while len(z) > 1 and z[-1] == 0:
        z.pop()
    return unwords(z), z


def arith_work(add, x, y):
    a, b = beta(x), beta(y)
    m = max(a, b)
    r = m + 1 if add else a
    return a + b + r + 4 * beta(2 * (a + b + 2)) + 2 * (m + 1)


def order(x, y):
    a, b = beta(x), beta(y)
    if a != b:
        return (a > b) - (a < b), 0, 0
    reads = 0
    for i in range(a - 1, -1, -1):
        u, v = (x >> i) & 1, (y >> i) & 1
        reads += 2
        if u != v:
            return (u > v) - (u < v), 2 * a, reads
    return 0, 2 * a, reads


def oracle(add, x, y, construction):
    value = x + y if add else max(x - y, 0)
    width = max(1, value.bit_length())
    a, b = max(1, x.bit_length()), max(1, y.bit_length())
    m = max(a, b)
    work = a + b + (m + 1 if add else a) + 4 * (2 * (a + b + 2)).bit_length() + 2 * (m + 1)
    if construction < width:
        return ("construction", None, work, width, (0, 0))
    return ("return", value, work, width, (work, width))


def contrast(i, add, x, y, change, construction=64):
    """A toy formula change, not a runtime mutation or allocator model."""
    expected = oracle(add, x, y, construction)
    width = scan(add, x, y)
    if change == "width+1":
        width += 1
    elif change == "width-1":
        width -= 1
    elif change == "m":
        width = max(beta(x), beta(y))
    requested = width + (change == "request+1")
    work = arith_work(add, x, y)
    if construction < requested:
        completed = None
        actual = ("construction", None, work, requested, (0, 0))
        guard = "unreached"
    else:
        completed = x + y if add else max(x - y, 0)
        if change in ("value3", "value6", "value1"):
            completed = int(change[-1])
        actual = ("return", completed, work, requested, (work, requested))
        guard = "reject" if beta(completed) != width or beta(completed) != requested else "agree"
    different = actual != expected
    category = "guard" if guard == "reject" else ("final" if different else "neither")
    return dict(id=i, op="add" if add else "sub", x=x, y=y, change=change,
                construction=construction, measured_width=width, requested=requested,
                finished_width=None if completed is None else beta(completed),
                local=guard, final_without_guard_different=different,
                ordinary_without_guard_different=actual[:2] != expected[:2],
                category=category, expected=expected, counterfactual=actual)


def main():
    panel = sorted(set(range(32)) | {2 ** k + d for k in (31, 32, 63, 64) for d in (-1, 0, 1)})
    arithmetic = orders = less_reads = unequal = equal_reads = 0
    for x in panel:
        for y in panel:
            for add in (True, False):
                expected = x + y if add else max(x - y, 0)
                width = scan(add, x, y)
                z, w = fill(add, x, y, width)
                assert z == expected and beta(z) == width
                assert len(w) == 1 or w[-1]
                assert arith_work(add, x, y) == oracle(add, x, y, width)[2]
                arithmetic += 1
            actual, budget, reads = order(x, y)
            assert actual == (x > y) - (x < y)
            assert reads <= budget and reads % 2 == 0
            if beta(x) != beta(y):
                assert budget == reads == 0
                unequal += 1
            elif reads < budget:
                less_reads += 1
            else:
                equal_reads += 1
            orders += 1
    cases = [
        contrast(1, True, 4, 1, "width+1"),
        contrast(2, True, 4, 1, "width-1"),
        contrast(3, False, 8, 7, "width+1"),
        contrast(4, False, 9, 2, "width-1"),
        contrast(5, True, 6, 1, "request+1"),
        contrast(6, True, 3, 4, "value3"),
        contrast(7, True, 4, 1, "value6"),
        contrast(8, False, 1, 2, "value1"),
        contrast(9, True, 4, 1, "width+1", 3),
        contrast(10, True, 4, 1, "m"),
    ]
    assert [c["category"] for c in cases] == ["guard"] * 6 + ["final"] * 3 + ["neither"]
    assert len(panel) == 44 and arithmetic == 3872 and orders == 1936
    print(json.dumps(dict(panel=len(panel), arithmetic=arithmetic, orders=orders,
                          unequal_widths=unequal, less_than_budget=less_reads,
                          same_width_full_budget=equal_reads, cases=cases), indent=2))


if __name__ == "__main__":
    main()
