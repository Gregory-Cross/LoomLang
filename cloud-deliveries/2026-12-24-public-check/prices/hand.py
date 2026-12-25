"""Seventy cases: (operation, x, y, work, construction). The two last numbers were worked out by hand from table E4-b and typed here before the evaluator
was asked for these cases; model.py took no part. (Its grid, which holds the smallest of them, had run before and had printed counts only.) The short forms used, each one the sum a+b+R+T+gamma of the page (s = a+b, p from the row):
mul 5s+ab+8p | divmod.funded 3a+b+6+8p + KB+2K+3B+1 | divmod.short s+2(a+4)+8p | divmod.zero s+4 | shl a+2b+2R+4p, R=a+2^b-1 | shl.zero s+14
shr near a+2b+2R+4p, far s+2+4p | and, or, xor s+2R+1+4p"""
E = lambda k: 2 ** k
CASES = [
 ("mul", 0, 0, 43, 1), ("mul", 1, 1, 43, 1), ("mul", 2, 3, 56, 3), ("mul", 5, 3, 63, 4), ("mul", 5, 7, 79, 6),
 ("mul", 0, 255, 93, 1), ("mul", 127, 64, 167, 13), ("mul", 127, 63, 147, 13), ("mul", 1, E(64), 459, 65), ("mul", E(40)-1, E(40)-1, 2064, 80),
 ("divmod", 0, 0, 6, 3), ("divmod", 255, 0, 13, 3), ("divmod", 0, 1, 53, 5), ("divmod", 5, 7, 77, 7), ("divmod", 7, 1, 67, 7),
 ("divmod", 1, 8, 47, 5), ("divmod", 7, 8, 61, 7), ("divmod", 100, 7, 113, 9), ("divmod", E(64), 3, 597, 67), ("divmod", 3, E(64), 143, 6),
 ("shl", 0, 0, 16, 1), ("shl", 0, 255, 23, 1), ("shl", 1, 0, 23, 1), ("shl", 1, 1, 23, 2), ("shl", 3, 1, 26, 3),
 ("shl", 1, 2, 29, 3), ("shl", 1, 3, 29, 4), ("shl", 5, 4, 49, 7), ("shl", 127, 7, 65, 14), ("shl", E(64), 100, 499, 165),
 ("shr", 0, 0, 17, 1), ("shr", 1, 1, 17, 1), ("shr", 1, 2, 17, 1), ("shr", 2, 1, 24, 1), ("shr", 7, 2, 25, 1),
 ("shr", 7, 4, 24, 1), ("shr", 255, 8, 38, 1), ("shr", 255, 1, 46, 7), ("shr", 255, 16, 35, 1), ("shr", E(100), 64, 221, 37),
 ("and", 0, 0, 21, 1), ("and", 1, 1, 21, 1), ("and", 13, 6, 34, 3), ("and", 7, 7, 33, 3), ("and", 5, 2, 26, 1),
 ("and", 0, 255, 32, 1), ("and", 127, 64, 53, 7), ("and", 128, 127, 54, 1), ("and", E(64), 3, 104, 1), ("and", E(64)-1, E(64)-1, 293, 64),
 ("or", 0, 0, 21, 1), ("or", 0, 1, 21, 1), ("or", 12, 5, 36, 4), ("or", 4, 3, 28, 3), ("or", 4, 4, 33, 3),
 ("or", 255, 0, 46, 8), ("or", 64, 63, 48, 7), ("or", 64, 64, 53, 7), ("or", 3, E(64), 230, 65), ("or", E(31), E(31)-1, 160, 32),
 ("xor", 0, 0, 21, 1), ("xor", 1, 1, 21, 1), ("xor", 1, 0, 21, 1), ("xor", 12, 5, 36, 4), ("xor", 5, 4, 33, 1),
 ("xor", 7, 7, 33, 1), ("xor", 8, 7, 36, 4), ("xor", 255, 128, 57, 7), ("xor", E(64), 1, 229, 65), ("xor", E(63), E(63)+1, 293, 1),
]
if __name__ == "__main__":
    # Against the evaluator alone, without model.py: paid exactly at [w,c], refused at one less of either.
    import collections, json, subprocess, sys
    wrong = []; n = collections.Counter(c[0] for c in CASES)
    for op, x, y, w, c in CASES:
        ly = "x" if x == y else "y"
        for dw, dc, want in ((0, 0, True), (1, 0, False), (0, 1, False)):
            doc = {"batch": "B", "start": "s", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
                   "pool": {"x": x, ly: y}, "admissions": {"h": "x"}, "offered": ["h"], "builtin_pool": [], "grant": {"W": w + 3 - dw, "C": c - dc}, "declarations": [],
                   "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n", "sites": {"n": ["prim", op, ["a", "b"]], "a": ["literal", "x"], "b": ["literal", ly]}}}}, "selection": ["d", "n", 1]}
            raw = json.dumps(doc).encode(); r = subprocess.run([sys.argv[1], "B/s", "linked-exact", "program-stdin", str(len(raw))], input=raw, capture_output=True)
            z = [json.loads(l) for l in r.stdout.splitlines()]
            ok = r.returncode == 0 and len(z) == 5 and (z[3]["event_debit"] == [w, c]) == want and ("result" in z[4]["projection"]) == want and (want or z[4]["projection"]["stop"] == {"axis": "work" if dw else "construction"})
            if not ok: wrong.append((op, x, y, w, c, dw, dc, z[3].get("requested") if len(z) > 3 else r.stderr))
    for w in wrong: print("DIFFERENT", w)
    print(dict(n), "runs", 3 * len(CASES), "different", len(wrong)); sys.exit(bool(wrong))
