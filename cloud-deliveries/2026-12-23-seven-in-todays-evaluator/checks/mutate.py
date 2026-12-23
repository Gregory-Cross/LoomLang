"""mutate.py old.txt OUT_PROFILES OUT_NAMES: (1) each kept start under every other profile; (2) each of the seven names, in both spellings, put
in place of one binary operation (or of the root) of kept starts of each older profile."""
import json,sys,collections
P='a1-add-pair a2-tuple-pair a2-pair a3a-pair a3b-pair b2-pair b3-pair b4-pair b6-pair b8-pair b11-pair b12-pair b13-pair b14-pair b15-pair unknown-pair'.split()
N='mul divmod shl shr and or xor'.split(); a=open(sys.argv[2],'w'); b=open(sys.argv[3],'w'); cnt=collections.Counter(); per=collections.Counter()
def binaries(x,path=()):
    if isinstance(x,list):
        if len(x)==3 and x[0]=='prim' and isinstance(x[2],list) and len(x[2])==2: yield path,'prim'
        if len(x)==3 and x[0] in('add','sub','compare','divmod') and all(isinstance(y,str) for y in x[1:]): yield path,'flat'
        for i,y in enumerate(x): yield from binaries(y,path+(i,))
    elif isinstance(x,dict):
        for k,y in x.items(): yield from binaries(y,path+(k,))
def put(doc,path,v):
    d=json.loads(json.dumps(doc)); x=d
    for k in path[:-1]: x=x[k]
    x[path[-1]]=v; return d
D=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
for l in open(sys.argv[1]):
    o,j=l.rstrip('\n').split('\t'); d=json.loads(j)
    if o!='ordinary' or not isinstance(d['context'].get('descriptors'),dict): continue
    p0=d['context']['descriptors'].get('profile')
    for p in P:
        if p!=p0:
            d['context']['descriptors']['profile']=p; a.write('linked-exact\t'+D(d)+'\n')
    d['context']['descriptors']['profile']=p0
    if per[p0]>=60: continue
    found=list(binaries(d['program']))[:2]
    if found: per[p0]+=1
    for path,kind in found:
        x=d['program']
        for k in path: x=x[k]
        args=x[2] if kind=='prim' else x[1:]
        for n in N:
            for form in (['prim',n,args],[n]+args): b.write('ordinary\t'+D(put(d['program'] and d,('program',)+path,form))+'\n'); cnt[p0,n]+=1
print(per,sum(cnt.values()))
