"""What does the comparer say of the evaluator's own records of every stored start?   TREE=.. EV=.. python3 -B editions.py PROFILE.. """
import collections, json, sys
from concurrent.futures import ProcessPoolExecutor
import feed


def look(job):
    raw, where = job
    out = []
    for o in feed.OBSERVERS:
        code, left, err = feed.evaluated(raw, o)
        kind = json.loads(left.splitlines()[0])["kind"] if left else ""
        said = "refused by the evaluator" if code == 2 else f"evaluator exit {code}" if code else ("a report before entry: " if kind == "pre-entry" else "") + feed.compared(raw, o, left)
        out.append((said, where, o, len(raw), json.loads(raw).get("start")))
    return out


if __name__ == "__main__":
    jobs = list(feed.starts_of(feed.TREE, set(sys.argv[1:])).items())
    count, least = collections.Counter(), {}
    with ProcessPoolExecutor(4) as ex:
        for rows in ex.map(look, jobs, chunksize=8):
            for said, where, o, size, name in rows:
                count[said] += 1
                if said not in least or size < least[said][0]:
                    least[said] = size, where, name, o
    print(len(jobs), "starts,", sum(count.values()), "runs")
    for said, n in count.most_common():
        print(f"{n:6} {said}   smallest: {least[said][1:]}, {least[said][0]} bytes")
    if "ALL" in __import__("os").environ:
        with ProcessPoolExecutor(4) as ex:
            for rows in ex.map(look, jobs, chunksize=8):
                for r in rows:
                    if __import__("os").environ["ALL"] in r[0]: print("   ", r)
