"""Verify the private print request and give the emitter the exact checked bytes."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

from m1_editions import EDITIONS

STAGES = ["Read", "Mean", "Manifest.bound", "Represent.closure", "Represent.bound"]
ARTIFACTS = ("subject.json", "rendering.txt", "labels.json", "read.json", "constants.json",
             "Mean.json", "Mm.json", "Ma.json", "bound.json", "representation.json")
CASES = ("P1", "P2", "P4", "P01", "P02")


class Refusal(Exception):
    def __init__(self, role, expected, observed, **coordinates):
        self.detail = dict(role=role, expected=expected, observed=observed, **coordinates)
        super().__init__(role)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def identity(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def at(path, data):
    return {"path": path, **identity(data)}


def require(role, expected, observed, **coordinates):
    if canonical(expected) != canonical(observed):
        raise Refusal(role, expected, observed, **coordinates)


def read_bound(path, role, binding):
    expected = {key: binding[key] for key in ("bytes", "sha256")}
    try:
        with path.open("rb") as handle:
            # One open file supplies the observed extent, digest and retained bytes.
            extent = handle.seek(0, 2)
            handle.seek(0)
            if extent != expected["bytes"]:
                actual = {"bytes": extent, "sha256": hashlib.file_digest(handle, "sha256").hexdigest()}
                raise Refusal(role, expected, actual, file=str(path))
            data = handle.read(expected["bytes"])
            if handle.read(1):
                raise Refusal(role, expected, "extent changed during read", file=str(path))
    except OSError as error:
        raise Refusal(role, expected, {"file": str(path), "error": str(error)}) from error
    require(role, expected, identity(data), file=str(path))
    return data


class Edition:
    def __init__(self, role, root):
        self.role = role
        self.root = root
        size, digest = EDITIONS[role]
        self.identity = {"bytes": size, "sha256": digest}
        seal = json.loads(read_bound(root / "OUTPUT_BINDINGS.json", role + ".edition", self.identity))
        self.members = {entry["path"]: entry for entry in seal["members"]}
        require(role + ".unique-members", len(seal["members"]), len(self.members))

    def read(self, member, role=None, supplied=None):
        if member not in self.members:
            raise Refusal(self.role + ".member", member, "absent from selected seal")
        return read_bound(self.root / member if supplied is None else supplied,
                          role or self.role + "." + member, self.members[member])


@dataclass
class Checked:
    case: str
    form: dict
    labels: dict
    profile: str
    header: bytes
    rows: list
    checker_receipt: dict
    editions: dict
    inputs: dict
    runtime_members: dict


def prototype(header, name, index):
    # The anchored header has direct C declarations, including a multiline m1_call.
    pattern = rb"^(?:m1_status |void |const char \*)" + re.escape(name.encode("ascii")) + rb"\([^;{}]*\);"
    matches = list(re.finditer(pattern, header, re.MULTILINE))
    require("runtime.prototype.count", 1, len(matches), entry=index, symbol=name)
    body = matches[0].group()
    return {"name": name, "signature": body.decode("ascii"), **identity(body)}


def load_request(case, roots, receipt_path, runtime_directory):
    if case not in CASES:
        raise Refusal("case", list(CASES), case)
    editions = {role: Edition(role, roots[role]) for role in EDITIONS}
    checker = editions["checker"]
    member = "evidence/public/lowered-" + case + "/result.json"
    receipt_bytes = checker.read(member, "checker.receipt", receipt_path)
    result = json.loads(receipt_bytes)
    for key, value in {"format": "M1-form-check-receipt-1", "case": case, "status": "STRUCTURAL-CLEARANCE",
                       "W": "PASS", "G1": "PASS", "G2": "PASS", "G": "PASS", "C": "CLEARED FOR PRINTING",
                       "c_emitted": False, "piece1_checks": STAGES}.items():
        require("checker." + key, value, result[key])

    spec, upstream, lowerer, runtime = (editions[k] for k in ("spec", "piece1", "lowerer", "runtime"))
    expect = spec.read("piece-0/EXPECTED.json")
    case_index = spec.read("piece-0/SUBJECTS.json")
    require("expectation.subject_index", at("piece-0/SUBJECTS.json", case_index), json.loads(expect)["subject_index"])
    selected = json.loads(case_index)[case]
    index = upstream.read("interfaces/INDEX.json")
    registry = json.loads(index)["cases"][case]
    base = "interfaces/" + case + "/"
    first = upstream.read(base + "receipt.json")
    interface = upstream.read(base + "interface.json")
    upstream_receipt, hand = json.loads(first), json.loads(interface)
    require("piece1.index.receipt", at(base + "receipt.json", first), registry["receipt"])
    require("piece1.index.interface", at(base + "interface.json", interface), registry["interface"])
    require("piece1.receipt.interface", at("interface.json", interface), upstream_receipt["interface"])
    for key, want in {"edition":"M1-R1","case":case,"mode":"production","status":"READY-FOR-PIECE-2",
                      "checks":STAGES,"previous_success":"Represent.bound","c_emitted":False}.items():
        require("piece1.receipt."+key, want, upstream_receipt[key])
    require("piece1.completed_checks", STAGES, hand["completed_checks"])
    require("piece1.selected_case", selected, hand["expected_case"])
    require("piece1.artifacts", sorted(ARTIFACTS), sorted(hand["artifacts"]))
    products = {name: upstream.read(base + name) for name in ARTIFACTS}
    require("piece1.index.artifacts", [at(base+n, products[n]) for n in sorted(ARTIFACTS)], registry["artifacts"])
    for name, body in products.items():
        require("piece1.artifact", at(name, body), hand["artifacts"][name], member=name)
    subject = identity(products["subject.json"])["sha256"]
    require("piece1.subject", [subject]*3, [registry["subject"], upstream_receipt["subject"], hand["subject"]])
    for role, name in (("subject","subject.json"), ("post_read","read.json"), ("labels","labels.json"), ("rendering","rendering.txt")):
        fixture = spec.read(selected[role]["path"])
        require("case."+role, at(selected[role]["path"], fixture), selected[role])
        if fixture != products[name]:
            raise Refusal("case."+role, identity(fixture), identity(products[name]), member=name)

    exported = json.loads(lowerer.read("forms/INDEX.json"))
    selected_rows = [r for r in exported["cases"] if r["case"] == case]
    require("lowerer.case.count", 1, len(selected_rows))
    lower_index = selected_rows[0]
    prefix = "forms/" + case + "/"
    files = {}
    for role in ("form", "declarations", "receipt"):
        name = role + ".json"
        files[role] = lowerer.read(prefix + name)
        require("lowerer.index."+role, at(prefix + name, files[role]), lower_index[role])
    form, declarations, produced = (json.loads(files[n]) for n in ("form","declarations","receipt"))
    for key, value in {"format":"M1-lowering-receipt-1","status":"READY-FOR-W-G","edition":"M1-R1",
                       "case":case,"subject":subject,"checker":{k:"NOT_RUN" for k in ("W","G1","G2")},
                       "c_emitted":False,"previous_checks":STAGES,"expected_case":selected,
                       "piece_1_index":identity(index),"piece_1_interface":registry["interface"],
                       "piece_1_receipt":registry["receipt"],"piece_1_artifacts":hand["artifacts"],
                       "form":at("form.json", files["form"]),"declarations":at("declarations.json",files["declarations"])}.items():
        require("lowerer.receipt."+key, value, produced[key])
    require("lowerer.form.subject", subject, form["subject"])
    labels = json.loads(products["labels.json"])
    for key, value in {"form":produced["form"],"subject":subject,"expected_case":selected,"profile":hand["profile"],
                       "occurrence_labels":labels,"piece_1_artifacts":hand["artifacts"]}.items():
        require("lowerer.declarations."+key,value,declarations[key])

    patch = runtime.read("CODE.patch")
    interface_rt = runtime.read("INTERFACE.md")
    require("runtime.interface", at("compiler/m1/runtime/INTERFACE.md",interface_rt),declarations["runtime_interface"])
    header_binding = declarations["runtime_header"]
    require("runtime.header.path", "compiler/m1/runtime/m1_runtime.h", header_binding["path"])
    header = read_bound(runtime_directory/"m1_runtime.h","runtime.header",header_binding)
    installed_interface = read_bound(runtime_directory/"INTERFACE.md","runtime.installed-interface",identity(interface_rt))
    if installed_interface != interface_rt:
        raise Refusal("runtime.installed-interface", identity(interface_rt), identity(installed_interface))
    manifest = json.loads(runtime.read("PREIMAGES.json"))
    runtime_members = {r["path"]:r["postimage"] for r in manifest["files"]}
    require("runtime.patch.header", identity(header), runtime_members[header_binding["path"]])
    require("runtime.patch.interface", identity(interface_rt), runtime_members[declarations["runtime_interface"]["path"]])

    joined = {name:identity(data) for name,data in products.items()}
    joined.update(case_index=identity(case_index), expectation=identity(expect)["sha256"],
                  form=identity(files["form"]), interface=identity(interface),
                  lowering_declarations=identity(files["declarations"]),lowering_receipt=identity(files["receipt"]),
                  piece_1_index=identity(index),receipt=identity(first),required_runtime_patch=identity(patch)["sha256"],
                  runtime=identity(interface_rt),runtime_header=identity(header),subject=selected["subject"])
    require("checker.input.roles", sorted(joined), sorted(result["inputs"]))
    for role, value in joined.items():
        require("checker.input."+role, value, result["inputs"][role])
    scope = result["scope"]
    require("checker.observer_origins", labels["origins"], scope["observer_origins"])
    require("checker.observer_definitions", labels["definitions"], scope["observer_definitions"])
    declared = declarations["runtime_entries"]
    require("runtime.unique-names", len(declared), len(set(declared)))
    require("checker.declared-names", declared, [row["name"] for row in scope["declared_runtime_entries"]])
    rows = []
    for i,name in enumerate(declared):
        row = prototype(header, name, i)
        require("checker.prototype", row, scope["declared_runtime_entries"][i], entry=i, symbol=name)
        rows.append(row)
    return Checked(case, form, labels, hand["profile"], header, rows, at(member,receipt_bytes),
                   {role:edition.identity for role,edition in editions.items()},joined,runtime_members)
