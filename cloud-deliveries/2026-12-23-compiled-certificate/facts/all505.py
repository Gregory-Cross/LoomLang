import sys, docs, rig
if __name__ == "__main__":
    rows = docs.contributor(True)[int(sys.argv[1]):int(sys.argv[2])]
    with rig.pool(2) as ex:
        got = list(ex.map(rig.compare, rows, [("production",)] * len(rows), chunksize=8))
    print(sys.argv[1:], len(rows), "documents, with a difference:", sum(bool(g[0]) for g in got))
