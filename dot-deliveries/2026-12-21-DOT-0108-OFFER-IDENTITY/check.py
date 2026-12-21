"""Read-only functional check of the finite 0108 hand-authored oracle.

The observed side is a standalone author model, not the Loom implementation.
Only package fixtures and expected tapes are read, never paths in start data.
The edition pin has a separate raw-public-input verification.
"""
import hashlib
import json
import re
import resource
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
FROZEN_COMMIT = "928720a550f0a51cc93b88a417163b16562f5a94"
VERIFIED_PIN = "5b8894baa252169b53590f420b4e339d1ddfba96bb7870c6ae7f578bcbfc184b"
MAX_FIXTURE = 8192
MAX_MANIFEST = 65536
M2_CAP = 8_000_000
GIB = 1024 ** 3


class Refusal(Exception):
    def __init__(self, line, label):
        self.first_guard = {"line": line, "label": label}
        super().__init__(label)


class Mismatch(Exception):
    def __init__(self, field, detail):
        self.field = field
        super().__init__(f"{field}: {detail}")


@dataclass(frozen=True)
class Prepared:
    subject: bytes
    offer: bytes
    metadata: dict


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def no_duplicates(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise Refusal(67, "duplicate key")
        result[name] = value
    return result


def ordered_json(value):
    """Write structural tokens explicitly; only scalar escaping uses json."""
    if isinstance(value, dict):
        return "{" + ",".join(ordered_json(k) + ":" + ordered_json(value[k])
                              for k in sorted(value)) + "}"
    if isinstance(value, list):
        return "[" + ",".join(map(ordered_json, value)) + "]"
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def wire(value):
    return (ordered_json(value) + "\n").encode("utf-8")


def modeled_prepare(raw, observer, mixed):
    if len(raw) > M2_CAP:
        raise Refusal(71, "CAPPED frame")
    start_doc = json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates)
    pool_values = tuple(start_doc["pool"].values())
    if len(set(pool_values)) < len(pool_values):
        raise Refusal(82, "two pool references hold one natural")
    if observer not in {"ordinary", "linked-exact"}:
        raise Refusal(83, "observer")
    if any(k in start_doc for k in ("format", "subject", "observer")):
        raise Refusal(84, "reserved")

    subject = wire(start_doc["program"])
    # The pinned raw edition is verified outside this model before use.
    profile = start_doc["context"]["descriptors"]["profile"]
    start_name = start_doc["start"]
    base_key = start_doc["batch"] + "/" + start_name
    require_edition_key = (mixed or start_name in {"MIX3", "MIX4", "MR-example"})
    if require_edition_key and profile in {"b13-pair", "a1-add-pair"}:
        if start_doc.get("fixture_key") != base_key + "@" + VERIFIED_PIN:
            raise Refusal(89, "mixed key")
    if start_doc["declarations"] != [] and start_doc["declarations"] != {}:
        raise Refusal(90, "declarations")

    envelope = {key: value for key, value in start_doc.items() if key != "program"}
    envelope["declarations"] = {}
    envelope["format"] = "M2-offer-1"
    envelope["observer"] = observer
    envelope["subject"] = sha(subject)
    offer = wire(envelope)
    if len(offer) > M2_CAP:
        raise Refusal(93, "CAPPED offer")
    key = start_doc.get("fixture_key", base_key)
    if "reading" in start_doc:
        key += "/" + start_doc["reading"]
    return Prepared(subject, offer,
                    {"source": sha(raw), "subject": sha(subject), "offer": sha(offer),
                     "observer": observer, "descriptor": VERIFIED_PIN,
                     "profile": profile, "key": key})


def read_bounded(path, cap):
    if path.is_symlink() or not path.is_file():
        raise SystemExit(f"NOT RUN: missing or non-regular package data {path.name}")
    with path.open("rb") as stream:
        raw = stream.read(cap + 1)
    if len(raw) > cap:
        raise SystemExit(f"CAPPED: {path.name} exceeds {cap} bytes")
    return raw


def read_artifact(group, name):
    if not re.fullmatch(rf"{group}/[a-z][a-z0-9-]*\.json", name):
        raise SystemExit(f"STOP: invalid package name {name!r}")
    if (ROOT / group).is_symlink():
        raise SystemExit("STOP: linked package subdirectory")
    return read_bounded(ROOT / name, MAX_FIXTURE)


def read_binding(kind, raw, binding):
    if len(raw) != binding["bytes"] or sha(raw) != binding["sha256"]:
        raise Mismatch(kind, "length or digested bytes disagree with sealed binding")


def compare(case, raw, result, tapes):
    """Compare each lane directly; never send metadata back through the model."""
    read_binding("source", raw, case["source"])
    expected = case["expect"]
    if isinstance(result, Refusal):
        if expected.get("first_guard") != result.first_guard:
            raise Mismatch("first_guard", f"expected {expected!r}; got {result.first_guard!r}")
        return
    if expected["status"] != "ACCEPT_PREPARE_ONLY":
        raise Mismatch("first_guard", f"wanted refusal {expected['first_guard']!r}; returned")
    for name in ("subject", "offer"):
        got = getattr(result, name)
        if got != tapes[name]:
            raise Mismatch(name, "returned bytes differ from exact expected tape")
        read_binding(name, got, expected[name])
    if result.metadata != expected["metadata"]:
        fields = sorted(k for k in (set(result.metadata) | set(expected["metadata"]))
                        if result.metadata.get(k) != expected["metadata"].get(k))
        raise Mismatch("metadata", f"field mismatch: {fields!r}")


