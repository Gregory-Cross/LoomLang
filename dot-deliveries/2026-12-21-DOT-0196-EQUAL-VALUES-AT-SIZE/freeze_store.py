"""Before-mutation sealed reference of the synthetic table study."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

from recipes import FAMILIES, recipe
from store_model import Machine, FullContentOracle, semantic

HERE = Path(__file__).resolve().parent

def wire(x):
    return (json.dumps(x, sort_keys=True, separators=(",",":"), ensure_ascii=True)+"\n").encode()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    controls = []
    for family in FAMILIES:
        ns = (1,8,49,61,64,125) if family in ("growth","overflow","tombstone") else (1,)
        for n in ns:
            settings = (8, "1/2", "spread")
            d = recipe(family,n)
            got = Machine(settings,lifetime=d["lifetime"]).execute(d)
            expected = Machine(settings,index=FullContentOracle,lifetime=d["lifetime"]).execute(d)
            assert semantic(got)==semantic(expected), (family,n)
            count = len(got["records"])
            # Full n=1 evidence and aggregate selected larger witnesses; never bottle up all runs.
            summary = semantic(got)
            if n > 1:
                del summary["records"]
            controls.append({"family":family,"n":n,"policy":settings,"record_count":count,
                             "records_sha256":sha256(wire(got["records"])).hexdigest(),
                             "expected":summary,
                             "lookup_metrics":got["metrics"]})
    files = {
        "STORE-BASELINE.json":wire({"format":"bounded E3 paid-effect desk recipes, not native byte records",
                                    "first_size":1,"last_size":125,
                                    "caps":[1,8,16,64],"load":["1/2","3/4","1"],
                                    "toy_routes":["crowd","rear","spread","split"],"cases":controls}),
        }
    for name,data in files.items():
        f = HERE/name
        if args.check:
            assert f.read_bytes()==data
        else:
            f.write_bytes(data)
    files.update({f:(HERE/f).read_bytes() for f in ("store_model.py","recipes.py","freeze_store.py")})
    binding = "".join(f"{sha256(data).hexdigest()}  {name}\n" for name,data in sorted(files.items())).encode()
    if args.check:
        assert (HERE/"STORE-FREEZE.sha256").read_bytes()==binding
    else:
        (HERE/"STORE-FREEZE.sha256").write_bytes(binding)
    print(f"{len(controls)} independently compared toy and exact-content recipes; same logical records under declared policy.")
    print("frozen manifest SHA-256",sha256(binding).hexdigest())
if __name__ == "__main__":
    main()
