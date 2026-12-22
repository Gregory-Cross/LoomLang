"""F02/F03 full logical-load separations, not production placement tests."""
import argparse
import json
from pathlib import Path

from faults import Mutant
from recipes import Recipe
from store_model import FullContentOracle, Machine, BadStore, semantic
from table_audit import ROUTES, SIZES, diff, seedlimit


def controls():
    rows = []
    for initial in SIZES:
        for route in ROUTES:
            settings = (initial, "1", route)
            capacity, _, _, _ = seedlimit(initial, "1")
            fillers = capacity - 4
            r = Recipe()
            r.fill(fillers)
            r.record("tuple", "lookup-e", ())
            r.record("case", "lookup-none", ("@empty-tuple",), "option", 0)
            r.record("add", "lookup-z", ("z", "z"))
            r.record("add", "lookup-o", ("z", "o"))
            for i in range(fillers):
                r.record("tuple", "lookup-"+str(i), r.flags(i))
                r.release("lookup-"+str(i))
            for fault in ("F03", "F02"):
                # At full load first reread every resident. If all homes
                # are distinct, the extra new key's home is still occupied.
                if fault == "F02":
                    r.record("tuple", "new-beyond-full", r.flags(fillers))
                inp = {"seed": r.seed, "lifetime": r.lifetime, "ops": r.ops}
                baseline = Machine(settings).execute(inp)
                oracle = Machine(settings, index=FullContentOracle).execute(inp)
                assert semantic(baseline) == semantic(oracle)
                assert baseline["metrics"]["final_capacity"] == capacity * (2 if fault == "F02" else 1)
                assert baseline["metrics"]["post_seed_growths"] == (1 if fault == "F02" else 0)
                assert baseline["formed_misses"] == fillers + (1 if fault == "F02" else 0)
                try:
                    actual = Mutant(settings, lifetime=r.lifetime, fault=fault).execute(inp)
                    diagnostic = diff(baseline, actual)
                except BadStore as e:
                    diagnostic = {"toy_failure": str(e)}
                assert diagnostic, (fault, settings)
                rows.append({"fault":fault, "initial":initial, "threshold":"1", "route":route,
                             "actual_seed_capacity":capacity, "fill_distinct":fillers,
                             "reread_count":capacity, "first_difference":diagnostic,
                             "extra_miss_after_rereads":fault=="F02",
                             "paid_steps":baseline["paid_steps"], "paid":baseline["paid"],
                             "max_open_definition_frames":1})
    return {"status":"toy-only portable full-load proof control", "rows":rows}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    path = Path(__file__).with_name("PLACEMENT-CONTROLS.json")
    result = controls()
    b = (json.dumps(result,separators=(",",":"),sort_keys=True)+"\n").encode()
    if args.check:
        assert path.read_bytes() == b, path.name
    else:
        path.write_bytes(b)
    print(f"{len(result['rows'])}/32 full-load controls distinguish F02/F03")


if __name__ == "__main__":
    main()
