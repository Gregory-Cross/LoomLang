"""Exploratory format-change size accounting; not a writer optimization."""
from pathlib import Path
import json,os,sys,collections
def encode(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
for p in map(Path,sys.argv[1:]):
    prev={};tot=collections.defaultdict(lambda:[0,0,0,0])
    for data in p.open('rb'):
        j=json.loads(data)
        if j.get('kind')!='private-event':continue
        curr={k:encode(v) for k,v in j.items()}
        for k,b in curr.items():
            t=tot[k];t[0]+=len(b)
            if k in prev:
                a=prev[k]
                t[1]+=len(os.path.commonprefix([a,b]))
                if a==b:t[2]+=len(b)
                else:t[3]+=len(os.path.commonprefix([a,b]))
        prev=curr
    print(json.dumps(dict(case=p.parent.name,columns=['member','value_bytes','all_adjacent_common_prefix_bytes','equal_value_bytes','changed_value_common_prefix_bytes'],rows=[[k,*v] for k,v in sorted(tot.items(),key=lambda kv:-kv[1][1])]),separators=(',',':')))
