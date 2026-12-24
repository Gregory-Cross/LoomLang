import copy
def variants(doc):      # one site changed: and<->or, add<->sub, one case number, first branch of a choice
    for d, x in doc["program"]["definitions"].items():
        for s, r in x["sites"].items():
            q = copy.deepcopy(doc); t = q["program"]["definitions"][d]["sites"][s]
            if r[0] == "prim" and r[1] in ("add", "sub", "and", "or", "xor", "shl", "shr", "mul"): t[1] = {"add": "sub", "sub": "add", "and": "or", "or": "and", "xor": "or", "shl": "shr", "shr": "shl", "mul": "add"}[r[1]]
            elif r[0] == "case" and dict(doc["declarations"]).get(r[1], 2) > 1: t[2] = (r[2] + 1) % (dict(doc["declarations"]).get(r[1]) or {"truth": 2, "option": 2, "order": 3}[r[1]])
            else: continue
            yield d, s, r[:2], q
