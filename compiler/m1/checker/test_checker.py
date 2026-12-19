"""Run this component's positive forms and stage-selective controls, serially."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import shutil

from build_checker import bootstrap, ROOT, RUNTIME_PATCH
from coordinate_cases import cases as coordinate_cases


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def record(path):
    return json.loads(path.read_bytes())


def binding(data):
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def require(test, message):
    if not test:
        raise ValueError(message)


def positive(case, digest):
    entry = [0, None, "entry", []]
    if case in ("P1", "P2", "P4"):
        op = "local" if case == "P1" else "literal"
        constants = [] if op == "local" else [["v1", 5 if case == "P2" else 2**64]]
        origins = [entry, [0, 0, op, []]]
        defs = [[0, 1, [["enter", 0], [op, 0, 1, 0]], ["return", 0]]]
    else:
        constants = [["v1", 5]]
        j, k = (1, 2) if case == "P01" else (2, 1)
        origins = [entry, [0, 0, "call", []], [0, 1, "local", [[0, 0, j, 1]]],
                   [0, 2, "literal", [[0, 0, k, 2]]], [1, 0, "local", []]]
        reads = [["local", 0, 2, 0], ["literal", 1, 3, 0]] if case == "P01" else [
                 ["literal", 0, 3, 0], ["local", 1, 2, 0]]
        defs = [[0, 1, [["enter", 0], *reads, ["call", 2, 1, 1, [0, 1]]], ["return", 2]],
                [1, 2, [["local", 0, 4, 0]], ["return", 0]]]
    return {"format": "M1-form-1", "entry": 0, "subject": digest, "constants": constants,
            "origins": origins, "defs": defs}


def run(args):
    out = args.out.resolve()
    require(ROOT.resolve() in out.parents, "choose a fresh native scratch directory")
    out.mkdir(parents=True, exist_ok=False)
    # The checker's edition contains no good forms and no fault register.
    sparse = out / "isolated-edition" / "piece-0"
    sparse.mkdir(parents=True)
    source = args.expect.resolve().parent
    spec = record(args.expect)
    cases = record(source / "SUBJECTS.json")
    references = [spec["subject_index"], spec["standard_bound"], spec["representation"]]
    for case, row in cases.items():
        references.extend(row[key] for key in ("subject", "post_read", "rendering", "labels"))
        references.extend(spec["positive_manifests"][case].values())
    for ref in references:
        rel = Path(ref["path"]).relative_to("piece-0")
        data = (source / rel).read_bytes()
        require(binding(data) == {k: ref[k] for k in ("sha256", "bytes")}, str(rel))
        dest = sparse / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    (sparse / "EXPECTED.json").write_bytes(args.expect.read_bytes())
    twins = {x["id"]: x for x in record(source / "CONTROL-TWINS.json")["tests"]}
    forms = {case: positive(case, cases[case]["subject"]["sha256"]) for case in
             ("P1", "P2", "P4", "P01", "P02")}
    tests = []
    for case, value in forms.items():
        raw = wire(value)
        require(raw == (source.parent / cases[case]["form"]["path"]).read_bytes(), "hand form " + case)
        tests.append((case, case, raw, "PASS", None))
    def fault(name, gate, edit, control=None):
        form = copy.deepcopy(forms["P01"])
        edit(form)
        raw = wire(form)
        if control:
            ref = twins[control]["fault_input"][0]
            require(raw == (source.parent / ref["path"]).read_bytes(), "hand twin " + control)
        tests.append((name, "P01", raw, gate, None))
    def replace_at(path, value):
        def modify(form):
            target = form
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
        return modify

    steps = ["defs", 0, 2]
    operands = steps + [3, 4]
    fault("operand", "W2", replace_at(operands, [1, 0]), "W-operand-only")
    fault("coherent", "G1", lambda f: f.update(defs=forms["P02"]["defs"], origins=forms["P02"]["origins"]),
          "G-coherent-other-order")
    fault("undefined", "W1", replace_at(operands + [0], 9), "W-undefined-temp")
    fault("duplicate-origin", "W1", replace_at(steps + [2, 2], 2), "W-duplicate-origin")
    fault("arity", "W1", replace_at(["defs", 1, 1], 1), "W-arity")
    fault("extra-enter", "W2", lambda f: f["defs"][1][2].insert(0, ["enter", 0]), "W-extra-enter")
    fault("same-operand", "W2", replace_at(operands + [1], 0))
    fault("wrong-return", "W2", replace_at(["defs", 0, 3, 1], 0))
    fault("extra-field", "W1", lambda f: f.update(guards=[]))
    fault("cycle", "W1", replace_at(steps + [3, 3], 0))
    fault("extra-origin", "W1", lambda f: f["origins"].append([1, 1, "local", []]))
    fault("bad-origin-owner", "W1", replace_at(["origins", 2, 0], 3))
    fault("missing-enter", "W2", lambda f: f["defs"][0][2].pop(0))
    fault("wrong-slot", "G1", replace_at(["defs", 1, 2, 0, 3], 1))
    fault("changed-literal", "G1", replace_at(["constants", 0, 1], 6))
    fault("wrong-subject", "G1", replace_at(["subject"], forms["P02"]["subject"]))
    fault("undefined-return", "W1", replace_at(["defs", 0, 3, 1], 9))
    raw = wire(forms["P01"])
    tests.extend([("extra-lf", "P01", raw + b"\n", "W1", None),
                  ("duplicate-key", "P01", b'{"entry":0,' + raw[1:], "W1", None)])
    for id_, tamper in [("runtime-drift", "abi"), ("made-inventory", "use_once_made"),
                        ("consumed-inventory", "use_once_consumed"), ("root-request", "root_requests"),
                        ("mean-guard", "admission"), ("label-drift", "labels.json"),
                        ("manifest-omission", "Ma.json"), ("bound-drift", "bound.json")]:
        tests.append((id_, "P01", raw, "G1" if tamper == "labels.json" else "G2", tamper))
    # Keep raw strings: Path would discard trailing dots and separators.
    spellings = {"absolute": None, "relative": "P01", "dot": ".",
                 "trailing-dot": "P01/.", "separator": "P01/"}
    paths = {"index-" + key: (value, False) for key, value in spellings.items()}
    paths["index-missing"] = (".", True)
    for name, (_, missing) in paths.items():
        tests.append((name, "P01", raw, "G2" if missing else "PASS", None))
    extra, locations = coordinate_cases(forms, wire)
    tests.extend(extra)
    artifact_paths = {}

    def indexed(name, case, gate, base, ref):
        path = (base / ref["path"]).resolve()
        require(path.is_relative_to(base.resolve()), "indexed path outside packet")
        raw = path.read_bytes()
        require(binding(raw) == {k:ref[k] for k in ("bytes","sha256")}, name)
        artifact_paths[name] = path
        tests.append((name, case, raw, gate, None))

    root = args.lowerer.resolve()
    production = record(root / "forms/INDEX.json")["cases"]
    controls = record(root / "controls/INDEX.json")["controls"]
    require(sorted(r["case"] for r in production) == sorted(forms), "lowerer case set")
    gates = {"W-operand-only": "W2", "G-coherent-other-order": "G1"}
    require(sorted(r["control"] for r in controls) == sorted(gates), "lowerer twin set")
    for row in production:
        indexed("lowered-" + row["case"], row["case"], "PASS", root, row["form"])
    for row in controls:
        indexed("lowered-" + row["control"], "P01", gates[row["control"]], root / "controls", row["form"])
    details = {
        "undefined": ("undefined temporary", {"block": 0, "instruction": 3, "site": 0, "argument": 1},
                      "earlier definition", 9),
        "duplicate-origin": ("origin operation", {"block": 0, "instruction": 2, "site": 1, "argument": 1}, "literal", "local"),
        "arity": ("callee arity", {"block": 0, "instruction": 3, "site": 0}, 2, 1),
        "extra-enter": ("root-only initial enter", {"block": 1, "instruction": 0, "origin_block": 0}, None, None),
    }
    core = bootstrap()
    env = core.private_environment(out)
    journal, results = [], []
    summary = {"selected": len(tests), "results": results, "journal": journal, "executable":core.sha(args.exe)}
    try:
        with core.slots(("build", "run"), journal):
            for name, case, data, gate, change in tests:
                work = out / name
                work.mkdir()
                formfile = work / "form.json"
                formfile.write_bytes(data)
                bundle = args.interfaces.resolve() / case
                abi = args.runtime.resolve()
                cwd, piece1 = out, bundle
                if name in paths:
                    spelling, missing = paths[name]
                    fixture = work / "P01"
                    fixture.mkdir()
                    for filename in ["receipt.json", "interface.json", *record(bundle / "interface.json")["artifacts"]]:
                        shutil.copyfile(bundle / filename, fixture / filename)
                    index = (args.interfaces / "INDEX.json").read_bytes()
                    if not missing:
                        (work / "INDEX.json").write_bytes(index)
                    (fixture / "INDEX.json").write_bytes(index if missing else b"decoy")
                    cwd = fixture if spelling == "." else work
                    piece1 = str(fixture) if spelling is None else spelling
                if change == "abi":
                    copy_path = work / "interface.md"
                    copy_path.write_bytes(abi.read_bytes() + b"\n")
                    abi = copy_path
                elif change:
                    target = work / "inputs"
                    target.mkdir()
                    interface = record(bundle / "interface.json")
                    for filename in ["receipt.json", "interface.json", *interface["artifacts"]]:
                        shutil.copyfile(bundle / filename, target / filename)
                    bundle = piece1 = target
                    filename = change if isinstance(change, str) and change.endswith(".json") else "Mean.json"
                    value = record(bundle / filename)
                    if isinstance(change, tuple):
                        key, replacement = change
                        value[key] = replacement
                    elif change == "labels.json":
                        value["origins"][2][-1] = "wrong.observer"
                    elif change == "Ma.json":
                        value["entries"].remove(["resource:stack","ii","assumed","run"])
                    elif change == "bound.json":
                        value["meaning_allow"].pop()
                    elif change == "admission":
                        value[change] = "unchecked"
                    else:
                        value[change] = ["planted"]
                    new = wire(value)
                    (bundle / filename).write_bytes(new)
                    interface["artifacts"][filename].update(binding(new))
                    (bundle / "interface.json").write_bytes(wire(interface))
                    prior = record(bundle / "receipt.json")
                    prior["interface"].update(binding(wire(interface)))
                    (bundle / "receipt.json").write_bytes(wire(prior))
                receipt = work / "result.json"
                argv = [args.exe.resolve(), "--expect", sparse / "EXPECTED.json", "--piece1", piece1,
                        "--case", case, "--runtime", abi, "--form", artifact_paths.get(name, formfile), "--receipt", receipt]
                if not name.startswith("lowered-"):
                    argv += ["--lowering", args.lowerer.resolve() / "forms" / case]
                result = core.launch(argv, cwd, env, journal)
                msg = f"{name}: {result['exit_code']} {result['stderr']}"
                require(result["exit_code"] == int(gate != "PASS") and receipt.exists(), msg)
                v = record(receipt)
                observed = v.get("first_failed", v["G"])
                require(gate == observed and v["inputs"]["form"] == binding(data), msg + str(v))
                require(v["W"] == ("FAIL" if gate.startswith("W") else "PASS"), msg)
                require(v["G"] == ("NOT REACHED" if gate.startswith("W") else
                                    "PASS" if gate == "PASS" else "FAIL"), msg)
                require(not v["c_emitted"] and v["C"] == ("CLEARED FOR PRINTING" if gate=="PASS" else "WITHHELD"), msg)
                require(v["inputs"]["required_runtime_patch"] == RUNTIME_PATCH, msg)
                if name == "index-missing":
                    require(v["invariant"] == "required input unavailable: piece_1_index" and
                            v["expected"] == "INDEX.json" and v["actual"] is None and
                            "piece_1_index" not in v["inputs"], msg)
                elif name in paths:
                    require(receipt.read_bytes() == (out / "P01/result.json").read_bytes(), msg)
                if name in locations:
                    require((v["invariant"],v["where"]) == locations[name], msg + str(v))
                if name in details:
                    require((v["invariant"], v["where"], v["expected"], v["actual"]) == details[name], msg)
                if name in ("operand", "lowered-W-operand-only"):
                    require((v["where"],v["expected"],v["actual"]) ==
                            ({"block":0,"site":0,"instruction":3,"argument":1}, [0,0,1,2], [0,0,2,2]), msg)
                if name in ("coherent", "lowered-G-coherent-other-order"):
                    require(v["where"] == {"block":0,"site":1,"instruction":1,"argument":1,"caller_site":"d0.n0"}
                            and v["expected"] == ["d0.n1","local"] and v["actual"] == ["d0.n2","literal"], msg)
                if gate == "PASS":
                    s = v["scope"]
                    producer = args.lowerer.resolve() / "forms" / case
                    for field, source_path in [("lowering_declarations", producer/"declarations.json"),
                                               ("lowering_receipt", producer/"receipt.json"),
                                               ("piece_1_index", args.interfaces/"INDEX.json"),
                                               ("runtime_header", abi.with_name("m1_runtime.h"))]:
                        require(v["inputs"][field] == binding(source_path.read_bytes()), msg+" "+field)
                    entries = s["declared_runtime_entries"]
                    require([row["name"] for row in entries] == record(producer/"declarations.json")["runtime_entries"], msg)
                    for record_row in entries:
                        prototype = record_row["signature"].encode("ascii")
                        require(prototype in abi.with_name("m1_runtime.h").read_bytes() and
                                binding(prototype) == {k:record_row[k] for k in ("bytes","sha256")}, msg)
                    require(all(s[key] == [] for key in ("root_requests","use_once_made","use_once_consumed")), msg)
                    require(len(s["allowed_runtime_entries"]) == 13 and "m1_call" in s["allowed_runtime_entries"], msg)
                    require(s["observer_origins"] == record(bundle / "labels.json")["origins"], msg)
                    rows = s["guarded_origins"]
                    require([r["origin"] for r in rows] == list(range(len(forms[case]["origins"]))), msg)
                    for row in rows:
                        require(row["meaning_guard"] in s["meaning_guards"] and
                                row["meaning_guard"] in s["artefact_entries"] and
                                row["runtime_category"] in s["runtime_categories"], msg)
                results.append({"test":name,"verdict":observed,"receipt":binding(receipt.read_bytes())})
                print(name, observed)
    finally:
        (out / "tests.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    require(len(results) == len(tests) and len(results)>0, "incomplete selection")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("exe", "expect", "interfaces", "runtime", "out"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--lowerer", type=Path, required=True, help="check the five indexed forms and two indexed twins")
    run(parser.parse_args())
