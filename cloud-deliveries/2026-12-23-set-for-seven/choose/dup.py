import json,sys,re; S=sys.argv[1]; sys.path[:0]=['/home/user/LoomLang/cloud-deliveries/2026-12-23-set-for-seven/tools']
from collections import defaultdict,Counter
import writer
p=[json.loads(l) for l in open(S+'/w/all.jsonl')]; k=json.load(open(S+'/w/keysall.json'))
def bare(d):
    """the document without the names that only label it: batch, start, occurrences, pool labels, parameter names"""
    o=json.loads(d); o['batch']=o['start']=''; o['context'].update(admission='',admission_map='',build='',program=''); 
    s=o['context']['schedule']
    if isinstance(s,dict): s['cause']=''
    lab={}; 
    for f,q in o['program']['definitions'].items():
        order=[]; S_=q['sites']
        def go(x):
            if x in order or x not in S_: return
            order.append(x); e=S_[x]
            for z in ({'prim':lambda:e[2],'let':lambda:e[1:3],'call':lambda:e[2],'tuple':lambda:e[1],'case':lambda:[e[3]],'length':lambda:[e[1]],'get':lambda:e[1:3],'case_of':lambda:[e[1]]+[b for _,b in e[3]]+([e[4]] if e[4] else [])}.get(e[0],lambda:[])()): go(z)
        for r in [q['root']] if 'root' in q else [r['body'] for r in q['rules']]: go(r)
        lab[f]={x:f's{i}' for i,x in enumerate(order)}
    pool={}
    def val(l):
        v=o['pool'].get(l)
        if isinstance(v,int): return v
        if v is None: return None
        if v[0]=='natural': return int(v[2][::-1],2)
        if v[0]=='tuple': return ['tuple',[val(x) for x in v[1]]]
        return ['case',*v[1:4],val(v[4])]
    def site(f,e):
        L=lab[f]; k=e[0]
        if k=='literal': return ['literal',val(e[1])]
        if k=='local':
            t=e[1]
            for a in sorted(L,key=len,reverse=True):
                if t==f'{f}.{a}' or t.startswith(f'{f}.{a}.b'): return ['local',t.replace(f'{f}.{a}',f'{f}.{L[a]}',1)]
            ps=o['program']['definitions'][f]['parameters']
            return ['local',ps.index(t.split('.',1)[1])] if t.split('.',1)[1] in ps else e
        m=lambda x:L.get(x,x)
        return {'prim':lambda:[k,e[1],[m(x) for x in e[2]]],'let':lambda:[k,m(e[1]),m(e[2])],'call':lambda:[k,e[1],[m(x) for x in e[2]]],'tuple':lambda:[k,[m(x) for x in e[1]]],'case':lambda:[*e[:3],m(e[3])],'length':lambda:[k,m(e[1])],'get':lambda:[k,m(e[1]),m(e[2])],'case_of':lambda:[k,m(e[1]),e[2],[[j,m(b)] for j,b in e[3]],e[4] and m(e[4])]}[k]()
    P={f:{'n':len(q['parameters']),'s':{lab[f].get(x,x):site(f,e) for x,e in q['sites'].items()},'r':lab[f].get(q.get('root'),0) if 'root' in q else [[r['patterns'],lab[f][r['body']]] for r in q['rules']]} for f,q in o['program']['definitions'].items()}
    m=lambda t:[t[0],lab.get(t[0],{}).get(t[1],t[1]),t[2]] if len(t)==3 else t
    z=any(v==0 or isinstance(v,list) and v[0]=='natural' and v[2]=='0' for v in o['pool'].values() if not isinstance(v,bool))
    return json.dumps([o['grant'],val(o['admissions'].get(o['offered'][0])),P,m(o['selection']) ,m(s['selection'])+[s['after']] if isinstance(s,dict) else 0,z,[val(x) for x in o['builtin_pool']],o['declarations'],o['context']['descriptors'],o['program']['entry'],sorted(set(o)-writer.TOP)],sort_keys=True)
g=defaultdict(list); h=defaultdict(list)
for i,((t,d),q) in enumerate(zip(p,k)):
    g[bare(d)].append(i); h[tuple(q or ['limit',d])].append(i)
def tell(name,g):
    print(f'{name}: {len(p)} documents, {len(g)} classes')
    first=Counter(); extra=Counter(); tot=Counter(t for t,_ in p)
    for c in g.values():
        for n,i in enumerate(c): (extra if n else first)[p[i][0]]+=1
    print('   documents that repeat an earlier one, by piece:',{t:f'{extra[t]} of {tot[t]}' for t in tot})
tell('the same but for labels',g); tell('the same keys',h)
pieces=[i for i in range(len(p)) if p[i][0]!='MINE']
ex=[[json.loads(p[i][1])['batch']+'/'+json.loads(p[i][1])['start'] for i in c] for c in g.values() if len({p[i][0] for i in c})>1][:6]; print(ex)
json.dump({'label':[c for c in g.values() if len(c)>1]},open(S+'/w/dup.json','w'))
