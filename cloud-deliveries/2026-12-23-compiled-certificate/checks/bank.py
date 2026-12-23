"""Compile the contributor's texts: 165 of dot/0449, 30 of dot/0438, 65 harmless changes of dot/0453.  python bank.py DELIVERIES
DELIVERIES has the unpacked folders 0438, 0449, 0453. Each wrong text runs at its own start with both observers, and at the example's stored start."""
import base64, collections, gzip, importlib.util, json, sys
from pathlib import Path
import lab
AT = Path(sys.argv[1])


def unpack(folder, manifest):
    m = json.loads((folder / manifest).read_text())
    z = b"".join((folder / p.get("path", p.get("name"))).read_bytes() for p in m["parts"])
    return {f["path"]: base64.b64decode(f["data"]) for f in json.loads(gzip.decompress(base64.b64decode(z)))}


def load(name):
    spec = importlib.util.spec_from_file_location("c" + name, AT / name / "checker.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


CHECKER = load("0449")


def one(job):
    kind, name, rule, data, c, other = job
    accepted = CHECKER.check(json.loads(data), c)[0]
    own = lab.judge(data, c)
    return kind, name, rule, accepted, own, lab.judge(other, c) if other and other != data else own


if __name__ == "__main__":
    blind, jobs = unpack(AT / "0449", "BLIND-ARCHIVE.json"), []
    stored = {n: (AT / "0438/EXAMPLES" / (n + ".json")).read_bytes() for n in ("leaf", "sum", "nested", "tuple", "index")}
    for r in json.loads((AT / "0449/BLIND-RULES.json").read_text()):
        jobs.append(("165", r["id"], r["rule"], blind[r["start"]], blind[r["mutant"]], stored[r["base"]]))
    for f in sorted((AT / "0438/MUTANTS").glob("*.wrong.c")):
        n = f.name[:-8]
        jobs.append(("30", n, n[:-2], (f.parent / (n + ".doc.json")).read_bytes(), f.read_bytes(), None))
    variants = unpack(AT / "0453", "VARIANTS-ARCHIVE.json")
    docs = {d["start"]: lab.raw(d) for d in map(json.loads, (AT / "0438/DOCS.jsonl").read_text().splitlines())}
    for r in map(json.loads, (AT / "0453/BENIGN.jsonl").read_text().splitlines()):
        jobs.append(("65", r["id"], r["rule"], docs[r["base"]], variants[f"bank/benign/{r['id']}.c"], None))
    with lab.pool() as p:
        rows = list(p.map(one, jobs, chunksize=4))
    word = lambda v: " / ".join(v.get(o, "") for o in lab.OBSERVERS) if "compiler" not in v else "compiler refuses"
    print("Verdicts are ordinary / linked-exact.\n")
    for kind in ("165", "30", "65"):
        mine = [r for r in rows if r[0] == kind]
        print(f"== the {kind}: {len(mine)} texts, accepted by the checker: {sum(r[3] for r in mine)}")
        table = collections.Counter((r[2], word(r[4]), word(r[5]) if kind == "165" else "") for r in mine)
        for (rule, own, old), n in sorted(table.items()):
            print(f"{n:3} {rule:32} {own:42} {'stored start: ' + old if old else ''}")
        print("sum, own start:", dict(collections.Counter(word(r[4]) for r in mine)))
        if kind == "165":
            print("sum, stored start:", dict(collections.Counter(word(r[5]) for r in mine)))
        print()
