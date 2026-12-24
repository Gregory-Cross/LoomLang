"""pairs.py HERE A CHECKER SEED SECONDS : two to four random changes at once in the tables of a right text (another token of its kind, two tokens or two elements change places,
an element twice or gone). Each yes on a changed table is compiled and run. The four functions of names are left alone."""
import sys, time, random, re; sys.path.insert(0, sys.argv[1])
from look import *
from collections import Counter
A = Path(sys.argv[2]); ck = load(sys.argv[3]); R = random.Random(int(sys.argv[4])); end = time.time() + float(sys.argv[5]); n = Counter()
TOK = re.compile(r'"(?:[^"\\]|\\.)*"|[A-Za-z_0-9]+|\s+|.'); B = []
for c in sorted((A / "bases").glob("*.c")):
    t = c.read_text(); i = t.index("const image *a1_image"); k = t.index("const char *a1_empty"); w = TOK.findall(t[:k]); m = len(TOK.findall(t[:i])); B.append((c.name, c.with_suffix(".json").read_bytes(), w, m, t[k:]))
kind = lambda x: "s" if x[0] == '"' else "n" if x[0].isdigit() else "w" if x[0].isalpha() or x[0] == "_" else None
while time.time() < end:
    name, data, w, m, tail = R.choice(B); v = list(w); d = json.loads(data); what = []
    cells = R.random() < .35      # changes of one cell everywhere in a definition are more often right
    if cells:
        a, b = R.randint(0, 12), R.randint(0, 12); lines = "".join(v).split("\n"); at = [i for i, x in enumerate(lines) if x.startswith('{"') and x.count(",") >= 19]
        for i in R.sample(at, min(len(at), R.randint(1, 4))):
            x = lines[i][1:-2].split(","); col = R.choice((11, 12)); x[col] = str(b) if x[col] == str(a) or R.random() < .3 else x[col]; lines[i] = "{" + ",".join(x) + "},"
        text = "\n".join(lines); what = ["cells"]
    else:
        for _ in range(R.randint(2, 4)):
            p = R.randrange(m if R.random() < .85 else len(v))
            while not kind(v[p] or " "): p = R.randrange(m)
            how = R.random(); same = [p] + [q for q in range(max(0, p - 400), min(m, p + 400)) if v[q] and kind(v[q]) == kind(v[p])]
            if how < .5: q = R.choice(same); v[p] = v[q]; what.append("copy")
            elif how < .85: q = R.choice(same); v[p], v[q] = v[q], v[p]; what.append("swap")
            elif how < .92 and p + 1 < m and v[p + 1] == ",": v[p] += "," + v[p]; what.append("twice")
            elif p + 1 < m and v[p + 1] == ",": v[p] = v[p + 1] = ""; what.append("gone")
        text = "".join(v)
    c = (text + tail).encode(); n["tried"] += 1
    if text == "".join(w): n["unchanged"] += 1; continue
    ok, rec = ck.examine(c, d, "ordinary", 3000)
    if not ok: n["no", rec.split(b":")[0].decode()] += 1; continue
    r = look(ck, data, c); g = "/".join(sorted({x[0] for x in r.values()})); n["yes " + g, what[0] if cells else "tokens"] += 1
    if "HOLE" in g: print("HOLE", name, what, str(r)[:300]); open("%s/hole-%s-%d.c" % (sys.argv[1], sys.argv[4], n["tried"]), "wb").write(c)
print(dict(n))
