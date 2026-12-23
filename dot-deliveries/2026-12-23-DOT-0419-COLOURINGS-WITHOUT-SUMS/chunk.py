import json,pathlib,hashlib,sys
from e3 import *
from witness import DATA
from model import model
import native
P=pathlib.Path('.');W=P/'../work'
struct={row['name']:row for row in json.loads((P/'STRUCTURE.json').read_text())}
def images(kind,n,l,rep):
    # independent ordered pairs and endpoint enumeration
    if kind=='schur':
        p={(a,b,a+b) for a in range(1,n+1) for b in range(1,n+1) if a+b<=n}
    else:
        p=set()
        for a in range(1,n+1):
            for z in range(a+1,n+1):
                if (z-a)%(l-1)==0:
                    d=(z-a)//(l-1);p.add(tuple(range(a,z+1,d)))
    return {tuple(sorted({rep[i-1] for i in row})) for row in p}
def main():
    allrows=[]
    for name,kind,r,l,v in DATA:
        if name not in ('S1','S5','W5'):continue
        n=len(v);desc=struct[name]
        if name=='S1':rep=None;payload=v; blocks=[None]
        else:
            rep=desc['rep'];payload=desc['compressed'];M=desc['patterns']
            assert images(kind,n,l,rep)=={tuple(sorted({rep[i-1] for i in pat})) for pat in patterns(kind,n,l)}
            blocks=[(i,min(i+400,M)) for i in range(0,M,400)]
            assert [i for a,b in blocks for i in range(a,b)]==list(range(M))
        for i,part in enumerate(blocks):
            g=lower_graph(kind,n,r,l,rep,part)
            label=name+'-chunk'+str(i)
            doc=make_start(g,payload,max(n,r+2),label)
            b=raw(doc);start=W/(label+'.start.json');start.write_bytes(b)
            m=dict(key=label,start_sha256=hashlib.sha256(b).hexdigest(),model=model(doc))
            assert m['model']['output'][:3]==('case','color_result',0)
            a=native.run(start,'color_result.0(⟨⟩)',m)
            a['segment']=part;a['model']=m['model'];a['program_sha256']=hashlib.sha256(raw(g)).hexdigest()
            allrows.append(a)
            print(label,a['status'],a.get('reason',''),a.get('W'),flush=True)
    (P/'CHUNKS.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in allrows))
if __name__=='__main__':main()
