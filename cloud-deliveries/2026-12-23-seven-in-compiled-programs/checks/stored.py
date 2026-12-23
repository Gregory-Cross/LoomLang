"""The stored starts of the third text (text/cases/starts), compiled in both modes and evaluated, both observers.
LOOM_STARTS=FOLDER python3 -B stored.py [WORD ..]   leaves out a start whose text has one of the words. Needs rig.py's three folders."""
import collections, glob, json, os, sys
import rig
T = os.environ["LOOM_STARTS"]


def one(p):
    data = rig.raw(json.load(open(p)))
    try: f,refs=rig.compare(data)
    except Exception as e: return p,[("error",repr(e)[:1500])],None
    return p,f,[refs[o][0] for o in refs]
if __name__=="__main__":
    P=[p for p in sorted(glob.glob(T+"/**/*.json",recursive=True)) if not any(w in open(p).read() for w in sys.argv[1:])]
    c=collections.Counter(); 
    with rig.pool(3) as ex:
        for p,f,x in ex.map(one,P,chunksize=4):
            c["same" if not f else f[0][1] if f[0][1]=="refused" else "DIFF"]+=1
            if f and c["DIFF"]+c["refused"]<8: print(os.path.basename(p),x,str(f)[:700])
    print(len(P),dict(c))