def check_pairs(predictions, prepared, sources):
    for pair in predictions:
        left, right = pair["left"], pair["right"]
        a, b = prepared[left], prepared[right]
        different_bytes = set()
        if sources[left] != sources[right]:
            different_bytes.add("source")
        for axis in ("subject", "offer"):
            if getattr(a, axis) != getattr(b, axis):
                different_bytes.add(axis)
        different_metadata = {key for key in a.metadata
                              if a.metadata[key] != b.metadata[key]}
        if different_bytes != set(pair["changed_bytes"]):
            raise Mismatch("pair-bytes", f"{left} vs {right}: {sorted(different_bytes)}")
        if different_metadata != set(pair["changed_metadata_fields"]):
            raise Mismatch("pair-metadata", f"{left} vs {right}: {sorted(different_metadata)}")
        print(f"PASS pair {left} -> {right}: bytes={','.join(sorted(different_bytes)) or '-'} "
              f"metadata={','.join(sorted(different_metadata)) or '-'}")


def sensitivity(baseline_case, source, good, tapes, other_source, other_subject, other_offer):
    changed_metadata = dict(good.metadata, key="B13/AG01")
    substitutions = [
        ("source", other_source, good),
        ("subject", source, Prepared(other_subject, good.offer, good.metadata)),
        ("offer", source, Prepared(good.subject, other_offer, good.metadata)),
        ("metadata", source, Prepared(good.subject, good.offer, changed_metadata)),
    ]
    for expected_field, raw, result in substitutions:
        try:
            compare(baseline_case, raw, result, tapes)
        except Mismatch as exc:
            if exc.field != expected_field:
                raise
            print(f"PASS comparator-only plant {expected_field}: {exc}")
        else:
            raise Mismatch(expected_field, "comparator-only plant accepted")


def main():
    cap = resource.getrlimit(resource.RLIMIT_AS)
    if any(x < 0 or x > GIB for x in cap):
        raise SystemExit("STOP: run with ulimit -v 1048576")
    manifest = json.loads(read_bounded(ROOT / "BINDINGS.json", MAX_MANIFEST),
                          object_pairs_hook=no_duplicates)
    if (manifest["public_commit"], manifest["edition_pin"], manifest["fixture_byte_cap"],
        manifest["schema"]) != (FROZEN_COMMIT, VERIFIED_PIN, MAX_FIXTURE,
                                "dot-0108-prepare-oracle-v1"):
        raise SystemExit("STOP: manifest header changed")
    cases, pairs = manifest["cases"], manifest["pairs"]
    if len(cases) > 36 or len(pairs) > 36:
        raise SystemExit("CAPPED: more than 36 cases or pair checks")
    if len(cases) < 16 or len({c["id"] for c in cases}) != len(cases):
        raise SystemExit("STOP: too few cases or duplicated case IDs")
    prepared, sources, tapes_by_case = {}, {}, {}
    refusals = 0
    print(f"limits: RLIMIT_AS={cap}, files={MAX_FIXTURE} bytes per fixture/tape, "
          f"manifest={MAX_MANIFEST}, 36 cases, 36 predicted pairs, serial")
    for case in cases:
        label = case["id"]
        raw = read_artifact("fixtures", case["source"]["file"])
        read_binding("source", raw, case["source"])
        expected = case["expect"]
        tapes = {}
        if expected["status"] == "ACCEPT_PREPARE_ONLY":
            for axis in ("subject", "offer"):
                expected_axis = expected[axis]
                tapes[axis] = read_artifact("expected", expected_axis["file"])
                read_binding(axis, tapes[axis], expected_axis)
        elif expected["status"] != "REFUSE_PREPARE":
            raise SystemExit("STOP: unrecognized case disposition")
        try:
            result = modeled_prepare(raw, case["observer"], case["mixed"])
        except Refusal as refused:
            result = refused
        compare(case, raw, result, tapes)
        if isinstance(result, Prepared):
            sources[label], prepared[label], tapes_by_case[label] = raw, result, tapes
            print(f"PASS {label}: ACCEPT_PREPARE_ONLY "
                  f"{len(raw)}/{len(result.subject)}/{len(result.offer)} bytes "
                  f"observer={result.metadata['observer']} key={result.metadata['key']}")
        else:
            refusals += 1
            guard = result.first_guard
            print(f"PASS {label}: REFUSE_PREPARE {len(raw)} raw bytes; "
                  f"line {guard['line']} {guard['label']}")
    check_pairs(pairs, prepared, sources)
    by_case = {case["id"]: case for case in cases}
    sensitivity(by_case["base"], sources["base"], prepared["base"], tapes_by_case["base"],
                sources["whitespace"], prepared["swap"].subject, prepared["linked"].offer)
    print(f"PASS {len(cases)}/{len(cases)} cases: {len(prepared)} prepare-only accepts and "
          f"{refusals} predicted refusals; {len(pairs)}/{len(pairs)} pairs; 4/4 comparator plants")
    print("max bytes: raw=" + str(max(c["source"]["bytes"] for c in cases))
          + " subject=" + str(max(len(v.subject) for v in prepared.values()))
          + " offer=" + str(max(len(v.offer) for v in prepared.values())))


if __name__ == "__main__":
    main()
