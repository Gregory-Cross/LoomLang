#!/usr/bin/env python3
"""compare_proved.py EVALUATOR CLAIMS [--documents FILE] [--plant]

CLAIMS is what Write.lean printed: a program, an input, and the end and the price that a theorem gives. For each a start
document is made and the reference evaluator run with five allowances or more: the price, one unit less of either kind, one
less of both, more than enough, and half. What it did is compared with the claim: end, sum of the paid events, what is left,
and below the price a refusal for a kind that is short. --plant falsifies three claims, each of which must be found.
--documents writes the first claim for each program as a document. Exit 1 on a difference, or if nothing was compared."""
import collections, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

sys.set_int_max_str_digits(0)


def document(c, k):
    label = {json.dumps(["tuple", []]): "e", json.dumps(["case", "option", 2, 0, "e"]): "none"}
    def put(v):
        node = v if isinstance(v, int) else ["tuple", [put(f) for f in v[1]]] if v[0] == "tuple" else [*v[:4], put(v[4])]
        return label.setdefault(json.dumps(node), f"v{len(label)}")
    program = json.loads(json.dumps(c["program"]))
    for d in program["definitions"].values():
        for node in d["sites"].values():
            if node[0] == "literal":
                node[1] = put(node[1])
    given = put(c["input"])
    return {"batch": "P", "start": c["theorem"].split(".")[0], "context": {"admission": "A", "admission_map": "M", "build": "B",
            "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P",
            "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": {l: json.loads(v) for v, l in label.items()},
            "admissions": {"h": given}, "offered": ["h"], "grant": {"W": k[0], "C": k[1]}, "declarations": c["declarations"],
            "program": program, "selection": [program["entry"], "entry", 1], "builtin_pool": ["e", "none"]}


def shown(v):
    """A value as the projection of the evaluator writes it."""
    if isinstance(v, int):
        return str(v)
    if v[0] == "tuple":
        return "⟨" + ", ".join(map(shown, v[1])) + "⟩"
    return f"{v[1]}.{v[3]}({shown(v[4])})"


def run(program, d):
    raw = json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()
    p = subprocess.run([program, f"P/{d['start']}", "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=300)
    if p.returncode:
        return "exit", p.returncode, None, p.stderr.decode()[-200:]
    paid, left = [0, 0], None
    for line in p.stdout.splitlines():
        e = json.loads(line)
        if e["kind"] == "private-event":
            left = tuple(e["settled"])
            if "commit" in e["terminal"]:
                paid = [paid[0] + e["event_debit"][0], paid[1] + e["event_debit"][1]]
    got = e.get("projection", e)
    if "result" in got:
        end = ("return", str(got["result"]).replace(" ", ""))
    elif "failure" in got:
        f = got["failure"]["payload"]
        end = ("failure", f["definition"], [str(a).replace(" ", "") for a in f["arguments"]])
    else:
        end = ("cut", got["stop"]["axis"]) if "stop" in got else ("none", str(got)[:200])
    return end, tuple(paid), left


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    claims = [json.loads(l) for l in open(args[1], encoding="utf-8")]
    if "--documents" in sys.argv:
        first = {}
        for c in claims:
            first.setdefault(c["theorem"].split(".")[0], c)
        with open(args[2], "w", encoding="utf-8", newline="\n") as f:
            for c in first.values():
                f.write(json.dumps(document(c, (1000, 100)), separators=(",", ":"), ensure_ascii=False) + "\n")
        return 0
    if "--plant" in sys.argv:
        claims[3]["end"][1] += 1; claims[50]["price"][0] += 1; claims[90]["price"][1] -= 1
    todo = []
    for i, c in enumerate(claims):
        W, C = c["price"]
        for k in sorted({(W, C), (W - 1, C), (W + 5, C + 7), (W // 2, C // 2), (0, 0)} | ({(W, C - 1), (W - 1, C - 1), (W + 9, C - 1)} if C else set())):
            todo.append((i, k))
    def one(job):
        i, k = job
        c, (W, C) = claims[i], claims[i]["price"]
        end, paid, left = (*run(args[0], document(c, k)), None)[:3]
        if k[0] >= W and k[1] >= C:
            e = c["end"]
            want = ("return", shown(e[1]).replace(" ", "")) if e[0] == "return" else ("failure", e[1], [shown(a).replace(" ", "") for a in e[2]])
            good, what = end == want and paid == (W, C) and left == (k[0] - W, k[1] - C), "covered: " + e[0]
        else:
            good = end[0] == "cut" and {"work": k[0] < W, "construction": k[1] < C}[end[1]] and (paid[0] + left[0], paid[1] + left[1]) == k
            what = ("one work less: " if k == (W - 1, C) else "one construction less: " if k == (W, C - 1) else "otherwise short: ") + f"cut for {end[1]}"
        return good and c["enters"], what, (c["theorem"], str(c["input"])[:60], c["end"][:1], c["price"], k, end, paid, left)
    count, bad, wrong = collections.Counter(), [], set()
    with ThreadPoolExecutor(2) as pool:
        for (i, _), (good, what, row) in zip(todo, pool.map(one, todo)):
            count[what if good else "DIFFERENT"] += 1
            if not good:
                bad.append(row); wrong.add(i)
    print(f"claims {len(claims)}: {dict(collections.Counter(c['theorem'] for c in claims))}")
    print(f"runs {len(todo)}: {dict(sorted(count.items()))}")
    for row in bad[:9]:
        print("DIFFERENT", *map(lambda x: str(x)[:120], row))
    print(f"claims with a difference: {sorted(wrong)}")
    return 1 if bad or not todo else 0


if __name__ == "__main__":
    sys.exit(main())
