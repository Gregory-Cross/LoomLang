import json,pathlib,hashlib
from witness import DATA
from e3 import *
from model import model
P=pathlib.Path('.')
flat={x['key']:x for x in map(json.loads,(P/'LOWER-MODEL.jsonl').read_text().splitlines())}
records=[]
def encsize(v):
    if type(v)==int:return max(1,v.bit_length())
    return 1+len(v)+sum(encsize(x) for x in v)
def bytesize(v):return len(json.dumps(v,separators=(',',':')).encode())
for name,kind,r,l,v in DATA:
    n=len(v);classes=[[i+1 for i,x in enumerate(v) if x==j] for j in range(r)]
    runs=[]
    for x in v:
        if runs and runs[-1][0]==x:runs[-1][1]+=1
        else:runs.append([x,1])
    row=dict(name=name,n=n,reflect=(v==v[::-1]),runs=len(runs),
             flat_cells=encsize(v),classes_cells=encsize(classes),run_cells=encsize(runs),
             flat_bytes=bytesize(v),classes_bytes=bytesize(classes),run_bytes=bytesize(runs),
             exact_periods=[p for p in range(1,n) if all(v[i]==v[i%p] for i in range(n))])
    mapping=None;tag=''
    if kind=='schur' and n>1 and row['reflect']:
        mapping=[min(i+1,n-i) for i in range(n)];tag='reflection'
    elif name=='W3':mapping=[i%4+1 for i in range(n)];tag='period4'
    elif name=='W5':mapping=[i%44+1 if i<176 else 45 for i in range(n)];tag='period44-exception177'
    elif name=='W4' and row['exact_periods']:
        p=min(row['exact_periods']);mapping=[i%p+1 for i in range(n)];tag='period'+str(p)
    if mapping:
        m=max(mapping)
        vals=[None]*m
        for i,j in enumerate(mapping):
            assert vals[j-1] is None or vals[j-1]==v[i]
            vals[j-1]=v[i]
        assert all(vals[j-1]==v[i] for i,j in enumerate(mapping))
        g=lower_graph(kind,n,r,l,mapping)
        d=make_start(g,vals,max(n,r+2),name+'-struct')
        price=model(d)
        assert price['output'][:3]==('case','color_result',0)
        unique=len({tuple(sorted({mapping[i-1] for i in pat})) for pat in patterns(kind,n,l)})
        row.update(structure=tag,representative_slots=m,patterns=unique,rep=mapping,compressed=vals,price=price,
                   flat_price=flat[name+'-valid']['model'],program_sha256=hashlib.sha256(raw(g)).hexdigest(),
                   descriptor_payload_cells=encsize(vals),descriptor_payload_bytes=bytesize(vals))
    records.append(row)
    print(name,'reflect',row['reflect'],'runs',len(runs),'periods',row['exact_periods'][:3], 'struct',tag,row.get('patterns'),'W',row.get('price',{}).get('W'))
(P/'STRUCTURE.json').write_bytes(raw(records))
