"""python3 false_same.py TREE [ROUNDS]: drawn pairs of records, a little wrong here and there, through the script's reader; beside it my own judgment on the
whole bytes, written without looking at `verdict`. SAME must come exactly where I say so, and `no room for more` only where the compiled side says so."""
import collections, importlib.util, json, pathlib, random, re, sys, tempfile
sys.dont_write_bytecode = True; T = pathlib.Path(sys.argv[1]).resolve(); R = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
spec = importlib.util.spec_from_file_location("lc", T / "compiler/linux-compile.py"); lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
rng = random.Random(160); line = lambda d: (json.dumps(d, separators=(",", ":")) + "\n").encode()
def record():
    n = rng.choice([0, 1, 2, 5, 40, 3000]); rows = [line({"step": i, "x": "a" * rng.randint(0, 40)}) for i in range(n)]
    if rng.random() < .25: rows.append(line({"step": n, "stop": {"after": "hold", "cause": rng.choice(["stack guard", "memory guard", "work", "stack guards"])}}))
    end = rng.choice([{"result": "7"}, {"stop": {"axis": "work"}}, {"failure": {}}, {"other": 1}]); return rows + [line({"kind": "public-projection", "projection": end})]
def spoil(rows):
    rows = list(rows); k = rng.randrange(9)
    if k == 0 and rows: rows.pop(rng.randrange(len(rows)))
    elif k == 1: i = rng.randrange(len(rows)); rows.insert(i, rows[i])
    elif k == 2: i = rng.randrange(len(rows)); b = bytearray(rows[i]); b[rng.randrange(len(b))] ^= 1; rows[i] = bytes(b)
    elif k == 3: rows = rows[:rng.randrange(len(rows) + 1)]
    elif k == 4: rows[-1] = rows[-1][:-rng.randint(1, 5)]
    elif k == 5: i = rng.randrange(len(rows)); rows[i:] = [line({"step": i, "stop": {"after": "hold", "cause": "stack guard"}}), rows[-1]]
    elif k == 6: rows.append(rng.choice([b"\n", b" ", b"x", rows[-1]]))
    return rows
def ends(b):
    if not b.endswith(b"\n"): return False
    try: d = json.loads(b[:-1].split(b"\n")[-1])
    except ValueError: return False
    return type(d) is dict and d.get("kind") == "public-projection" and bool({"result", "stop", "failure"} & set(d.get("projection", {})))
seen, bad = collections.Counter(), 0
with tempfile.TemporaryDirectory() as t:
    for i in range(R):
        a = record(); b = spoil(a) if rng.random() < .7 else a; sides, whole = [], []
        if rng.random() < .1: a = b
        for name, rows in (("a", a), ("b", b)):
            data = b"".join(rows); pathlib.Path(t, name).write_bytes(data); code, said = rng.choices([0, 1, 2, 3], [12, 1, 1, 1])[0], rng.choices(["", "x", "refused: x"], [14, 1, 1])[0]
            sides.append(lc.Side(["/bin/sh", "-c", 'cat "$0"; printf "%s" "$1" >&2; exit "$2"', str(pathlib.Path(t, name)), said, str(code)], b"", {"PATH": "/usr/bin:/bin"})); whole.append((data, code, said))
        word = lc.compare(*sides, 30)[0]; (x, cx, sx), (y, cy, sy) = whole
        due = x == y and ends(x) and cx == cy == 0 and not sx and not sy
        at = next((j for j in range(min(len(x), len(y))) if x[j] != y[j]), None); rest = lambda z: z[at:].split(b"\n")[0] if at is not None else b""; guard = re.compile(rb'"cause":"(stack|memory) guard"')
        room = "no room" in word; wrong = (word == "SAME") != due or room and not (guard.search(rest(y)) and not guard.search(rest(x))) or at is not None and not room and word != "DIFFERENT"
        bad += wrong; seen[word.split(":")[0] + (" (room)" if room else "")] += 1
        if wrong and bad < 5: print("BAD", word, due, whole if len(x) < 400 else (len(x), len(y), cx, cy, sx, sy))
print(R, "pairs:", dict(seen), "| judged otherwise than by me:", bad); sys.exit(bad > 0)
