"""Independently change only the depth parameter of the delivered start shapes."""
import hashlib
import json
from pathlib import Path
import sys

from audit_model import Replay, encode, read_document
from check_delivery import depth_facts, expected


def derive_shape(root,group,n,grant):
    family,slash,mode=group.partition('/')
    key=family+('-'+mode if slash else '')+'-2.json'
    d=read_document(root/'documents'/'compact'/key)[0]
    nak={0,1,2,3,5,7,8,9,10,11,41,n}
    d['pool']={f'n{x}':x for x in sorted(nak)}
    if family=='T02-nested-let':
        d['pool']['z0']=['case','gate',2,0,'n0']
        for x in range(1,n+1):d['pool']['z'+str(x)]=['case','gate',2,1,'z'+str(x-1)]
        d['admissions'][d['offered'][0]]=f'z{n}'
    else:
        d['admissions'][d['offered'][0]]=f'n{n}'
    if mode=='get-index':d['pool']['two_slots']=['tuple',['n1','n0']]
    if mode=='get-subject':
        for x in range(n+1):d['pool']['held' if x==n else 'hold'+str(x)]=['tuple',['n0' if x==0 else 'hold'+str(x-1)]]
    d['start']='-'.join(filter(None,[family,str(n),mode,'exact']))
    d['grant']=dict(zip(('W','C'),grant))
    return d


def run(root):
    data=read_document(root/'MINIMAL-DEPTHS.json')[0]
    answer={};dis=[]
    for g,group in data.items():
        looked=[]
        for k,row in group.items():
            if not k.isdigit():continue
            d=derive_shape(root,g,int(k),row['grant'])
            raw=(json.dumps(d,ensure_ascii=True,separators=(',',':'))+'\n').encode('utf-8')
            h=hashlib.sha256(raw).hexdigest();q=Replay(d).run(trace=True)
            ev=q.pop('events');q.pop('structure_history')
            base=depth_facts(d,ev,'baseline');bad=depth_facts(d,ev,row['rule'])
            for e,f in [(row['base'],base),(row['wrong'],bad)]:
                f.update(result=expected(q)['result'],paid=q['paid']);f.pop('reuse')
                if f!=e:dis.append([g,k,'replay',f,e])
            if h!=row['compact_sha256']:dis.append([g,k,'sha',h,row['compact_sha256']])
            looked.append([int(k),base['max_frames'],bad['max_frames']])
        shallow=group['first_shallow_peak_difference']
        for k,i,j in looked:
            if k<=1:assert (i!=j)==(k>=shallow), (g,k)
            else:assert max(i,j)==64, (g,k)
        answer[g]={'reconstructed':looked,'first_shallow':shallow}
    print(encode({'families_and_subfamilies':len(answer),'observations':answer,'issues':dis}))
    assert not dis, len(dis)


if __name__=='__main__':run(Path(sys.argv[1]))
