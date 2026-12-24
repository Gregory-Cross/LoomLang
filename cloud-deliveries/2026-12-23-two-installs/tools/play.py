import sys,json,subprocess,collections,concurrent.futures as cf,tempfile,os
S=sys.argv[1]; sys.path.insert(0,S+"/w"); sys.argv=["x","0","0","e"]; import draw2
def one(j):
    g=draw2.G(j); d=g.doc(); f=S+"/w/pl%d.json"%(j%7+os.getpid()*0+j*10); d["grant"]=dict(W=g.r.choice([10**7,50,5]),C=g.r.choice([10**7,3])); json.dump(d,open(f,"w"),ensure_ascii=False); r=[]
    for c in (["node","--permission","--allow-fs-read="+S+"/one","--allow-fs-read="+f,S+"/one/contrib/second-set/playground.js"],[S+"/rust/e/target/release/loom-e3"]):
        for o in ([],["--linked-exact"]): p=subprocess.run([*c,*o,f],capture_output=True,text=True); r.append((p.returncode,json.loads(p.stdout) if p.returncode==0 and p.stdout else None))
    r=[(2,None) if x[1] and x[1]["end"]=="pre-entry" else x for x in r]
    os.unlink(f); return r[:2]==r[2:],"refused %s/%s"%(r[0][0],r[2][0]) if r[0][1] is None or r[2][1] is None else r[2][1]["end"],r if r[:2]!=r[2:] else ""
T=collections.Counter(); b=[]
with cf.ThreadPoolExecutor(3) as ex:
    for ok,k,r in ex.map(one,range(300,520)): T[k,ok]+=1; ok or b.append(r)
print(dict(T)); print(str(b[:2])[:900])
