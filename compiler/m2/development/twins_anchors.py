"""Static test: every G2 control plant finds each anchor exactly once in the current sources.

Run: python -B compiler/m2/development/twins_anchors.py MAPPING.json build-evidence.zip
The two inputs are the frozen G2 mapping and M1 archive that twins.materialize pins by SHA-256.
For every control in twins.TWINS and in m2_run.py's --control choices (each arm where one is needed),
twins.materialize builds the source set in a fresh temporary directory from the current program.c
(archive), m1_runtime.c and live.c, and every anchor that plant() edits is counted before it is
replaced. A control passes when each count is exactly one; a TWINS control must edit at least once,
and a control outside TWINS must not edit. Exit 0 when every control passes, 1 otherwise. No build."""
import ast
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import twins  # noqa: E402

LIMIT = 64  # controls times arms; a larger selection is reported as CAPPED, never as a pass


def run_choices():
    """The --control choices of integration/m2_run.py, read from its syntax tree (not imported)."""
    tree = ast.parse((HERE.parent / "integration/m2_run.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant)
                and node.args[0].value == "--control"):
            for kw in node.keywords:
                if kw.arg == "choices":
                    return tuple(ast.literal_eval(kw.value))
    raise ValueError("m2_run.py --control choices not found")


def selections(table):
    rules = {c["id"]: c for c in table["controls"]}
    for control in sorted(set(twins.TWINS) | set(run_choices())):
        rule = rules[control]
        if control == "5":
            arms = ["release", "call"]
        elif control == "19b":
            arms = [a["K"] for a in rule["arms"]]
        else:
            arms = [None]
        for arm in arms:
            yield control, rule["binding_row"], arm


def check(mapping, archive):
    table = json.loads(mapping)
    original_replace, original_plant = twins.replace, twins.plant
    results, failed = [], False
    chosen = list(selections(table))
    if len(chosen) > LIMIT:
        print(json.dumps({"status": "CAPPED", "selections": len(chosen), "limit": LIMIT}))
        return 1
    for control, row, arm in chosen:
        edits, phase = [], ["transplant"]

        def counted(src, part, old, new):
            if phase[0] == "plant":
                edits.append({"file": part, "anchor": old[:60], "count": src[part].count(old)})
            return original_replace(src, part, old, new)

        def planted(src, c, a):
            phase[0] = "plant"
            try:
                return original_plant(src, c, a)
            finally:
                phase[0] = "after"

        twins.replace, twins.plant = counted, planted
        result = {"control": control, "row": row, "arm": arm}
        try:
            with tempfile.TemporaryDirectory() as scratch:
                twins.materialize(mapping, archive, Path(scratch) / "src", row, control, arm)
            ok = all(e["count"] == 1 for e in edits)
            ok = ok and (bool(edits) if control in twins.TWINS else not edits)
            result.update(status="PASS" if ok else "FAIL", edits=edits)
        except ValueError as error:
            result.update(status="FAIL", refused=str(error).splitlines()[0][:160], edits=edits)
        finally:
            twins.replace, twins.plant = original_replace, original_plant
        failed |= result["status"] != "PASS"
        results.append(result)
        print(json.dumps(result, sort_keys=True))
    if not results:
        print(json.dumps({"status": "FAIL", "check": "no selections"}))
        return 1
    print(json.dumps({"status": "FAIL" if failed else "PASS", "selections": len(results),
                      "failed": [r["control"] for r in results if r["status"] != "PASS"]}))
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.exit(check(Path(sys.argv[1]).read_bytes(), sys.argv[2]))
