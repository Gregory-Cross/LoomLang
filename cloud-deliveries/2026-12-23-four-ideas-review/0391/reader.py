"""Question 5. Is anything accepted that is not THE table of what it says? Usage: reader.py STUDY_DIR
Truth is decided without a reader's shortcuts: unfold the table to trees and write those trees anew."""
import itertools, sys
sys.path.insert(0, sys.argv[1])
import answer, forms, own

def study(raw):
    try: answer.check(raw); return True
    except ValueError: return False
def mine(raw):
    try: own.read(raw); return True
    except own.Refused: return False

def plain(vec):
    st = {}
    def put(v):
        k = len(st); st[k] = None
        st[k] = v if v[0] == "n" else ("t", [put(x) for x in v[1]]) if v[0] == "t" else v[:3] + (put(v[3]),)
        return k
    rs = [put(v) for v in vec]
    return own.table(st, rs)

def all_tables():
    """Every table with at most 3 rows, 2 tags, 2 roots; references also to self, forward and outside."""
    tags = [()] + [(t,) for t in (("a", "0"), ("b", "1"))] + list(itertools.permutations((("a", "0"), ("b", "1")))) + [(("a", "0"),) * 2]
    for n in range(0, 4):
        refs = range(0, n + 1)
        kinds = [("n", "0"), ("n", "1"), ("t",)] + [("t", i) for i in refs] + [("t", i, j) for i in refs for j in refs] + [("c", t, i) for t in (0, 1, 2) for i in refs]
        if n == 3: kinds = [k for k in kinds if k[0] != "c" or k[1] < 2]
        for rows in itertools.product(kinds, repeat=n):
            for tg in tags:
                if not any(r[0] == "c" for r in rows) and len(tg) > 1: continue
                for roots in [()] + [(i,) for i in refs] + ([(i, j) for i in refs for j in refs] if n < 3 else [(n - 1, 0), (0, n - 1)]):
                    yield tg, rows, roots

def truth(tg, rows, roots):
    if not roots or any(r >= len(rows) for r in roots): return False
    for i, r in enumerate(rows):
        if any(k >= i for k in (() if r[0] == "n" else r[1:] if r[0] == "t" else r[2:])): return False
        if r[0] == "c" and r[1] >= len(tg): return False
    return plain(own.unfold(list(tg), rows, roots)) == own.write(tg, rows, roots)

def exhaustive(reader):
    n = good = 0; wrong = []
    for tg, rows, roots in all_tables():
        raw = own.write(tg, rows, roots); t = truth(tg, rows, roots); n += 1; good += t
        if reader(raw) != t: wrong.append(raw)
    return n, good, wrong

def bytewise(reader):
    seeds = [plain(v) for v in [(("n", "10"),), (("t", ()),), (("t", (("n", "1"), ("n", "2"))),), (("c", "a", "1", ("c", "é", "0", ("n", "0"))), ("n", "0")),
             (("t", (("t", (("n", "1"),) * 2),) * 2),), (("t", tuple(("n", str(i)) for i in range(11))),)]]
    alphabet = [bytes([c]) for c in b'0123456789-+.eE"[]{},: \n\t\\/antcfA\x00\x7f\x80\xff'] + [b"true", b"null", b"1.0", b"-0", b"\\u0031", b"\\/", b"\xef\xbb\xbf", b"[]", b"[0]", b",0", b'"n"']
    seen = set()
    for s in seeds:
        for i in range(len(s) + 1):
            for w in (0, 1, 2, 3):
                for a in alphabet + [b""]: seen.add(s[:i] + a + s[i + w:])
            for j in range(i + 1, min(i + 12, len(s) + 1)): seen.add(s[:i] + s[i:j] * 2 + s[j:])
    ok, wrong = 0, []
    for raw in sorted(seen):
        m = mine(raw)
        if m: t = own.read(raw); assert plain(own.unfold(*t)) == raw
        ok += m
        if reader(raw) != m: wrong.append(raw)
    return len(seen), ok, wrong

if __name__ == "__main__":
    def tell(name, r): print("%s: %d texts, %d are the one form, wrong verdicts %d %s" % (name, r[0], r[1], len(r[2]), [w.decode("utf-8", "replace").strip() for w in r[2][:4]]))
    tell("own reader, all small tables", exhaustive(mine))
    e = exhaustive(study); tell("answer.py, all small tables", e)
    print("   of these with at least one root:", sum(not w.endswith(b",[]]\n") for w in e[2]))
    b = bytewise(study); tell("answer.py, changed bytes", b)
    print("   of these with at least one root:", sum(not w.endswith(b",[]]\n") for w in b[2]))
    hand = {"no root": b'["A1",[],[],[]]\n', "not a case of option": b'["A1",[["option","7"]],[["t",[]],["c",0,0]],[1]]\n',
            "undeclared choice": b'["A1",[["nobody","0"]],[["t",[]],["c",0,0]],[1]]\n', "two roots for a return": b'["A1",[],[["n","1"]],[0,0]]\n'}
    for k, raw in hand.items():
        try: own.read(raw, {"option": 2, "order": 3, "truth": 2}, 1); m = "accepts"
        except own.Refused as x: m = "refuses (%s)" % x
        print("%-24s answer.py %s; own reader with declarations and root count %s" % (k, "accepts" if study(raw) else "refuses", m))
    for name, raw in (("bracket nest", b"[" * 200000), ("5000-digit number", b'["A1",[],[["n","1"]],[' + b"1" * 5000 + b"]]\n")):
        print(name, "-> answer.py", "accepts" if study(raw) else "refuses")
    # planted faults: a reader without its re-encoding; one without the order test
    def lax(raw):
        try: t = answer.json.loads(raw); return bool(t[3]) and all(isinstance(k, int) and k < len(t[2]) for k in t[3])
        except Exception: return False
    def no_order(raw):
        try: own.read(raw); return True
        except own.Refused as x: return str(x) == "order"
    tell("planted lax", exhaustive(lax)); tell("planted no_order", exhaustive(no_order)); tell("planted lax, bytes", bytewise(lax))
