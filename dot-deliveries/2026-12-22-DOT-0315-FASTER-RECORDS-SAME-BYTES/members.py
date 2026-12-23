"""Exact member bytes, equality against prior private event; Python encoding proxy."""
from pathlib import Path
import sys,json,time,collections,hashlib
def encode(v): return json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()
def run(path):
    stats=collections.defaultdict(lambda:[0,0,0,0,0,0])
    prev={};lines=0;structural=0;raw_bytes=0
    with path.open('rb') as f:
        for raw in f:
            obj=json.loads(raw)
            if obj.get('kind')!='private-event':continue
            lines+=1;raw_bytes+=len(raw)
            fields={}
            for k,v in obj.items():
                t=time.perf_counter_ns();b=encode(k)+b':'+encode(v);elapsed=time.perf_counter_ns()-t
                fields[k]=b;st=stats[k];st[0]+=1;st[1]+=len(b);st[2]+=elapsed
                if k in prev:
                    st[3]+=1
                    if b==prev[k]:st[4]+=1;st[5]+=len(b)
            expected=b'{'+b','.join(fields.values())+b'}\n'
            if expected!=raw:raise ValueError('compact re-encoding mismatch at private event '+str(lines))
            structural+=len(raw)-sum(map(len,fields.values()))
            prev=fields
    assert structural+sum(st[1] for st in stats.values())==raw_bytes
    return dict(events=lines,raw_event_bytes=raw_bytes,structural_bytes=structural,columns=['member','total_occurrences','exact_member_bytes','python_encode_ns','prior_member_present','identical_prior_member_count','repeat_member_bytes'],members=[[k,*v] for k,v in sorted(stats.items(), key=lambda x:x[1][1],reverse=True)])
if __name__=='__main__':
    for p in map(Path,sys.argv[1:]):
        row=run(p);row['source']=p.parent.name+'/'+p.name
        print(json.dumps(row,separators=(',',':')))
