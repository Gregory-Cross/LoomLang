"""Twelve faults of mine in the printed C text, each alone, none in the freeing of memory. Which starts see each?   python3 -B faults.py [K]"""
import collections, json, random, sys
from concurrent.futures import ProcessPoolExecutor
import both, programs
EVENT, NAT = "a4_event.h", "m1_admission.c"
FAULTS = [
    ("the adding back takes the divisor unmoved", NAT, "carry+=(uint64_t)s[i]+moved(y,i,k);", "carry+=(uint64_t)s[i]+word(y,i);"),
    ("a column's sum loses what is beyond 64 digits", NAT, "low=low>>32|high<<32;", "low=low>>32;"),
    ("the size pass of `and` starts at each operand's own top", NAT, "if (own>top) own=top;", ""),
    ("the greatest amount of a near right shift is one too large", NAT, "b==1 ? 1 : 2*fewest-1;", "b==1 ? 1 : 2*fewest;"),
    ("the divisor stands in the place of the standing zero", EVENT, "e->part[0]?e->part[0]:r->standing;", "e->part[0]?e->part[0]:(block *)(uintptr_t)e->y;"),
    ("the point 1 is held against the whole C", EVENT, "a1_short(c,r->spent.c+1):0;", "a1_short(c,1):0;"),
    ("the upper end of a certified set without its minus 1", EVENT, "over(r,q->b,q->a,1)", "over(r,q->b,q->a,0)"),
    ("the zero mark is told by the dividend's width", EVENT, 'S(y==1?"zero-mark"', 'S(x==1?"zero-mark"'),
    ("a right shift says that its result is made of bits", EVENT, 'p->op==SHL || p->op==SHR?"constructed-shift"', 'p->op==SHL?"constructed-shift"'),
    ("the image of the point is always 1", EVENT, "N(image?e->short_point:1);", "N(1);"),
    ("p of a left shift from R+1", NAT, "p=width(2*(R+2)); T=4*p; gamma=b+1+R;", "p=width(2*(R+1)); T=4*p; gamma=b+1+R;"),
    ("a size pass with the quotient 1 says no subtraction", NAT, "divided(ctx,q->a,q->b,*quotient!=0);", "divided(ctx,q->a,q->b,*quotient>1);"),
]


def population(part):
    r = random.Random(5)
    if part == "grid": return [(d, 9) for d in programs.grid(r)]
    if part == "hand": return [(d, 14) for d in programs.hand()]
    if part == "borders": return [(d, 0) for d in programs.borders()]
    return [(programs.drawn(k), 6) for k in range(40)]


def look(job):
    """The starts of one program: which faults does each see? The images are made from the same units, with one place changed."""
    part, d, most, which = job; r = random.Random(d["start"]); seen = collections.defaultdict(list); n = 0
    try: paths = {k: both.image(d, "production", FAULTS[k][1:]) for k in which}
    except ValueError: return part, 0, {}
    long = both.evaluated(d, "ordinary")
    for how, s in [("plenty", d), *(programs.cuts(r, d, long[1], most) if long[0] == 0 and most else [])]:
        e = both.evaluated(s, "ordinary"); n += 1
        for k, p in paths.items():
            if both.difference(e, both.compiled(p, s, "ordinary")): seen[k].append((len(both.a1_emit.written(s)), f"{s['start']} {how}", s))
    return part, n, {k: (len(v), min(v, key=lambda t: t[0])) for k, v in seen.items()}


def kept_before():
    """What the repository has for a4-pair after patches 1 to 3: the one start of profile_names.py, which gives back its argument."""
    sys.path[:0] = [str(both.TREE / "compiler/m2/development")]
    d = {**programs.start("OWN", {"o": 4, "k": 6}, {"n0": ["local", "d.p"]}, offered="o", root="n0"), "grant": {"W": 9, "C": 0}}
    e = both.evaluated(d, "ordinary"); saw = sum(bool(both.difference(e, both.compiled(both.image(d, "production", f[1:]), d, "ordinary"))) for f in FAULTS)
    print("seen by a start that gives back its argument:", saw, "of", len(FAULTS))


if __name__ == "__main__":
    if sys.argv[1:] == ["--row"]: kept_before(); sys.exit()
    which = [int(sys.argv[1])] if len(sys.argv) > 1 else list(range(len(FAULTS)))
    parts = ("grid", "hand", "borders", "drawn"); runs = collections.Counter(); seen = collections.defaultdict(collections.Counter); least = {}
    with ProcessPoolExecutor(4) as ex:
        for part, n, s in ex.map(look, [(p, d, m, which) for p in parts for d, m in population(p)], chunksize=2):
            runs[part] += n
            for k, (m, x) in s.items():
                seen[k][part] += m
                if k not in least or x[0] < least[k][0]: least[k] = x
    print("starts:", dict(runs))
    for k in which: print(f"{k+1:2} {FAULTS[k][0]:62}", " ".join(f"{p} {seen[k][p]}" for p in parts), "| smallest:", least[k][1] if k in least else "NOT SEEN")
