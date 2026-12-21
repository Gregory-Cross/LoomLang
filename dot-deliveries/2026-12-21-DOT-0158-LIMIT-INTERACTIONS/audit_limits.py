#!/usr/bin/env python3
"""Positional audit of the frozen packet (no imports of the generator)."""
from collections import Counter
import hashlib
from itertools import product
import json
import sys
from pathlib import Path

a=json.loads(Path(sys.argv[1]).read_bytes())
S={q['id']:q for q in a['subjects']}
assert sorted(S)==list(range(16))
C={}
status=Counter()
assert len({(q['body'],q['input']) for q in S.values()})==16
for q in S.values():
    graph=json.loads(q['graph'])
    assert graph['root']=='0'
    assert [o['id'] for o in graph['nodes']]==list(map(str,range(q['nodes'])))
    assert all(int(j)<q['nodes'] for o in graph['nodes'] for j in o.get('fields',[]))
    assert sum(len(o.get('fields',[])) for o in graph['nodes'])==q['refs']
    def value(i):
        n=graph['nodes'][int(i)]
        return int(n['decimal']) if n['kind']=='natural' else tuple(value(f) for f in n['fields'])
    n=q['input']
    expected={'x':n,'tuple[]':(),'tuple[x,x]':(n,n),
              'tuple[tuple[x],tuple[x],0]':((n,),(n,),0)}[q['body']]
    assert value(0)==expected
    assert len(q['graph'].encode('ascii'))==q['V']
    assert json.dumps(graph,separators=(',',':'),ensure_ascii=True)==q['graph']
    assert len(q['source_ascii'].encode('ascii'))==q['S']
    assert hashlib.sha256(q['source_ascii'].encode('ascii')).hexdigest()==q['source_sha256']
    assert sum(sum(e[3:]) for e in q['events'])==q['F']
    assert len(q['events'])<=32 and q['nodes']<=16 and q['V']<=4096
for sid,labels,coords,r in a['cells']:
    g=tuple(labels)
    assert len(g)==3 and (sid,g) not in C
    C[sid,g]=(coords,r)
    q=S[sid]
    s,b,v=coords
    for i,V in enumerate((q['S'],q['F'],q['V'])):
        assert coords[i]==(0,V-1,V,V+1)[g[i]]
    assert int(r['used'])+int(r['remaining'])==b
    first_code=('tool.source_limit' if s<q['S'] else 'fuel.insufficient' if b<q['F'] else
                'tool.value_limit' if v<q['V'] else 'value.returned')
    assert r['code']==first_code
    status[first_code]+=1
    paid=0
    stop=None
    if s>=q['S']:
        assert (r['source_bytes'],r['source_sha256'],r['selected_index'],r['started'])==(
            str(q['S']),q['source_sha256'],'0',True)
        for event,path,offset,*charge in q['events']:
            if paid+sum(charge)>b:
                stop=(event,path,offset,charge)
                break
            paid+=sum(charge)
    else:
        assert (r['source_bytes'],r['source_sha256'],r['selected_index'],r['started'])==(None,None,None,False)
    assert r['used']==str(paid)
    if stop:
        name,path,offset,charge=stop
        assert r['at']=={'definition_index':'0','expr_path':None if path is None else list(map(str,path)),
                        'source_offset':None if offset is None else str(offset)}
        assert r['facts']=={'event':name,'failed_operation_debit':'0'}
        assert [r['invoice'][k] for k in ('A','R','T','W','total')]==list(map(str,charge+[sum(charge)]))
    else:
        assert r['invoice'] is None
    assert r['value_json']==(q['graph'] if first_code=='value.returned' else None)
assert status==a['counts']
assert len(C)==len(a['cells'])==16*4**3
expected_edges={(sid,g,j) for sid,g in C for j in range(3) if g[j]<3}
assert len(expected_edges)==2304
for sid,g,j,h,diff in a['edges']:
    g,h=tuple(g),tuple(h)
    expected_edges.remove((sid,g,j))
    assert h==tuple(x+(i==j) for i,x in enumerate(g))
    _,p=C[sid,g]
    _,q=C[sid,h]
    expected={k for k in p.keys()-set(a['legend']['internal_only']) if p[k]!=q[k]}
    assert set(diff)==expected and len(diff)==len(expected)
assert not expected_edges and len(a['edges'])==2304
assert a['first_discrepancies']=={'cells':None,'edges':None}
assert len(a['mutations'])==8 and all(v['changed'] for v in a['mutations'].values())
print("Independent exported-packet audit: 16 graphs, 1,024 cells, 2,304 edges, 8 controls; PASS")
