"""python3 free.py FIRST LAST : is free what the checker leaves free? In the text of each drawn start (plain.py) the cells are renumbered at random (all but
the parameters'), the definitions' rows change their order, functions get other numbers and the tables more places. The checker must accept, and the record must
still be the evaluator's (environment as in REPEAT.md). This tests K19: the printer uses no cell number and no node number.
With --merge two cells of one body become one. What is accepted must run equal; the rest must be refused."""
import collections, random, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import lab, plain, textcheck


def other(text, seed, arity, merge=False):
    """`merge`: two cells of one body become one, in the rows and in every line alike, so nothing but the values' lives can speak against it."""
    r = random.Random(seed)
    lines = text.decode().split("\n")
    a = lines.index("static const node nodes[]={") + 1; b = lines.index("};", a)
    rows = [x.split(",") for x in lines[a:b]]
    blocks = collections.OrderedDict()
    for i, x in enumerate(rows[1:], 1): blocks.setdefault(x[8], []).append(i)
    names = list(blocks); r.shuffle(names)
    new = {0: 0}                                                    # the rows in another order of the definitions
    for n in names:
        for i in blocks[n]: new[i] = len(new)
    owner = {i: x[8] for i, x in enumerate(rows)}
    size, body = {}, None                                           # which body is whose, and its number of cells
    of = {}
    for k, x in enumerate(lines[b:], b):
        if m := re.match(r"static .*(?:bool (definition_\d+)|m1_status (root))\(run \*r.*\{$", x): body = m[1] or m[2]
        if m := re.match(r"cell frame\[(\d+)\]", x): cells = int(m[1])
        if body and body not in of and (m := re.match(r"if\(!a1_(?:step|open|enter)\(r,&f,([1-9]\d*)\)", x)): of[body] = owner[int(m[1])]; size[of[body]] = cells
        if x.startswith("m1_status a1_root"): end = k; break
    cell = {}
    for d, n in size.items():
        k = arity[d]; rest = list(range(k, n)); r.shuffle(rest); cell[d] = [*range(k), *rest]
    joined = r.choice([d for d, n in size.items() if n > arity[d] + (arity[d] == 0)]) if merge else None
    if merge:
        n, k, m = size[joined], arity[joined], cell[joined]
        gone = r.randrange(k, n); into = r.choice([x for x in range(n) if x != gone])
        m = [into if x == gone else x for x in m]; cell[joined] = [x - (x > gone) for x in m]
    fn = sorted({int(x[11:]) for x in of if x != "root"}); to = fn[:]; r.shuffle(to); fn = dict(zip(fn, to))
    move = lambda s, d: str(cell[d][int(s)])
    out, table = [None] * len(rows), []
    for i, x in enumerate(rows):
        x = x[:]
        if i:
            d = x[8]; x[12] = move(x[12], d)
            if x[3] in ("LET", "LOCAL"): x[11] = move(x[11], d)
            x[6] = str(new[int(x[6])]); x[15] = str(new[int(x[15])])
            for c, w in ((13, "args_"), (18, "arms_")):
                if x[c] != "NULL": x[c] = w + str(new[i])
        out[new[i]] = ",".join(x)
    for k in range(a - 1):
        x = lines[k]
        if m := re.match(r"static const size_t (args_|written|first)(\d*)\[\]=\{(.*)\};", x):
            v = [int(q) for q in m[3].split(",")]
            if m[1] == "first":
                low = {}
                for i in sorted(range(len(v)), key=new.get): low.setdefault(v[i], new[i])
                w = [0] * len(v)
                for i in range(len(v)): w[new[i]] = low[v[i]]
            else: w = [new[q] for q in v]
            x = f"static const size_t {m[1]}{new[int(m[2])] if m[2] else ''}[]={{{','.join(map(str, w))}}};"
        elif m := re.match(r"static const arm arms_(\d+)\[\]=\{(.*)\};", x):
            d = owner[int(m[1])]
            x = f"static const arm arms_{new[int(m[1])]}[]={{" + re.sub(r"\{(\d+u?),(\d+),", lambda q: "{%s,%s," % (q[1], move(q[2], d)), m[2]) + "};"
        elif m := re.match(r"(.*loom_a1_(?:tickets|sets|positions|subjects)\[)(\d+)(\].*)", x): x = m[1] + str(int(m[2]) + 3) + m[3]
        table.append(x)
    head = table[:]; body = None; low = []
    for x in lines[b:end]:
        if m := re.match(r"static .*(?:bool (definition_\d+)|m1_status (root))\(run \*r.*\{$", x): body = m[1] or m[2]
        d = of.get(body)
        if x.startswith("static const image"):
            f = x.split(","); at = f.index("nodes")
            for k in (at + 2, *((at + 8, at + 9) if f[at + 6] != "NULL" else ()), *((-4,) if f[-5] != "NULL" else ())): f[k] = str(int(f[k]) + 3)
            x = ",".join(f)
        x = re.sub(r"definition_(\d+)", lambda q: f"definition_{fn[int(q[1])]}", x)
        if d == joined and merge: x = re.sub(r"^(cell frame\[|for\(size_t i=)(\d+)", lambda q: q[1] + str(int(q[2]) - 1), x)
        if d and not x.startswith("cell frame"):
            x = re.sub(r"(a1_(?:step|open|bind|tail|jump|enter|select)\(r,&f,)(\d+)", lambda q: q[1] + str(new[int(q[2])]), x)
            x = re.sub(r"(definition_\d+\(r,&f,)(\d+)", lambda q: q[1] + str(new[int(q[2])]), x)
            x = re.sub(r"(a1_(?:release|return|move)\(r,&f,)(\d+)", lambda q: q[1] + move(q[2], d), x)
            x = re.sub(r"frame\[(\d+)\]", lambda q: f"frame[{move(q[1], d)}]", x)
        low.append(x)
    tail = [re.sub(r"case (\d+):", lambda q: f"case {new[int(q[1])]}:", x) for x in lines[end:]]
    return "\n".join([*head, lines[a - 1], *out, *low, *tail]).encode()


def one(seed):
    d = plain.make(seed); raw = lab.raw(d); text = lab.text(raw)
    changed = other(text, seed, {textcheck.c(n): len(f["parameters"]) for n, f in d["program"]["definitions"].items()}, MERGE)
    return seed, changed != text, textcheck.check(raw, changed), lab.judge(raw, changed)


MERGE = "--merge" in sys.argv
if __name__ == "__main__":
    a, b = map(int, sys.argv[1:3])
    with ProcessPoolExecutor(2) as pool: rows = list(pool.map(one, range(a, b + 1), chunksize=8))
    equal = lambda j: set(j.values()) == {"equal"}
    yes = [x for x in rows if x[2][0] == "ACCEPT"]
    print(len(rows), "texts,", sum(x[1] for x in rows), "changed;", len(yes), "accepted, of them", sum(equal(x[3]) for x in yes), "equal under both observers;",
          len(rows) - len(yes), "refused, of them", sum(not equal(x[3]) for x in rows if x not in yes), "shown to be wrong by a run")
    for x in [x for x in yes if not equal(x[3])][:10]: print("WRONG AND ACCEPTED" if MERGE else "NOT FREE", *x)
    sys.exit(any(not equal(x[3]) for x in yes) or not MERGE and len(yes) < len(rows))
