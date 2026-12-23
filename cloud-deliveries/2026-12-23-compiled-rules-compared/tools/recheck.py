"""LOOM_M2=<repaired copy> python3 recheck.py CAMPAIGN.jsonl    the programs with a difference once more, against that copy."""
import json, sys
import rig, gen


def one(seed):
    return seed, rig.compare(rig.raw(gen.start(seed)))[0]


if __name__ == "__main__":
    seeds = [r["seed"] for r in map(json.loads, open(sys.argv[1])) if r["faults"]]
    with rig.pool(2) as p:
        left = [x for x in p.map(one, seeds) if x[1]]
    print(len(seeds), "programs that differed,", len(left), "still differ", left[:10])
