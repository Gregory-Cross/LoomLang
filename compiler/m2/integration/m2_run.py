"""Check the original M1 subject before the approved same-child launcher transforms its offer."""
import argparse
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
import sys

M2 = Path(__file__).resolve().parents[1]
M1 = M2.parent / "m1"
sys.path[:0] = [str(M2 / "machine"), str(M1 / "machine"), str(M1 / "integration")]
from image import MAX_STATES, GateError, agree, blob, bound, checked_file, digest, read_json, require
from reference_input import Natural, Reader, Refusal, encode
from machine import read_plan, write_record
from wire import binding


def canonical_subject(document):
    """Recover S from the original graph, profile and only the referenced pool entries."""
    program = document["program"]
    pool = document["pool"]
    require(isinstance(pool, dict), "literal pool is an object")
    literals = {}
    for definition in program["definitions"].values():
        for site in definition["sites"].values():
            require(isinstance(site, list) and site, "source site is a nonempty operation")
            if site[0] == "literal":
                require(len(site) == 2 and isinstance(site[1], str), "literal operand")
                key = site[1]
                require(key in pool and isinstance(pool[key], Natural),
                        "source literal missing or not a natural", literal=key)
                literals[key] = pool[key]
    value = {"version": "M1-subject-1", "profile": document["context"]["descriptors"]["profile"],
             "program": program, "literals": literals}
    return encode(value, sorted_keys=True)


def node_slots(limit):
    """Reader requests one slot per recognized node, before examining its children."""
    yield from range(limit)
    raise GateError("CAPPED", "JSON nodes", index=limit, actual=limit + 1, limit=limit)


def read_document(raw):
    bound(len(raw), 8_000_000, "document bytes")
    reader = Reader(raw, node_budget=node_slots(MAX_STATES))
    try:
        value = reader.document()
    except Refusal as error:
        raise GateError("INCOMPLETE", "original interchange grammar", reason=error.reason,
                        offset=error.offset, path=error.path) from error
    require(isinstance(value, dict), "top-level input object")
    return value


def prepare_offer(original, expected, observer):
    require(observer in {"ordinary", "linked-exact"}, "unknown observer")
    document = read_document(original)
    for reserved in ("format", "subject", "observer"):
        require(reserved not in document, "reserved original input field", field=reserved)
    actual = canonical_subject(document)
    if actual != expected:
        raise GateError("MISMATCH", "original canonical subject bytes", expected=binding(expected),
                        observed=binding(actual))
    # The independently selected subject has its own document and node budgets.
    read_document(expected)
    subject = binding(actual)
    wire = {k: v for k, v in document.items() if k != "program"}
    wire.update(format="M1-offer-1", subject=subject["sha256"], observer=observer)
    data = encode(wire) + b"\n"
    bound(len(data), 8_000_000, "native stdin")
    return data, {"original_document": binding(original), "subject": subject,
                  "observer": observer, "child_stdin": binding(data)}


def production_launcher(original, expected, observer):
    prepared = prepare_offer(original, expected, observer)
    # R6 imports its offer builder into module scope. Give this invocation its
    # own instance so fixture callers and concurrent runs retain their bindings.
    source = Path(__file__).resolve().parents[1] / "machine" / "launcher.py"
    spec = spec_from_file_location("_m1_production_launcher", source)
    launcher = module_from_spec(spec)
    spec.loader.exec_module(launcher)

    def selected_offer(raw, selected, mode):
        require(raw == original and selected == expected and mode == observer,
                "prepared offer matches the original, selected subject and observer")
        return prepared

    launcher.m1_offer = selected_offer
    return launcher, prepared[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("build", "plan", "comparison", "offer", "new-cwd", "receipt"):
        p.add_argument("--"+k, required=True, type=Path)
    p.add_argument("--plan-sha256", required=True)
    p.add_argument("--comparison-sha256", required=True)
    p.add_argument("--observer", required=True, choices=("ordinary", "linked-exact"))
    p.add_argument("--control", choices=("1", "2", "3", "4a", "5", "6", "7", "12b", "13", "14",
                                               "15a", "15b", "15c", "16a", "17", "19b", "20", "21",
                                               "22b", "27", "28", "29a", "30", "CP2"))
    args = p.parse_args()
    before = {}
    try:
        plan = read_plan(args.plan, args.plan_sha256)
        require(plan["input_transport"] == ("M2-offer-1" if "a1" in plan else "M1-offer-1"), "production wire selection")
        require(args.build.resolve(strict=True) == Path(plan["build"]["path"]).resolve(strict=True),
                "independently selected build receipt path")
        checked_file(plan["build"])
        static_bytes = blob(args.comparison, 8_000_000)
        agree(digest(static_bytes), args.comparison_sha256, "approved comparison SHA-256")
        static = read_json(static_bytes)
        agree(static["plan_sha256"], args.plan_sha256, "comparison and plan binding")
        original = blob(args.offer, 8_000_000)
        expected = checked_file(plan["subject"])
        if "a1" in plan:
            import launcher
            require(args.control is None, "A1 control comes from the bound manifest")
            args.control = plan["a1"]["plant"]
            before = {"original_document": binding(original), "derived_subject": binding(expected)}
        else:
            launcher, offer = production_launcher(original, expected, args.observer)
            before = {"original_document": offer["original_document"], "derived_subject": offer["subject"]}
        result = launcher.run(plan, static, original, args.observer, args.new_cwd.resolve(), control=args.control)
    except GateError as err:
        result = {**err.record, "input_released": False}
    except (OSError, KeyError, AttributeError, TypeError, ValueError, RecursionError) as err:
        result = {"status": "INCOMPLETE", "check": str(err), "input_released": False}
    result.update(pre_entry=before, plan_sha256=args.plan_sha256, comparison_sha256=args.comparison_sha256)
    write_record(args.receipt, result)
    return 0 if result["status"] == "ATTESTED" else 1


if __name__ == "__main__":
    sys.exit(main())
