import sys,json,os,re,time; S=sys.argv[1]; sys.path[:0]=[S+'/w',sys.argv[2]]
import ev,writer
from collections import Counter
found={}
def isdoc(o): return isinstance(o,dict) and 'context' in o and 'program' in o and isinstance(o.get('context'),dict) and str(o['context'].get('descriptors',{}).get('profile') if isinstance(o['context'].get('descriptors'),dict) else '') in ('a3a-pair','a3b-pair')
def walk(o,p):
    if isdoc(o): found.setdefault(json.dumps(o,ensure_ascii=False,separators=(',',':')),p); return
    for x in (o.values() if isinstance(o,dict) else o if isinstance(o,list) else ()): walk(x,p)
for base in ('compiler/m2','reference'):
    for r,_,fs in os.walk(S+'/main/'+base):
        for f in fs:
            if not f.endswith(('.json','.jsonl')): continue
            p=os.path.join(r,f); t=open(p,encoding='utf-8',errors='replace').read()
            if not re.search('a3[ab]-pair',t): continue
            for l in ([t] if f.endswith('.json') else t.splitlines()):
                try: o=json.loads(l)
                except ValueError: continue
                if isdoc(o): found.setdefault(l.rstrip('\r\n'),p) if '\n' not in l.strip() and '\t' not in l else walk(o,p)
                else: walk(o,p)
docs=[(d,os.path.relpath(p,S+'/main')) for d,p in found.items()]
docs=[(d,p) for d,p in docs if all(k in json.loads(d) for k in('batch','start'))]
json.dump(docs,open(S+'/w/e3docs.json','w'))
print(len(docs),'different documents'); by=Counter(os.path.dirname(p) if '/E3/' in p else p for _,p in docs)
for k in sorted(by): print(' ',k,by[k])
jobs=[(d,o) for d,_ in docs for o in ('ordinary','linked-exact')]
t=time.time(); A=ev.run(S+'/oldref/evaluator',jobs,20,4); B=ev.run(S+'/ref/evaluator',jobs,20,4)
print('old against new',Counter((a[0],a==b) for a,b in zip(A,B)),round(time.time()-t,1))
# carried over
new=[]
for d,p in docs:
    j=json.loads(d); j['context']['descriptors']['profile']='a4-pair'; j['batch']='E3A4'
    new.append((json.dumps(j,ensure_ascii=False,separators=(',',':')),p,json.loads(d)['context']['descriptors']['profile']))
jobs=[(d,o) for d,_,_ in new for o in ('ordinary','linked-exact')]; B=ev.run(S+'/ref/evaluator',jobs,20,4); C=Counter(); shown=0; why=Counter()
for k,((d,o),(x,out,err)) in enumerate(zip(jobs,B)):
    try: a,b,_=writer.write(d,o)
    except writer.Silent as e: C['silent']+=1; why[str(e),x]+=1; continue
    except Exception as e: a,b='crash '+repr(e),''
    ok=(str(a),b)==(x,out); C['equal' if ok else 'different',x]+=1
    if not ok and shown<12:
        shown+=1; A_,B_=b.split('\n'),out.split('\n'); i=next((i for i,(p,q) in enumerate(zip(A_,B_)) if p!=q),min(len(A_),len(B_))); p,q=(A_+['']*(i+1))[i],(B_+['']*(i+1))[i]; z=next((z for z,(u,v) in enumerate(zip(p,q)) if u!=v),min(len(p),len(q)))
        print('DIFF',json.loads(d)['start'],new[k//2][1],o,a,x,err[:150],'line',i,'\n  W',p[max(0,z-70):z+110],'\n  E',q[max(0,z-70):z+110])
print('carried over to a4-pair, writer against evaluator',dict(C)); print(dict(why))
