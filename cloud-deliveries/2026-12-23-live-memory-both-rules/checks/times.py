"""Time against size, for programs that make one thing large. times.py [only=NAME] [old:]IMAGE...   old: marks an image of edition 3.
Rows with (1): W = 1, so only the entry is paid. They show the passes over the text, rooms and ends, without the record.
Each row grows the size; the last column says by what factor the time grew at the last step. Edition 3 runs the same program without L."""
import sys, time
from run import start, raw
BIG = 10**12


def shared(n):          # one child in both positions, n times over, in a branch not taken: 2^n paths, n sites
    s = {f"a{i}": ["prim", "add", [f"a{i+1}"] * 2] for i in range(n)}
    s |= {f"a{n}": ["literal", "one"], "s": ["local", "main.x"], "r": ["case_of", "s", "option", [[1, "a0"]], "q"], "q": ["literal", "one"]}
    return {"one": 1, "o": ["case", "option", 2, 0, "empty"], "empty": ["tuple", []]}, "o", {"main": {"parameters": ["x"], "root": "r", "sites": s}}


def lets(n):            # n lets in a row, each reads the last name
    s = {}
    for i in range(n):
        s[f"i{i}"] = ["prim", "add", [f"r{i}", f"k{i}"]]; s[f"k{i}"] = ["literal", "one"]
        s[f"r{i}"] = ["local", f"main.l{i-1}" if i else "main.x"]; s[f"l{i}"] = ["let", f"i{i}", f"l{i+1}"]
    s[f"l{n}"] = ["local", f"main.l{n-1}"]
    return {"one": 1}, "one", {"main": {"parameters": ["x"], "root": "l0", "sites": s}}


def kept(n):            # n names, then n analyses in a row; every name is read in all the branches not taken and at the end
    m = max(1, int(n ** .5)); s = {}
    for i in range(m): s[f"i{i}"] = ["tuple", []]; s[f"l{i}"] = ["let", f"i{i}", f"l{i+1}"]
    s[f"l{m}"] = ["tuple", [f"c{j}" for j in range(m)] + [f"e{i}" for i in range(m)]]
    for i in range(m): s[f"e{i}"] = ["local", f"main.l{i}"]
    for j in range(m):
        s[f"c{j}"] = ["case_of", f"s{j}", "option", [[1, f"t{j}"]], f"o{j}"]; s[f"s{j}"] = ["local", "main.x"]; s[f"o{j}"] = ["tuple", []]
        s[f"t{j}"] = ["tuple", [f"t{j}_{i}" for i in range(m)]]
        for i in range(m): s[f"t{j}_{i}"] = ["local", f"main.l{i}"]
    return {"o": ["case", "option", 2, 0, "empty"], "empty": ["tuple", []]}, "o", {"main": {"parameters": ["x"], "root": "l0", "sites": s}}


def loop(n):            # one definition, n turns
    s = {"r": ["case_of", "c", "order", [[1, "z"]], "j"], "c": ["prim", "compare", ["a", "b"]], "a": ["local", "f.n"], "b": ["literal", "zero"],
         "z": ["local", "f.s"], "j": ["call", "f", ["m", "p"]], "m": ["prim", "sub", ["m1", "m2"]], "m1": ["local", "f.n"], "m2": ["literal", "one"],
         "p": ["prim", "add", ["p1", "p2"]], "p1": ["local", "f.s"], "p2": ["local", "f.n"]}
    return {"one": 1, "zero": 0, "n": n}, "n", {"main": {"parameters": ["x"], "root": "r", "sites": {"r": ["call", "f", ["u", "v"]], "u": ["local", "main.x"], "v": ["literal", "zero"]}},
        "f": {"parameters": ["n", "s"], "root": "r", "sites": s}}


def deep(n):            # n calls waiting
    p, i, d = loop(n); s = dict(d["f"]["sites"])
    s |= {"j": ["prim", "add", ["p1", "q"]], "q": ["call", "f", ["m", "p2"]]}; del s["p"]
    return p, i, {"main": d["main"], "f": {"parameters": ["n", "s"], "root": "r", "sites": s}}


def wide(n):            # one tuple of n reads of one name
    s = {"r": ["tuple", [f"a{i}" for i in range(n)]]} | {f"a{i}": ["local", "main.x"] for i in range(n)}
    return {"one": 1}, "one", {"main": {"parameters": ["x"], "root": "r", "sites": s}}


def nest(n):            # √n names, √n analyses one inside the other, all names read only at the bottom, which isn't reached
    m = max(1, int(n ** .5)) * 4; s = {}
    for i in range(m): s[f"i{i}"] = ["tuple", []]; s[f"l{i}"] = ["let", f"i{i}", f"l{i+1}" if i + 1 < m else "c0"]
    for j in range(m):
        s[f"c{j}"] = ["case_of", f"s{j}", "option", [[0, f"c{j+1}" if j + 1 < m else "t"]], f"o{j}"]; s[f"s{j}"] = ["local", "main.x"]; s[f"o{j}"] = ["tuple", []]
    s["t"] = ["tuple", [f"e{i}" for i in range(m)]]
    for i in range(m): s[f"e{i}"] = ["local", f"main.l{i}"]
    return {"o": ["case", "option", 2, 0, "empty"], "empty": ["tuple", []]}, "o", {"main": {"parameters": ["x"], "root": "l0", "sites": s}}


FAMILIES = {"shared, not taken": (shared, [2000, 4000, 8000]), "lets in a row": (lets, [500, 1000, 2000]), "names kept": (kept, [2500, 5000, 10000]),
            "analyses nested": (nest, [900, 2500, 10000]), "loop": (loop, [500, 1000, 2000]), "deep recursion": (deep, [50, 100, 200]), "wide tuple": (wide, [250, 500, 1000]),
            "lets (1)": (lets, [1000, 2000, 4000]), "names kept (1)": (kept, [10000, 20000, 40000]), "nested (1)": (nest, [10000, 40000, 160000])}
if __name__ == "__main__":
    only = [a[5:] for a in sys.argv[1:] if a.startswith("only=")]; images = [a for a in sys.argv[1:] if not a.startswith("only=")]
    for name, (f, sizes) in FAMILIES.items():
        if only and name not in only: continue
        for image in images:
            old = image.startswith("old:"); image = image.removeprefix("old:"); row = []
            for n in sizes:
                pool, i, defs = f(n); one = name.endswith("(1)"); g = {"W": 1 if one else BIG, "C": BIG} | ({} if old else {"L": BIG})
                doc = start(pool, i, defs, g, profile="a3b-pair" if old else "a4-live"); best = 99
                for _ in range(2):
                    t = time.time(); code, out, err = raw(image, doc, timeout=100); best = min(best, time.time() - t)
                assert code == 0 and (b'"result"', b'"work"')[one] in out.splitlines()[-1], (code, err[:300], out[-300:])
                row.append(best)
            print(f"{name:18} {image.split('/')[-2]:12}", *(f"{n}: {t:.3f}" for n, t in zip(sizes, row)), f"  x{row[-1]/row[-2]:.1f}", f"{len(out)} bytes", flush=True)
