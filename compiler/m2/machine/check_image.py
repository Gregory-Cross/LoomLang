"""G2 static comparison entry point. Independent selection is external."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
READER = HERE / "reader"
sys.path[:0] = [str(READER), str(HERE), str(HERE.parents[1] / "m1/machine")]
import production_assembly
if Path(production_assembly.__file__).resolve() != READER / "production_assembly.py":
    raise ImportError("G2 requires its M2 production assembly reader")
from image import GateError, require
from machine import read_plan, decode, write_record
from production_profile import edition


# M2, A-1a F3. production.py requires every function to be planned as code
# and every key to be a label. The keys must equal the named labels exactly.
def planned_labels(plan, record):
    owned = record.get("owned_assembly")
    require(isinstance(owned, dict) and owned, "owned assembly label inventory")
    for owner, unit in owned.items():
        planned = plan["objects"][owner]["symbols"]
        for name, rva in unit["named_labels"].items():
            if name not in unit["functions"]:
                require(name in planned, "unplanned owned data label", unit=owner, symbol=name, rva=rva)
        for name in planned:
            require(name in unit["named_labels"], "planned compiler-local label", unit=owner, symbol=name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("plan_sha256")
    parser.add_argument("new_workdir", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    try:
        plan = read_plan(args.plan, args.plan_sha256)
        manifest = edition(plan)
        result = decode(plan, args.new_workdir.resolve())
        planned_labels(plan, result)
        result["source_set"] = manifest
    except GateError as error:
        result = error.record
    except Exception as error:
        result = {"status": "INCOMPLETE", "check": str(error)}
    result["plan_sha256"] = args.plan_sha256
    write_record(args.receipt, result)
    return 0 if result["status"] == "MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
