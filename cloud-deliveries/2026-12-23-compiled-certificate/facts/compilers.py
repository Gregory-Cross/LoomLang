"""The unplanted text under other optimizations and another compiler: 40 + 60 documents, both observers. python3 -B compilers.py LABEL COMPILER FLAG.."""
import sys, collections
import docs, rig
name, cc, *more = sys.argv[1:]
rig.CC[:] = [cc, *[f for f in rig.CC[1:] if not f.startswith("-O")], *more]
def one(d): return rig.compare(d, modes=(name_mode,))[0]
if __name__ == "__main__":
    with rig.pool(2) as ex:
        for name_mode in ("production", "development"):
            got = list(ex.map(rig.compare, docs.contributor() + docs.drawn(), [(name_mode,)] * 100, chunksize=5))
            bad = [g[0] for g in got if g[0]]
            print(name, name_mode, "documents with a difference:", len(bad), str(bad[:1])[:200], flush=True)
