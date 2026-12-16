"""G2 static comparison entry point. Independent selection is external."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "m1/machine")]
from image import GateError
from machine import read_plan, decode, write_record
from production_profile import edition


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
