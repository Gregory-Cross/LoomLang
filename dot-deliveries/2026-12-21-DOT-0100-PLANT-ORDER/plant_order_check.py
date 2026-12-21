#!/usr/bin/env python3
"""Card 0100 portable evidence model. Never imports or executes Loom code."""
import argparse
import ast
import hashlib
import itertools
import json
import re
import sys
from pathlib import Path

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
REPO = "https://github.com/Gregory-Cross/LoomLang"
OPEN = "compiler/m2/OPEN-ITEM.md"
REC = "compiler/m2/development/a1_recording.py"
TEST = "compiler/m2/development/test_a1_recording.py"
FROZEN = "compiler/m2/frozen/A1/"
FILE_CAP = 512 * 1024
AST_CAP = 40000
ROW_CAP = 64
TUPLE_CAP = 32
FIXTURE_CAP = 120
PUBLIC = (
    ("compiler/m2/OPEN-ITEM.md", "6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a"),
    ("compiler/m2/development/a1_recording.py", "618e4798f12be9992da44dcfa028e015b1f97fd34f098b430950b8f721b66661"),
    ("compiler/m2/development/test_a1_recording.py", "49f2a58106b5393be9a7bc15fa2887662b82e5016620f4fb0d7928319e86709f"),
    ("compiler/m2/frozen/A1/addenda/POP5/starts/LET3.json", "a0db8c9f7d583c392ccab513d9db8d728a50eb32d8b3f13184020cf5ac8bcfe3"),
    ("compiler/m2/frozen/A1/addenda/POP5/starts/LET4.json", "ce3bc5ef0986960d1cac90a677a64b6e15772bccc1ad4e6a5dc5f29fbe153f34"),
    ("compiler/m2/frozen/A1/batch-A/starts/AG01.json", "8555d1a8b7bf5e742f7666ff33a6eb8c36bbce06b113486d2c067b84c6150393"),
    ("compiler/m2/frozen/A1/batch-B/starts/G08.json", "ade31c7b56c51e04932bd162ce4be29de421d767cd4bc3ab1f01290e4dd17de1"),
    ("compiler/m2/frozen/A1/batch-B/starts/CB4.json", "01b2a415db0590cfe0542b460977c8c4d1b9abe39da0d16f8adf602310f9091b"),
    ("compiler/m2/frozen/A1/addenda/POP2/starts/G07.json", "9ca2c9ec5ed380c3fdac0cae624ac0202a109b9d6d0a1b9af16a435426c8cb9a"),
    ("compiler/m2/frozen/A1/batch-B/starts/CB2.json", "ac0f3422aa6bf57c1bfb98210db13c09c4c215e82e93631328f542422b4e66f0"),
    ("compiler/m2/frozen/A1/batch-B/starts/G19.json", "3b54086cdd4b79af393c09799972f681f7e5fb16751ae093660816f69a18f21c"),
    ("compiler/m2/frozen/A1/addenda/POP2/starts/G25.json", "025d662270bbf551be2a38c99efac57737a87c7fe89e6ea331b7b768bce562a1"),
    ("compiler/m2/frozen/A1/addenda/POP4/starts/NC1.json", "8625f6fb148b30af3d59d5203ffc36fb36b30baaf316cbc725d1c8f9b0160eca"),
    ("compiler/m2/frozen/A1/batch-B/starts/CB1.json", "6273777823de67419914ef12711fb9cadc16c39261463738338d62bc82474a6d"),
    ("compiler/m2/frozen/A1/batch-B/starts/G05.json", "8086ba76174849142c4315b0fcd0b24b7c6a880960c06d9caaa1f0cdec4acb61"),
)
DIGEST = re.compile(r"[0-9a-f]{64}")
PLANT = re.compile(r"[A-Z][A-Z0-9_]*")


class Refusal(Exception):
    pass


def check(condition, tag):
    if not condition:
        raise Refusal(tag)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    with path.open("rb") as handle:
        raw = handle.read(FILE_CAP + 1)
    check(len(raw) <= FILE_CAP, "CAPPED:file size")
    return raw


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        check(key not in obj, "JSON_DUPLICATE_KEY")
        obj[key] = value
    return obj


def read_json(path):
    return json.loads(read(path).decode("utf-8"), object_pairs_hook=unique_object)


