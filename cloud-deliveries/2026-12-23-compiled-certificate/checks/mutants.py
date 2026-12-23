"""Small changes of right texts, by the thousand.  python mutants.py FIRST COUNT [PER [SHARE]]
certify.py judges each. Each one that it ACCEPTS is compiled and run at 14 starts (cuts, stops, second visits, both observers): all must be equal.
Of those that it refuses, a SHARE runs too, to see how many are really wrong. No change here can make a body touch memory outside its frame: a number is
only replaced by one of the same body's sites with the same form, or by one of its cells; no size and no pointer changes."""
import collections, json, random, re, sys
import lab, programs, random_starts
sys.path.insert(0, str(lab.HERE.parent / "certify"))
import certify


SAMPLE = float(sys.argv[4]) if len(sys.argv) > 4 else .04


def variants(d, r, n=14):
    """This program with other grants, stops, selections."""
    out = [d]
    sites = [(f, o) for f, x in d["program"]["definitions"].items() for o, s in x["sites"].items() if s[0] not in ("let", "case_of")] + [(d["program"]["entry"], "entry")]
    while len(out) < n:
        e = json.loads(json.dumps(d))
        e["selection"] = [*r.choice(sites), r.choice([1, 1, 2, 3])]
        k = len(out) % 3
        if k == 0:
            e["grant"]["W"] = r.randint(0, 60)
        elif k == 1:
            e["context"]["schedule"] = dict(selection=[*r.choice(sites), r.choice([1, 1, 2, 3])], after=r.choice(["before-quote", "hold", "commit"]), cause="timer")
        else:
            e["grant"]["C"] = r.randint(0, 25)
        out.append(e)
    return out


def change(lines, nodes, r):
    """(kind, new lines) or None"""
    at = r.randrange(len(lines))
    line = lines[at]
    kind = r.choice(["delete", "twice", "swap", "number", "number", "column", "column"])
    helper = re.fullmatch(r"(?:if\(!|b=)a1_(open|step|return|move|bind|tail|enter|select|match|release)\(r,&f,(\d+)(,false)?\).*", line)
    new = list(lines)
    if kind == "column" and line.startswith('{"') and line.endswith("},") and at:
        cells = line[1:-2].split(",")
        name = cells[8]
        mine = [x for x in nodes if x[8] == name]
        k = r.choice([2, 11, 12, 15, 16, 17])
        frame = 1 + max(int(x[c]) for x in mine for c in (11, 12))
        if k in (11, 12):
            cells[k] = str(r.randrange(frame))
        elif k == 15 and cells[3] == "LOCAL":
            cells[15] = r.choice(["0", *(x[15] for x in mine)])
        elif k == 2 and cells[3] == "LITERAL":
            cells[2] = r.choice([x[2] for x in nodes if x[3] == "LITERAL"])
        elif k in (16, 17) and cells[3] == "CASE":
            cells[k] = str(r.randrange(2))
        else:
            return None
        new[at] = "{" + ",".join(cells) + "},"
    elif not helper:
        return None
    elif kind == "delete":
        if helper[1] in ("select", "match"):
            return None
        del new[at]
    elif kind == "twice":
        if helper[1] in ("select", "match"):
            return None
        new.insert(at, line)
    elif kind == "swap":
        if not re.match(r"if\(!a1_(open|step|return|move|bind|tail|enter|release)\(", lines[at + 1]) or helper[1] in ("select", "match"):
            return None
        new[at], new[at + 1] = lines[at + 1], line
    elif kind == "number":
        i = int(helper[2])
        if helper[1] in ("release", "return", "move"):
            top = next(l for l in lines[at:] if l.startswith("for(size_t i="))
            j = r.randrange(int(re.search(r"i=(\d+)", top)[1]))
        else:
            j = r.choice([k for k, x in enumerate(nodes) if x[8] == nodes[i][8] and x[3] == nodes[i][3]])
        new[at] = line.replace(f"&f,{i}", f"&f,{j}")
    else:
        return None
    return (kind + " " + (helper[1] if helper and kind != "column" else "row"), new) if new != lines else None


def one(job):
    seed, per = job
    r = random.Random(seed)
    d = programs.ALL[seed % 4](r.choice([1, 2, 3])) if seed % 3 == 0 else random_starts.make(seed, ["add", "sub", "compare"], "a3b-pair")
    try:
        good = lab.text(lab.raw(d))
    except ValueError:
        return []
    if not certify.check(d, good)[0]:
        return [("the right text refused", False, None, seed)]
    lines = good.decode().split("\n")
    nodes = [l[1:-2].split(",") for l in lines if re.match(r'\{"[^{]*\},$', l)]
    met, out, runs = set(), [], variants(d, r)
    for _ in range(per * 4):
        found = change(lines, nodes, r)
        if not found or "\n".join(found[1]) in met:
            continue
        text = "\n".join(found[1])
        met.add(text)
        ok, _ = certify.check(d, text.encode())
        seen = None
        if ok or r.random() < SAMPLE:
            seen = "equal"
            for e in runs:
                v = lab.judge(lab.raw(e), text.encode())
                wrong = [x for x in v.values() if x not in ("equal", "timeout", "64 frames")]
                if wrong:
                    seen = wrong[0]
                    break
        out.append((found[0], ok, seen, seed))
        if len(met) >= per:
            break
    return out


if __name__ == "__main__":
    first, count = map(int, sys.argv[1:3])
    with lab.pool() as p:
        rows = [x for part in p.map(one, [(s, int(sys.argv[3]) if len(sys.argv) > 3 else 60) for s in range(first, first + count)]) for x in part]
    print(len(rows), "changed texts, accepted", sum(x[1] for x in rows))
    print("accepted and run:", dict(collections.Counter(x[2] for x in rows if x[1])))
    print("refused and run:", dict(collections.Counter(x[2] for x in rows if not x[1] and x[2])))
    for (k, ok, seen), n in sorted(collections.Counter((x[0], x[1], x[2]) for x in rows if x[2]).items()):
        print(f"{n:5} {k:18} {'accepted' if ok else 'refused':9} {seen}")
    print("ACCEPTED AND WRONG:", [x for x in rows if x[1] and x[2] != "equal"][:10])
