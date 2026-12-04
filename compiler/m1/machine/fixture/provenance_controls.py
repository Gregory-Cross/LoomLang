"""Check six valid schedule orders and directed faults in a genuine fixture receipt."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from image import frontier, GateError, agree, check_coordinate, blob, checked_file, digest, read_json, require
from provenance import LIMIT, validate_build


def coordinate_trials(value):
    """Change one component, retaining the rest of the diagnostic path."""
    if isinstance(value, list):
        for i, item in enumerate(value):
            for kind, wrong in coordinate_trials(item):
                yield kind, [*value[:i], wrong, *value[i+1:]]
        return
    # A genuine numeric 0/1 is where ordinary Python equality loses the kind.
    yield "Boolean", bool(value)
    yield "negative", -1
    yield "float", float(value) if type(value) is int else 0.0
    yield "digit string", str(value) if type(value) is int else "123"
    yield "out of range", (1 << 64) + 1


def schedule_states(initial, successors, limit):
    from collections import deque
    def children(state):
        for _, child in successors(state):
            yield child

    def states():
        # Drain one parent's children in order before advancing to the next
        # parent. Append the next generation behind the rest of this level.
        pending = deque([iter((initial,))])
        while pending:
            try:
                state = next(pending[0])
            except StopIteration:
                pending.popleft()
                continue
            yield state
            pending.append(children(state))
    return frontier(states(), limit, "fixture schedule exploration")


def run_controls(plan, report, explore):
    baseline = validate_build(plan, report)
    # This separate enumeration states the dependency relation independently of
    # the replay validator. Each state is a partial schedule, including order.
    edges = {
        "S.c": (), "S.a": ("S.c",), "G.c": (), "G.a": ("G.c",),
        "L": ("S.a", "G.a"),
    }
    keys = {("compile", "subject.o"): "S.c", ("assemble", "subject.o"): "S.a",
            ("compile", "gate.o"): "G.c", ("assemble", "gate.o"): "G.a", ("link", None): "L"}
    original = report["commands"]
    commands = {keys[row["stage"], row["object"]]: row for row in original}
    legal = []

    def next_orders(prefix):
        for event, prerequisites in edges.items():
            if event not in prefix and all(parent in prefix for parent in prerequisites):
                yield event, (*prefix, event)

    visited = 0
    for prefix in schedule_states((), next_orders, 200_000):
        visited += 1
        if len(prefix) == len(edges):
            replay = {**report, "commands": [commands[key] for key in prefix]}
            agree(validate_build(plan, replay), baseline, "lawful order preserves chains and link", order=prefix)
            legal.append(prefix)
    # Same successor relation, separate bounded traversal for the fixture oracle.
    independent = explore((), next_orders, max_states=200_000)
    if independent.verdict == "capped":
        raise GateError(independent.verdict.upper(), "independent schedule enumeration", states=independent.states)
    require(independent.verdict == "complete" and independent.states == visited,
            "fixture schedule cross-check", enumeration=independent.verdict)
    agree(len(legal), 6, "six fixture linear extensions")

    caught = []
    wrong_locations = []
    invalid_coordinates = []

    def check_location(observed, expected, case):
        for key, value in expected.items():
            require(key in observed, "missing provenance fault coordinate", case=case, coordinate=key)
            check_coordinate(observed[key], value, "provenance fault location", case=case, coordinate=key)

    def reject(case, changed, status, check, **location):
        replay = {**report, "commands": changed}
        try:
            validate_build(plan, replay)
        except GateError as err:
            observed = err.record
            check_location(observed, location, case)
            # Keep the genuine reason, parent command and other fields. Corrupt one
            # coordinate at a time and require the very same assertion to reject it.
            for key, value in location.items():
                if isinstance(value, list):
                    last = value[-1]
                    wrong_value = [*value[:-1], (0 if last else 1) if type(last) is int else str(last) + "!"]
                elif type(value) is int:
                    wrong_value = value + 1
                else:
                    wrong_value = str(value) + "!"
                trials = [("distinct value", wrong_value), *coordinate_trials(value)]
                for kind, candidate in trials:
                    try:
                        check_location({**observed, key: candidate}, location, case)
                    except GateError as fault:
                        agree([fault.record["check"], fault.record["coordinate"]],
                              ["provenance fault location", key], "wrong-location control rejection", case=case)
                    else:
                        raise GateError("MISMATCH", "wrong provenance location admitted", case=case, coordinate=key)
                    row = {"case": case, "coordinate": key, "expected": value, "wrong": candidate}
                    if kind == "distinct value":
                        wrong_locations.append(row)
                    else:
                        invalid_coordinates.append({**row, "kind": kind})
            agree([observed["status"], observed["check"]], [status, check], "provenance fault diagnostic", case=case)
            caught.append({"case": case, "observed": observed})
        else:
            raise GateError("MISMATCH", "provenance fault admitted", case=case)

    s_c, s_a, g_c, g_a, link = (commands[key] for key in ("S.c", "S.a", "G.c", "G.a", "L"))
    normal = [s_c, s_a, g_c, g_a, link]
    reject("assembly before producer", [s_a, s_c, g_c, g_a, link], "INCOMPLETE",
           "build assembly producer unavailable", command=0, object="subject.o")
    reject("duplicate producer", [s_c, s_a, g_c, g_c, g_a, link], "INCOMPLETE",
           "duplicate build command", command=3, step="compile:gate.o")
    reject("missing gate object producer", [s_c, s_a, g_c, link], "INCOMPLETE",
           "build link dependencies unavailable", command=3, missing=["assemble:gate.o"])
    reject("missing link", normal[:-1], "MISMATCH", "build command coverage", missing=["link"], difference_path=[4])
    reject("command after link", [*normal, s_c], "INCOMPLETE",
           "build link is not terminal", command=4, step="link")
    reject("invalid command delays link", [*normal[:-1], {**s_a, "stage": "extra"}, link], "INCOMPLETE",
           "unrecognized build command", command=4, step="extra:subject.o")

    def reject_field(case, command, edits, status, check, **location):
        changed = list(normal)
        changed[command] = {**changed[command], **edits}
        reject(case, changed, status, check, command=command, **location)

    reject_field("wrong observed compiler", 0, {"observed_image": s_a["observed_image"]},
                 "MISMATCH", "provenance helper image", object="subject.o", difference_path=["path"])
    reject_field("wrong observed compiler path", 0, {"observed_path": s_a["observed_path"]},
                 "INCOMPLETE", "provenance observed process image path", object="subject.o", field="observed_path")
    wrong_file = dict(s_a["observed_file"])
    wrong_file["file_index"] += 1
    reject_field("wrong observed assembler file", 1, {"observed_file": wrong_file},
                 "MISMATCH", "provenance observed process file identity", object="subject.o", difference_path=["file_index"])
    reject_field("wrong expanded assembler argv", 1, {"expanded_argv": [*s_a["argv"], "other.s"]},
                 "MISMATCH", "provenance expanded argv", object="subject.o", difference_path=[len(s_a["argv"])])
    reject_field("unbound response file invocation", 1, {"argv": [s_a["argv"][0], "@missing.rsp"]},
                 "INCOMPLETE", "provenance unexpanded argv", object="subject.o", field="argv", difference_path=[1])
    reject_field("spurious response file receipt", 1, {"response_files": [s_c["outputs"]["subject.d"]]},
                 "MISMATCH", "provenance response file inventory", object="subject.o", difference_path=[0])

    headers = g_c["inputs"][1:]
    windows = [item for item in headers if Path(item["path"]).name.lower() == "windows.h"]
    require(len(windows) == 1, "one actual Windows header control subject")
    header = windows[0]
    header_index = g_c["inputs"].index(header)
    reject_field("omitted actual header", 2, {"inputs": [item for item in g_c["inputs"] if item != header]},
                 "MISMATCH", "provenance dependency paths", object="gate.o", difference_path=[header_index])
    sha = header["sha256"]
    bad_digest = ("1" if sha[0] == "0" else "0") + sha[1:]
    wrong_headers = [{**item, "sha256": bad_digest} if item == header else item for item in g_c["inputs"]]
    reject_field("changed actual header digest", 2, {"inputs": wrong_headers}, "MISMATCH",
                 "provenance file identity", object="gate.o", input="dependency", path=header["path"], input_index=header_index, difference_path=["sha256"])
    reject_field("unrelated retained assembly", 1, {"inputs": g_a["inputs"]}, "MISMATCH",
                 "provenance assembler inputs", object="subject.o", difference_path=[0, "path"])
    wrong_link = list(link["argv"])
    left, right = wrong_link.index("subject.o"), wrong_link.index("gate.o")
    wrong_link[left], wrong_link[right] = wrong_link[right], wrong_link[left]
    reject_field("changed fixed linker order", 4, {"argv": wrong_link, "expanded_argv": wrong_link},
                 "MISMATCH", "provenance launched argv", object=None, difference_path=[min(left, right)])

    missing_pin = dict(g_c["held_input_files"])
    del missing_pin[header["path"]]
    reject_field("missing held actual header", 2, {"held_input_files": missing_pin}, "MISMATCH",
                 "provenance held input files", object="gate.o", difference_path=[header["path"]])

    # No control writes to or launches the genuine build. Verify the baseline
    # again to guard accidental shared-record changes during the mutations.
    agree(validate_build(plan, report), baseline, "unchanged provenance positive after controls")
    return {"status": "PASS", "schedules": {"states": visited, "edges": visited-1, "matched": legal},
            "controls": caught, "wrong_locations": wrong_locations,
            "invalid_coordinates": invalid_coordinates}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan", type=Path)
    cli.add_argument("receipt", type=Path)
    cli.add_argument("--bounded-module-dir", type=Path, required=True)
    args = cli.parse_args()
    sys.path.insert(0, str(args.bounded_module_dir.resolve(strict=True)))
    from bounded import explore

    raw_plan = blob(args.plan, LIMIT)
    plan = read_json(raw_plan)
    report = read_json(checked_file(plan["build"]))
    try:
        receipt = run_controls(plan, report, explore)
    except GateError as err:
        receipt = err.record
    receipt.update(plan_sha256=digest(raw_plan), build_sha256=plan["build"]["sha256"])
    with args.receipt.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(receipt, f, indent=2, allow_nan=False)
        f.write("\n")
    print(receipt["status"], receipt.get("check", ""))
    raise SystemExit(0 if receipt["status"] == "PASS" else 1)
