"""python3 candidates.py CAMPAIGN.jsonl OUT.json COUNT    the starts that together have the rarest happenings: a greedy choice, most new ones first."""
import collections, json, sys
import gen


def marks(r):
    out = set(r["facts"]) | {f"rule {k}" for _, k, _ in r["chosen"]} | {f"tried {n}" for _, _, n in r["chosen"]}
    return out | {f"{k} x{2**i}" for k, v in r["facts"].items() for i in range(1, 8) if v >= 2**i and k != "events"} | {f"theme {r['theme']}"}


def choose(rows, count, need=4, most=130):
    rows = [r for r in rows if not r["faults"] and r["exit"] == 0 and r["facts"].get("search matched") and r["facts"]["events"] <= most]
    often = collections.Counter(m for r in rows for m in marks(r))
    met, out = collections.Counter(), []
    while rows and len(out) < count:
        best = max(rows, key=lambda r: (sum(1 / often[m] for m in marks(r) if met[m] < need), -r["bytes"]))
        rows.remove(best); out.append(best); met.update(marks(best))
    return out


if __name__ == "__main__":
    rows = [json.loads(x) for x in open(sys.argv[1])]
    got = choose(rows, int(sys.argv[3]))
    json.dump([gen.start(r["seed"]) for r in got], open(sys.argv[2], "w"), ensure_ascii=False)
    print(len(got), "starts,", collections.Counter(r["theme"] for r in got))
