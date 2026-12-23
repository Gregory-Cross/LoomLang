"""Decode the author's archives, run all name inputs again, compare record for record and by my own rule.
usage: rerun_author.py AUTHOR_FOLDER OUT.jsonl"""
import sys,json,base64,lzma,hashlib,collections
from names import *
src,out=sys.argv[1:3]; ix=json.load(open(src+'/ARCHIVE-INDEX.json'))
def blob(n):
    e=ix[n]; b=lzma.decompress(base64.b64decode(b''.join(open(src+'/'+c,'rb').read().strip() for c in e['chunks']),validate=True))
    assert len(b)==e['raw_bytes'] and hashlib.sha256(b).hexdigest()==e['sha256'],n; return b
def recs(n):
    b=blob(n);i=0
    while i<len(b):
        j=b.index(b'\n',i);h=json.loads(b[i:j]);i=j+1;p=[]
        for k in('input','stdout','stderr'):
            c=b[i:i+h[k+'_bytes']];i+=len(c);assert hashlib.sha256(c).hexdigest()==h[k+'_sha256'];p.append(c)
        yield h,p
plan={}
for n in('plan','supp_plan'):
    for l in blob(n).split(b'\n'):
        if l: r=json.loads(l); assert r['id'] not in plan or plan[r['id']]==r,r['id']; plan[r['id']]=r
R={'entry_definition':'zQe0Qz','definition':'zQd0Qz','parameter':'zQp0Qz','choice':'zQc0Qz','site':'zQs0Qz','variable':'zQv0Qz'}
def template(kind,n,builtin=False):  # my reading of the start's shape
    e,d,p,c,s,v=(n[k] for k in('entry_definition','definition','parameter','choice','site','variable'))
    return {'batch':'DOT0366','start':'name-pair','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},
     'pool':{'e':['tuple',[]],'none':['case','option',2,0,'e'],'v':7},'admissions':{'h':'v'},'offered':['h'],'builtin_pool':['e','none'],'grant':{'W':100,'C':100},'declarations':[] if builtin else [[c,2]],
     'program':{'entry':e,'definitions':{e:{'parameters':[p],'root':s,'sites':{'ZZInit':['local',e+'.'+p],s:['let','ZZInit','ZZCall'],'ZZCall':['call',d,['ZZArg']],'ZZArg':['case',c,0,'ZZPayload'],'ZZPayload':['local',e+'.'+s]}},
       d:{'parameters':['ZZOtherParam'],'rules':[{'patterns':[['con',c,int(kind=='unmatched'),[['var',v]]]],'body':'ZZReturn'}],'sites':{'ZZReturn':['case',c,1,'ZZReadVar'],'ZZReadVar':['local',d+'.r0.'+v]}}}},'selection':[e,'ZZCall',1]}
Z={'entry_definition':'ZZTopSafe','definition':'ZZDefSafe','parameter':'ZZParamSafe','choice':'ZZChoiceSafe','site':'ZZSiteSafe','variable':'ZZVarSafe'}
base={}
for k in('success','unmatched'):
    for o in OBS:
        c,so,se=run_raw(enc(template(k,R)),o); assert c==0 and write(rows(so))==so; base[k,o]=so
cnt=collections.Counter(); roles=collections.Counter(); w=open(out,'w'); bad=0; pay=collections.Counter(); ids=set()
for h,(inp,so,se) in recs('name_records'):
    r=plan[h['id']]; o=h['observer']; ids.add((h['id'],o)); m=dict(Z); m[r['role']]=r['name']
    if json.loads(inp)!=template(r['kind'],m,r.get('builtin',False)): cnt['input is not the planned one']+=1
    c,mo,me=run_raw(inp,o); same=(mo==so and me==se and c==h.get('exit',c)); cnt['same bytes' if same else 'DIFFERENT']+=1
    k=kind(c,mo,me)
    if k in('return','failure') and not r.get('builtin'):
        ok=mo==expected(base[r['kind'],o],{R[x]:m[x] for x in R}); v='equal-bytes' if ok else 'UNEQUAL'
    elif r.get('builtin'): v='builtin'
    else: v='refused'
    if k in('return','failure'): pay[tuple(paid(mo))]+=1
    roles[r['role'],k,v,r['kind']]+=1; w.write(json.dumps({'id':h['id'],'observer':o,'kind':k,'verdict':v,'same':same,'sha256':hashlib.sha256(mo).hexdigest()})+'\n')
print('records',len(ids),dict(cnt)); print('paid pairs',dict(pay))
for k,n in sorted(roles.items()): print(*k,n)
for n in('corpus_records','ground_records','collision_records'):
    q=collections.Counter()
    for h,(inp,so,se) in recs(n):
        c,mo,me=run_raw(inp,h['observer'] if h['observer'] in OBS else 'linked-exact' if h['id'].endswith('linked-exact') else 'ordinary')
        q['same' if (mo,me)==(so,se) else 'different',kind(c,mo,me)]+=1
        if (mo,me)!=(so,se): print(n,h['id'],h.get('observer'),me[:200],se[:200])
    print(n,dict(q))
