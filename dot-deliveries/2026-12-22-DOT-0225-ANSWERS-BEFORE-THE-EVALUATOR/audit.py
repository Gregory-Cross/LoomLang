"""Independent output audit. Does not run models or alter their rows."""
import json, hashlib
from pathlib import Path
from collections import Counter
def read_lines(p):return [json.loads(x) for x in Path(p).read_text().splitlines()]
docs=read_lines('STARTS.jsonl'); idx=read_lines('INDEX.jsonl'); a=read_lines('RECORDS-A.jsonl');b=read_lines('RECORDS-B.jsonl')
assert len(docs)==len(a)==len(b)
bad=[]
for doc,x,y in zip(docs,a,b):
    if x!=y:
        bad.append({'start':doc['start'],'A':x,'B':y})
Path('DISAGREEMENTS.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in bad))
print('MODEL COMPARISON',len(docs)-len(bad),'agree of',len(docs),'disagreements',len(bad))
raw=Path('STARTS.jsonl').read_bytes().splitlines(keepends=True)
for i in idx:
    if i['status']=='document':
        rb=raw[i['line']-1]
        assert len(rb)==i['bytes'] and hashlib.sha256(rb).hexdigest()==i['sha256']
    else:assert i['variant']=='C'
print('document byte bindings verified',len(raw),'impossible construction cuts',sum(x['status']=='impossible' for x in idx))
by={d['start']:(d,x,y) for d,x,y in zip(docs,a,b)}
h=[([(1,0),(1,0)],3,['pool','n3']), ([(1,0),(1,0)],9,['pool','n9']), ([(1,0),(1,1)],['tuple',[]],['builtin','empty-tuple']), ([(1,0),(1,0),(4,2)],['case','box',1,3],['formed',1]), ([(1,0),(1,0),(1,0),(29,3)],6,['formed',1]), ([(1,0),(1,0),(1,0),(28,1)],0,['canonical','natural-zero']), ([(1,0),(1,0),(1,0),(28,2)],['case','order',1,['tuple',[]]],['formed',1]), ([(1,0),(1,0),(1,0),(3,0)],3,['pool','n3']), ([(1,0),(1,0),(3,2)],2,['formed',1]), ([(1,0),(1,0),(1,0)],3,['pool','n3'])]
for i,(requests,v,ref) in enumerate(h,1):
    for m in by[f'{i:03}F'][1:]:
        assert [tuple(z['request']) for z in m['rows'] if z['type']=='event']==requests,(i,m)
        assert m['terminal']['content']==v and m['terminal']['reference']==ref,(i,m)
        assert m['available']==[0,0]
print('first ten hand predictions match both models')
for doc,x,y in zip(docs,a,b):
    for m in (x,y):
        s=doc['start'][-1]
        if s=='F':assert m['terminal']['kind'] in ('return','failure') and m['available']==[0,0]
        else:assert m['terminal']['kind']=='cut' and m['terminal']['axis']==s,(doc['start'],m)
        sums=[sum(z['debit'][i] for z in m['rows'] if z['type']=='event') for i in (0,1)]
        assert sums==m['debit'] and [doc['grant'][k]-sums[i] for i,k in enumerate(('W','C'))]==m['available']
print('grant axes/debit arithmetic checks both models',2*len(docs))
print('variant counts',dict(Counter(x['start'][-1] for x in docs)))
print('terminal F counts',dict(Counter(x['terminal']['kind'] for d,x,_ in by.values() if d['start'][-1]=='F')))
print('priced/structural rows A',dict(Counter(x['type'] for r in a for x in r['rows'])))
r=read_lines('REFUSED-EXPECTED.jsonl');x=read_lines('REFUSED-A.jsonl');y=read_lines('REFUSED-B.jsonl')
assert all(i==j and i['pre-entry']==g['cause'] and i['rows']==[] and i['debit']==[0,0] for g,i,j in zip(r,x,y))
print('10 single-ground refusal causes, zero priced rows, both models; exact location from desk table only')
# Document shape, lexical tree, scope and arity for every admitted start.
for d in docs:
    ds=d['program']['definitions'];top=d['program']['entry']
    assert ds[top]['parameters']==['p'] and 'root'in ds[top]
    for key,v in ds.items():
        seen={}
        def vars(p):
            if p[0]=='var':return [p[1]]
            return [k for q in p[3] for k in vars(q)]
        def walk(s,scope):
            n=v['sites'][s];op=n[0]
            assert s not in seen
            seen[s]=True
            if op=='local':assert n[1] in scope,(d['start'],key,s,n,scope)
            elif op=='literal':assert n[1] in d['pool']
            elif op=='let':walk(n[1],scope);walk(n[2],scope|{key+'.'+s})
            elif op=='case_of':
                walk(n[1],scope)
                for i,(_,child) in enumerate(n[3]):walk(child,scope|{f'{key}.{s}.b{i}'})
                if n[4] is not None:walk(n[4],scope)
            else:
                children=n[1] if op=='tuple' else n[2] if op in ('call','prim') else [n[3]] if op=='case' else n[1:]
                if op=='call':assert len(children)==len(ds[n[1]]['parameters']) and children
                if op=='prim' and children[0]==children[1]:children=children[:1]
                if op in ('prim','length','get'):
                    for child in children:
                        peeled=v['sites'][child]
                        while peeled[0]=='let':peeled=v['sites'][peeled[2]]
                        assert peeled[0]!='case_of'
                for child in children:walk(child,scope)
        if 'root'in v:walk(v['root'],{key+'.'+p for p in v['parameters']})
        else:
            for i,r in enumerate(v['rules']):
                assert len(r['patterns'])==len(v['parameters'])
                bind=[x for p in r['patterns'] for x in vars(p)]
                assert len(bind)==len(set(bind))
                walk(r['body'],{f'{key}.r{i}.{x}' for x in bind})
        assert set(seen)==set(v['sites'])
print('ordinary document tree/scope/call arity and direct B14 operand checks',len(docs))