def emit(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def parsed(raw):
    tree = ast.parse(raw.decode("utf-8"))
    check(sum(1 for _ in itertools.islice(ast.walk(tree), AST_CAP + 1))
          <= AST_CAP, "CAPPED:AST nodes")
    return tree


def assigned(tree, name):
    nodes = [
        line.value for line in tree.body
        if type(line) is ast.Assign and len(line.targets) == 1
        and type(line.targets[0]) is ast.Name and line.targets[0].id == name
    ]
    check(len(nodes) == 1, "ASSIGNMENT:" + name)
    return nodes[0]


def string(node, tag):
    check(type(node) is ast.Constant and type(node.value) is str, tag)
    return node.value


def plant_tuple(node):
    check(type(node) is ast.Tuple and 0 < len(node.elts), "PLANT_TUPLE_KIND")
    check(len(node.elts) <= TUPLE_CAP, "CAPPED:plant tuple size")
    out = []
    for item in node.elts:
        check(type(item) is ast.Constant
              and (item.value is None or
                   (type(item.value) is str and PLANT.fullmatch(item.value) is not None)),
              "PLANT_KIND")
        check(item.value not in out, "DUPLICATE_PLANT")
        out.append(item.value)
    return tuple(out)


def parse_literal(node):
    check(type(node) is ast.Dict, "TABLE_LITERAL")
    check(len(node.keys) <= ROW_CAP, "CAPPED:rows")
    seen = set()
    out = []
    for key_node, value in zip(node.keys, node.values, strict=True):
        key = string(key_node, "DIGEST_KIND")
        check(DIGEST.fullmatch(key) is not None, "DIGEST_FORMAT")
        check(key not in seen, "DUPLICATE_KEY")
        seen.add(key)
        out.append((key, plant_tuple(value)))
    # No dict for the literal until the ordered, uniqueness-checked pairs exist.
    return tuple(out)


def require_gate_shape(tree):
    functions = [x for x in tree.body if type(x) is ast.FunctionDef and x.name == "instrument"]
    check(len(functions) == 1 and bool(functions[0].body), "GATE_SHAPE")
    source = ('if meta["mode"] != "development" or '
              'meta["plant"] not in _PLANTS.get(meta["source"], ()):\n'
              '    raise ValueError("recording selection")')
    claimed = ast.parse(source).body[0]
    check(ast.dump(functions[0].body[0]) == ast.dump(claimed), "GATE_SHAPE")


def case_rows(tree, by_path):
    table = assigned(tree, "CASES")
    check(type(table) is ast.Tuple, "CASES_TUPLE")
    check(len(table.elts) <= ROW_CAP, "CAPPED:CASES rows")
    by_alias = {x: string(assigned(tree, x), "CASE_ALIAS") for x in ("AG01", "G08")}
    result = {}
    for ordinal, row in enumerate(table.elts, 1):
        check(type(row) is ast.Tuple and len(row.elts) == 2, "CASE_ROW")
        name, plants = row.elts
        if type(name) is ast.Name:
            check(name.id in by_alias, "CASE_ALIAS")
            relative = by_alias[name.id]
        else:
            relative = string(name, "CASE_PATH_KIND")
        path = FROZEN + relative
        # The path label is checked against sealed data, never followed here.
        check(path in by_path and path not in result, "CASE_PATH_BINDING")
        result[path] = (ordinal, row.lineno, plant_tuple(plants))
    return result


def gate(mode, key, plant, lookup):
    return "ALLOW" if mode == "development" and plant in lookup.get(key, ()) else "REFUSE"


def proof_pin(candidate, sealed, all_starts):
    check(len(candidate) == len(sealed), "ROW_COUNT")
    check({key for key, _ in candidate} == all_starts, "START_POPULATION")
    for (key, plants), (key_pin, plants_pin) in zip(candidate, sealed, strict=True):
        check(key == key_pin, "ROW_POSITION")
        check(plants == plants_pin, "PLANT_TUPLE")
    return "PASS"


def sets(rows):
    return {(k, p) for k, ps in rows for p in ps}


def assess(candidate_ast, sealed, all_starts):
    try:
        candidate = parse_literal(candidate_ast)
    except Refusal as exc:
        if str(exc).startswith("CAPPED:"):
            raise
        return {"literal": "REFUSE:" + str(exc)}
    result = {"literal": "PASS",
              "keyed_lookup_same": dict(candidate) == dict(sealed),
              "pair_membership_same": sets(candidate) == sets(sealed)}
    try:
        result["pin"] = proof_pin(candidate, sealed, all_starts)
    except Refusal as exc:
        result["pin"] = "REFUSE:" + str(exc)
    return result


def candidate_ast(node, *, swap=None, edit=None, insert=False):
    keys, values = list(node.keys), list(node.values)
    if swap is not None:
        left, right = swap
        keys[left], keys[right] = keys[right], keys[left]
        values[left], values[right] = values[right], values[left]
    if insert:
        keys.insert(1, keys[0])
        values.insert(1, values[0])
    if edit is not None:
        i, new_key, new_plants = edit
        if new_key is not None:
            keys[i] = ast.Constant(value=new_key)
        if new_plants is not None:
            values[i] = ast.Tuple(elts=[ast.Constant(value=x) for x in new_plants], ctx=ast.Load())
    return ast.Dict(keys=keys, values=values)


def controls(name, node, sealed, by_name, by_path):
    lookup = dict(sealed)
    i = next(i for i, (k, _) in enumerate(sealed) if k == by_name["AG01"][1])
    ag = sealed[i][1]
    check(ag[0] is None and len(ag) == 6, "AG01_CONTROL_PREMISE")
    if name == "wrong-start-same-tuple":
        expected_path, expected_digest = by_name["LET3"]
        offered_path, offered_digest = by_name["LET4"]
        check(expected_path != offered_path and expected_digest != offered_digest
              and lookup[expected_digest] == lookup[offered_digest] == (None,),
              "LET_CONTROL_PREMISE")
        actual = gate("development", offered_digest, None, lookup)
        return {"gate": actual,
                "expected_start": "PASS" if by_path[expected_path] == offered_digest
                else "REFUSE:SELECTED_START_BINDING"}
    if name == "cross-pair":
        return {"gate": gate("development", by_name["G08"][1], "CB3", lookup)}
    if name == "duplicate-literal-key":
        candidate = candidate_ast(node, insert=True)
    elif name == "stale-digest":
        check("0" * 64 not in lookup, "STALE_CONTROL_PREMISE")
        candidate = candidate_ast(node, edit=(i, "0" * 64, None))
    elif name == "lost-null-plant":
        candidate = candidate_ast(node, edit=(i, None, ag[1:]))
    elif name == "duplicate-tuple-member":
        candidate = candidate_ast(node, edit=(i, None, ag + (ag[1],)))
    elif name == "reversed-ag01-tuple":
        candidate = candidate_ast(node, edit=(i, None, ag[::-1]))
    elif name == "boolean-as-plant":
        candidate = candidate_ast(node, edit=(i, None, (True,) + ag[1:]))
    else:
        raise Refusal("UNKNOWN_FIXTURE")
    return assess(candidate, sealed, set(by_path.values()))


def run(input_root, delivery):
    binding = read_json(delivery / "INPUT_BINDINGS.json")
    check(binding["commit"] == PIN and binding["repository"] == REPO
          and [(m["path"], m["sha256"]) for m in binding["members"]] == list(PUBLIC),
          "BINDINGS")
    raw = {}
    verified = {}
    for path, pinned_digest in PUBLIC:
        raw[path] = read(input_root / path)
        verified[path] = digest(raw[path])
        check(verified[path] == pinned_digest, "INPUT_SHA256:" + path)
    by_path = {path: sha for path, sha in verified.items() if path.startswith(FROZEN)}
    by_name = {Path(path).stem: (path, sha) for path, sha in by_path.items()}
    by_digest = {sha: path for path, sha in by_path.items()}
    check(len(by_path) == len(by_name) == len(by_digest) == 12, "RAW_START_POPULATION")
    rec = parsed(raw[REC])
    test = parsed(raw[TEST])
    require_gate_shape(rec)
    node = assigned(rec, "_PLANTS")
    sealed = parse_literal(node)
    check(len(sealed) == 12 and set(by_digest) == {k for k, _ in sealed}, "START_JOIN")
    check(sum(len(plants) for _, plants in sealed) == 17, "PAIR_POPULATION")
    cases = case_rows(test, by_path)
    indexed = {by_digest[k]: ps for k, ps in sealed}
    check(all(indexed[p] == item[2] for p, item in cases.items()), "CASES_TUPLE_BINDING")
    rows = []
    uncovered = []
    for ordinal, ((key, plants), literal) in enumerate(zip(sealed, node.keys, strict=True), 1):
        path = by_digest[key]
        case = cases.get(path)
        membership = [{"plant": p, "in_CASES": case is not None and p in case[2]} for p in plants]
        uncovered.extend({"path": path, "plant": item["plant"]} for item in membership
                         if not item["in_CASES"])
        rows.append({"ordinal": ordinal, "path": path, "sha256": key,
                     "source_line": literal.lineno, "plants": list(plants),
                     "CASES_ordinal": case[0] if case else None,
                     "CASES_line": case[1] if case else None,
                     "test_membership": membership})
    check(len(cases) == 10 and [Path(x["path"]).stem for x in uncovered] == ["LET3", "LET4"]
          and all(x["plant"] is None for x in uncovered), "CASES_COVERAGE")
    check(proof_pin(sealed, sealed, set(by_digest)) == "PASS", "HEALTHY_PIN")
    ordered = {"label": "SOURCE position, raw digest, tuple and CASES correspondence",
               "commit": PIN, "ordinal_base": 1, "rows": rows,
               "total_starts": len(rows), "total_pairs": len(sets(sealed)),
               "CASES_starts": len(cases), "CASES_pairs": len(sets(sealed)) - len(uncovered),
               "not_in_CASES": uncovered}
    plan = read_json(delivery / "FIXTURES.json")
    fixtures = plan["fixtures"]
    check(type(fixtures) is list and len(fixtures) <= FIXTURE_CAP, "CAPPED:fixtures")
    check(plan["maximum_total_fixtures"] == FIXTURE_CAP and len(fixtures) == 108,
          "FIXTURE_POPULATION")
    seen_ids = set()
    seen_select = set()
    seen_swap = set()
    seen_controls = set()
    results = []
    for fixture in fixtures:
        id_ = fixture["id"]
        check(type(id_) is str and id_ not in seen_ids, "FIXTURE_ID")
        seen_ids.add(id_)
        kind = fixture["kind"]
        if kind == "selection":
            row, p, mode = fixture["row"], fixture["plant_index"], fixture["mode"]
            check(type(row) is int and 1 <= row <= len(sealed), "FIXTURE_ROW")
            key, plants = sealed[row - 1]
            check(type(p) is int and 0 <= p < len(plants)
                  and mode in ("development", "production"), "FIXTURE_SELECTION")
            check((row, p, mode) not in seen_select, "DUPLICATE_FIXTURE_SELECTION")
            seen_select.add((row, p, mode))
            actual = {"gate": gate(mode, key, plants[p], dict(sealed))}
        elif kind == "swap":
            a, b = fixture["left"], fixture["right"]
            check(type(a) is int and type(b) is int and 1 <= a < b <= len(sealed), "FIXTURE_SWAP")
            check((a, b) not in seen_swap, "DUPLICATE_FIXTURE_SWAP")
            seen_swap.add((a, b))
            actual = assess(candidate_ast(node, swap=(a - 1, b - 1)), sealed, set(by_digest))
        elif kind == "control":
            actual = controls(id_, node, sealed, by_name, by_path)
            seen_controls.add(id_)
        else:
            raise Refusal("FIXTURE_KIND")
        check(actual == fixture["want"], "OUTCOME:" + id_ + ":" + repr(actual))
        results.append({"id": id_, "actual": actual})
    check(len(seen_select) == 34 and len(seen_swap) == 66 and len(seen_controls) == 8,
          "FIXTURE_COUNTS")
    emit(delivery / "PLANT-ORDER.json", ordered)
    emit(delivery / "CHECK-RESULTS.json",
         {"label": "INFERENCE bounded portable author replay",
          "fixture_count": len(results), "limit": FIXTURE_CAP,
          "development_allowed": 17, "production_refused": 17,
          "swaps_lookup_same": sum(x["actual"].get("keyed_lookup_same") is True
                                   for x in results if x["id"].startswith("swap:")),
          "swaps_membership_same": sum(x["actual"].get("pair_membership_same") is True
                                       for x in results if x["id"].startswith("swap:")),
          "swaps_pin_refused": sum(x["actual"].get("pin") == "REFUSE:ROW_POSITION"
                                  for x in results if x["id"].startswith("swap:")),
          "supplemental_controls": len(seen_controls), "results": results})
    print("PASS 15 pinned inputs; 12 starts / 17 pairs; CASES 10 / 15.")
    print("PASS 17 allowed in development; 17 refused in production.")
    print("PASS 66 row swaps preserve lookup and membership; all 66 fail positional pin.")
    print("PASS eight supplemental controls, 108/120 fixtures; no cap reached.")
    print("NOT RUN repository tests, native build, recorder image, private pin/replay.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_root", type=Path, help="Explicit directory of pinned public blobs")
    parser.add_argument("delivery", type=Path, help="Explicit directory with fixtures and bindings")
    args = parser.parse_args()
    try:
        run(args.input_root, args.delivery)
    except (Refusal, OSError, SyntaxError, ValueError, TypeError, KeyError, RecursionError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
