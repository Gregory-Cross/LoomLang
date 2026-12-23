"""Patch 5 of depth-review on a real stop: the image's stack stop, held against the evaluator's paid row, with the image's own limit and with 64."""
import sys,os,json,functools
sys.path.insert(0,os.environ["BOTH"]); import both
sys.path[:0]=[str(both.TREE/"compiler/m2/development"),str(both.TREE/"compiler/m2")]
import stream_compare as S,a1_compare,a1_bundle,a1_emit
for n,v in dict(stop_record=a1_compare.stop_record,envelopes=a1_compare.envelopes,subject_cut=a1_compare.subject_cut,E3_PROFILES=a1_emit.E3_PROFILES).items(): setattr(S,n,v)
plain=a1_bundle.bundle
for row in json.load(open(both.TREE/"compiler/m2/development/a1_deep.json")):
    if row["frames"]<=row["limit"]: continue
    a1_bundle.bundle=functools.partial(plain,depth=row["limit"])
    c=both.compiled(both.image(row["start"],"production"),row["start"],"ordinary"); e=both.evaluated(row["start"],"ordinary",60)
    a,b=e[1].splitlines(True),c[1].splitlines(True); k=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)
    before=next((x for x in reversed(a[:k]) if json.loads(x)["kind"]=="private-event"),None)
    out={}
    for D in (64,row["limit"]-1,row["limit"],row["limit"]+1):
        S.DEPTH=D; out[D]=S.guard_stop(before,a[k],b[k])
    print(row["name"],"exit",c[0],"limit",row["limit"],"frames",row["frames"],"activation",json.loads(a[k])["activation"],"answers",out)
