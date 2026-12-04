"""Materialize typed inputs for the isolated C runtime tests, outside the source tree."""
import hashlib
import json
import sys
from pathlib import Path


def read_json(path):
    return json.loads(path.read_bytes())


def q(value):
    return "NULL" if value is None else json.dumps(str(value), ensure_ascii=True)


def array(rows):
    return "{\n    " + ",\n    ".join(rows) + "\n}"


def checked(packet, binding):
    rel = Path(binding["path"])
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError("invalid packet path")
    content = (packet / rel).read_bytes()
    if len(content) != binding["bytes"] or hashlib.sha256(content).hexdigest() != binding["sha256"]:
        raise ValueError(f"changed input {rel}")
    return json.loads(content)


def image(packet, name, output):
    directory = packet / "piece-0" / "subjects" / name
    labels = read_json(directory / "labels.json")
    resolved = read_json(directory / "read.json")
    subject = read_json(directory / "subject.json")
    subject_hash = hashlib.sha256((directory / "subject.json").read_bytes()).hexdigest()
    if subject_hash != labels["subject"] or subject_hash != resolved["subject"]:
        raise ValueError(f"wrong subject {name}")
    defs = []
    for d in labels["definitions"]:
        params = ",".join(map(q, d["parameters"]))
        defs.append("{" + f"{q(d['label'])},{len(d['parameters'])},{{{params}}}" + "}")
    output.append(f"static const m1_definition defs_{name}[] = {array(defs)};")
    index = {(d, site): i for i, d, site, _, _ in labels["origins"]}
    sites = []
    for i, d, site, occurrence, label in labels["origins"]:
        if i != len(sites):
            raise ValueError("unordered origins")
        node = ["entry"] if site is None else resolved["definitions"][d]["sites"][site]
        op = node[0]
        operand = node[-1] if op in ("literal", "local") else node[1] if op == "call" else 0
        children = [index[d, child] for child in node[2]] if op == "call" else [0, 0]
        sites.append("{" + f"M1_{op.upper()},{d},{q(occurrence)},{q(label)},{operand},"
                     + "{" + ",".join(map(str, children)) + "}}")
    output.append(f"static const m1_origin origins_{name}[] = {array(sites)};")
    constants = ["{" + q(k) + "," + q(subject["literals"][k]) + "}" for k in labels["constants"]]
    if constants:
        output.append(f"static const m1_natural_entry constants_{name}[] = {array(constants)};")
    constant_ptr = f"constants_{name}" if constants else "NULL"
    output.append(f"static const m1_image image_{name} = " + "{"
                  + f"{q(subject_hash)},{q(subject['profile'])},0,defs_{name},{len(defs)},"
                  + f"origins_{name},{len(sites)},{constant_ptr},{len(constants)}" + "};")
    return subject_hash


def make(packet, destination):
    roster = read_json(packet / "piece-0" / "PURCHASES.json")
    rows = roster["acceptance"] + roster["separate_controls"]
    if len(rows) != 57 or len({r["label"] for r in rows}) != len(rows):
        raise ValueError("expected the 56 acceptance keys and separate sample control")
    output = ["/* Generated test data. This file is excluded from runtime builds. */"]
    images = {image(packet, n, output): n for n in ("P1", "P2", "P4", "P01", "P02")}
    cases = []
    wanted = {"ALIAS": "B3/M1ALIAS/linked-exact", "EARLY": "B3/M1EARLY7/linked-exact",
              "LOCAL": "B2/T03/ordinary", "LITERAL": "B2/T11/ordinary"}
    for i, row in enumerate(rows):
        d = checked(packet, row["original_document"])
        checked(packet, row["subject"])
        subject = row["subject"]["sha256"]
        name = images[subject]
        context = d["context"]
        pool = ["{" + q(k) + "," + q(v) + "}" for k, v in d["pool"].items()]
        ads = ["{" + q(k) + "," + q(v) + "}" for k, v in d["admissions"].items()]
        if pool:
            output.append(f"static const m1_natural_entry pool_{i}[] = {array(pool)};")
        if ads:
            output.append(f"static const m1_admission ads_{i}[] = {array(ads)};")
        fields = [subject, d["batch"], d["start"], row["observer"],
                  context["admission"], context["admission_map"], context["build"],
                  context["descriptors"]["canonical"], context["descriptors"]["hash"],
                  context["descriptors"]["profile"], context["export"], context["program"],
                  context["schedule"], context["scope"], d["offered"][0], *d["selection"],
                  d["grant"].get("W"), d["grant"].get("C")]
        meta = ",".join(map(q, fields))
        tail = [f"pool_{i}" if pool else "NULL", str(len(pool)), f"ads_{i}" if ads else "NULL", str(len(ads))]
        cases.append("{" + f"&image_{name},TEST_{name}," + "{" + meta + "," + ",".join(tail) + "}}")
        for tag, label in wanted.items():
            if row["label"] == label:
                output.append(f"#define CASE_{tag} {i}")
    output.append("static const test_case cases[] = " + array(cases) + ";")
    with destination.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(output) + "\n")


if __name__ == "__main__":
    make(Path(sys.argv[1]), Path(sys.argv[2]))
