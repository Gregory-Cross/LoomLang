"""One-parameter witnessed E3-slice and toy table-operation families.

A recipe pays each literal/local read explicitly; drops are physical seams,
not paid Loom expressions. See docs for compiled/witness limits.
"""
from store_model import N, T, C, EMPTY, NONE

FAMILIES = (
    "repeat", "hit-next", "escape", "digits", "kind", "order", "last",
    "arity", "multiple", "tag", "ordinal", "payload", "none-neighbor", "zero",
    "stage", "growth", "move", "overflow", "tombstone", "dead", "edges", "leak", "tail-cell",
)

class Recipe:
    def __init__(self, seeds=None):
        self.seed = [("z",N(0)),("o",N(1))] if seeds is None else seeds
        self.ops = [("entry",)]
        self.serial = 0
        self.lifetime = "durable"

    def record(self, op, out, args, *rest):
        compiled = []
        for a in args:
            self.serial += 1
            tag = "__" + str(self.serial)
            self.ops.append(("read",a,tag))
            compiled.append(tag)
        self.ops.append((op,out,tuple(compiled),*rest))
        for a in reversed(compiled):
            self.release(a)

    def release(self, a):
        self.ops.append(("drop",a))

    def flags(self, n, off=0):
        z = n+off
        return tuple("o" if z & (1 << i) else "z" for i in range(7))

    def fill(self, n):
        for i in range(n):
            self.record("tuple","u"+str(i),self.flags(i))
            self.release("u"+str(i))

    def number(self, n, out="r"):
        assert n == 2
        self.record("add",out,("o","o"))


def recipe(f, n):
    """n is a positive repetition count or distinct-fill count, never tuned."""
    assert f in FAMILIES and 1 <= n <= 125
    r = Recipe([("o",N(1))]) if f=="zero" else Recipe()
    make = r.record
    if f == "repeat":
        make("tuple","a",("z",))
        for _ in range(n):
            make("tuple","b",("z",))
            r.release("b")
    elif f=="hit-next":
        make("tuple","a",("z",))
        for _ in range(n):
            make("tuple","b",("z",))
            r.release("b")
        make("tuple","c",("o",))
    elif f=="escape":
        r.fill(n-1)
        make("cut","out",("z","o"))
    elif f=="digits":
        make("add","a",("o","o"))
        for _ in range(n):
            make("add","b",("a","o"))
            r.release("b")
    elif f=="kind":
        # N(0) and empty tuple already differ by constructor sort.
        for _ in range(n):
            make("tuple","a",())
            r.release("a")
    elif f=="order":
        make("tuple","a",("z","o"))
        for _ in range(n):
            make("tuple","b",("o","z"))
            r.release("b")
    elif f=="last":
        make("tuple","a",("o","z"))
        for _ in range(n):
            make("tuple","b",("o","o"))
            r.release("b")
    elif f=="arity":
        make("tuple","a",("o",))
        for _ in range(n):
            make("tuple","b",("o","z"))
            r.release("b")
    elif f=="multiple":
        make("tuple","a",("z",))
        for _ in range(n):
            make("tuple","b",("z","z"))
            r.release("b")
    elif f=="tag":
        make("case","a",("@empty-tuple",),"a",0)
        for _ in range(n):
            make("case","b",("@empty-tuple",),"b",0)
            r.release("b")
    elif f=="ordinal":
        make("case","a",("z",),"a",0)
        for _ in range(n):
            make("case","b",("z",),"a",1)
            r.release("b")
    elif f in ("payload","none-neighbor"):
        if f=="payload":
            make("case","a",("z",),"a",0)
        for _ in range(n):
            make("case","b",("o",) if f=="payload" else ("z",),"a" if f=="payload" else "option",0)
            r.release("b")
    elif f=="zero":
        # With no natural zero seed, its first computed occurrence would be
        # formed. This recipe introduces the unseeded zero using empty length,
        # independently from the seeded-zero arm below.
        for _ in range(n):
            make("length","zer",("@empty-tuple",))
            r.release("zer")
    elif f=="stage":
        # Re-form a pinned empty: a hit still prepares a stage and pays.
        for _ in range(n):
            make("tuple","a",())
            r.release("a")
    elif f in ("growth","move"):
        # After any cold distinct fill, check all admitted constants, then
        # every filled value. Each fill is an independent 7-slot tuple.
        r.fill(n)
        make("tuple","sentinel",())
        make("case","none",("@empty-tuple",),"option",0)
        make("add","natural-zero",("z","z"))
        make("add","natural-one",("z","o"))
        for i in range(n):
            make("tuple","k"+str(i),r.flags(i))
            r.release("k"+str(i))
    elif f=="overflow":
        r.fill(n)
    elif f=="tombstone":
        r.lifetime = "evict"
        # Unlike ordinary drop, eviction here removes the toy index entry.
        # Keep n independent fillers live, so the first future hit encounters
        # an actual deleted prior entry under injected common routing.
        make("tuple","block",("z",))
        make("tuple","target",("o",))
        for i in range(n-1):
            make("tuple","u"+str(i),r.flags(i))
        r.release("block")
        make("tuple","hit",("o",))
    elif f=="dead":
        # Live-generation reinstallation and logical name persistence are two
        # claims. The toy model elects durable keys and fresh new backing.
        for _ in range(n):
            make("tuple","a",("o",))
            r.release("a")
        make("tuple","again",("o",))
    elif f=="edges":
        # Repeated child pins held in a live parent contribute twice.
        for _ in range(n):
            make("tuple","a",("o",))
            make("tuple","parent",("a","a"))
            r.release("a")
            r.release("parent")
    elif f=="leak":
        for i in range(n):
            make("tuple","a",r.flags(i))
            r.release("a")
    elif f=="tail-cell":
        # 'rear' abstract routing deliberately places first admission key at
        # the last bucket before each rehash (and no physical layout asserted).
        for _ in range(n):
            make("add","z-formed",("z","z"))
            r.release("z-formed")
    return {"seed":r.seed,"ops":r.ops,"lifetime":r.lifetime}
