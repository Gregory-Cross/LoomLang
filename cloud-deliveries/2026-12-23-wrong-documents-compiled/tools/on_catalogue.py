"""python3 on_catalogue.py CATALOGUE-FINAL.json OUT.jsonl     the author's named documents and extra bytes against compiled programs

The catalogue is that of dot/0402-a-catalogue-of-wrong-documents (99a6b38). Its own expectations are compared with the evaluator, too."""
import copy, json, sys, time
from pathlib import Path
import compare, rig, wrong_documents as docs

C = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
PROFILES = {"b2-pair": "b", "b3-pair": "b", "b13-pair": "b", "a1-add-pair": "a1", "a2-tuple-pair": "a2", "a2-pair": "a2", "a3a-pair": "a3", "a3b-pair": "a3"}
name_of, skipped = {}, {}
for base, good in C["good"].items():
    p = PROFILES.get(good["context"]["descriptors"]["profile"])
    if p is None:
        skipped[base] = "a profile that no image has"
        continue
    if C["good_control_expectations"][base][0] != "RUN":
        skipped[base] = "no right start: " + C["good_control_expectations"][base][0]
        continue
    said = compare.says(lambda: rig.a1_bundle.bundle(docs.raw(good), "production", None, 0))
    if said:
        skipped[base] = "no image can have the right start: " + said
        continue
    name_of[base] = p + ":" + base
    docs.RIGHT[p + ":" + base] = good


def edited(good, c):
    d = copy.deepcopy(good)
    if c["op"] == "raw":
        return docs.Doc(docs.Raw(docs.raw(d).replace(c["old"].encode(), c["new"].encode(), 1)))
    if not c["path"]:
        return c["value"]
    holder = docs.at(d, c["path"][:-1])
    if c["op"] == "delete":
        del holder[c["path"][-1]]
    else:
        holder[c["path"][-1]] = c["value"]
    return d


if __name__ == "__main__":
    begun, work, expected = time.time(), [], []
    for c in C["cases"]:
        if c["base"] in name_of:
            work.append((name_of[c["base"]], c["id"], c["why"], edited(C["good"][c["base"]], c)))
            expected.append(c["expected"])
    for c in C["supplement"]:
        if "raw_hex" in c and c.get("length") in (None, len(c["raw_hex"]) // 2) and c["id"] != "key-mismatch":
            data = bytes.fromhex(c["raw_hex"])
            work.append((name_of["E3"], c["id"], c.get("why", ""), docs.Doc(docs.Raw(data))))
            expected.append(c["expected"])
    for n in name_of.values():
        compare.right(n)
    wrong = 0
    with rig.pool() as pool, open(sys.argv[2], "w") as out:
        for row, want in zip(pool.map(compare.look, work, chunksize=4), expected):
            row["verdict"] = compare.verdict(row)
            kinds = ["TOOL" if x[0] else "PRE" if x[1] == "pre-entry" else "RUN" for x in row["ref"].values()]
            if kinds != [w.split(":")[0] for w in want]:
                wrong += 1
                print("other than the catalogue says:", row["rule"], want, kinds, row["ref"]["ordinary"][3][:100])
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(len(work), "documents of", len(C["cases"]) + len(C["supplement"]), "| right starts that run alike:", len(name_of), "| left out:", skipped, "|", wrong, "other than expected |", round(time.time() - begun), "s")
