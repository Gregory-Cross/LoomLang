"""Planted faults against the boxes: the 250 (PLANT_CASES) false claims of a box that ran longest, and 250 drawn ones, are kept;
each of up to 150 programs with one branch of one case_of sent to another body is run on them.
usage: python3 -B plant2.py GALLERY_FOLDER E3_FOLDER BOX TEMPLATE [TEMPLATE ...]"""
import os,sys,copy,random,heapq,time
import boxes as B, boxes2, e3
g=B.g;R=random.Random(9);BOX={**B.BOX,**boxes2.BOX};K=int(os.environ.get('PLANT_CASES','250'));top={};rnd={};n={}
box,tem=B.av[2],B.av[3:]
def show(name,q,e):
    r=orig(name,q,e)
    if r is False and not cur[0]:
        t=g.query(name,q)[0];w=B.CACHE[t].m[0];n[t]=n.get(t,0)+1
        h=top.setdefault(t,[]);(heapq.heappush if len(h)<K else heapq.heappushpop)(h,(w,R.random(),(name,q,e)))
        z=rnd.setdefault(t,[])
        if len(z)<K:z.append((name,q,e))
        elif R.random()<K/n[t]:z[R.randrange(K)]=(name,q,e)
    return r
orig=B.show;B.show=show;cur=[False];oc=B.Box.case
def case(s,name,q,e,truth,honest=False):cur[0]=truth;return oc(s,name,q,e,truth,honest)
B.Box.case=case;boxes2.Box=B.Box;BOX[box]()
for t in tem:
    row=B.cat[t];d=g.load((g.P/row['template']).read_bytes());pool=[]
    for c in [x[2] for x in sorted(top[t],key=lambda x:-x[0])]+rnd[t]:pool.append((B.conv(g.payload(*c)),g.query(*c[:2])[1]))
    M=[]
    for dn,D in d['program']['definitions'].items():
        for s,v in D['sites'].items():
            if v[0]=='case_of':
                T=[x[1] for x in v[3]]+([v[4]] if v[4] else [])
                M+=[(dn,s,i,y) for i,x in enumerate(T) for y in T if x!=y]
    R.shuffle(M);hit=no=br=0;names=[];t0=time.time()
    for dn,s,i,y in M[:150]:
        if time.time()-t0>float(os.environ.get('PLANT_SECONDS','70')):break
        P0=copy.deepcopy(d['program']);v=P0['definitions'][dn]['sites'][s]
        if i<len(v[3]):v[3][i][1]=y
        else:v[4]=y
        try:P=e3.Prog(P0['definitions'],P0['entry'])
        except Exception:br+=1;continue
        m={};f=0
        for k in d['pool']:P.L[k]=e3.decode(d['pool'],k,m)
        for v_,x in pool:
            try:r=P.run(v_,100000,10**6)
            except Exception:continue
            if r[0]=='result' and e3.show(r[1])==x:f=1;names.append(f'{dn}.{s}');break
        hit+=f;no+=not f
    print('PLANT',t,'| branches',len(M),'tried',hit+no+br,'| box shows a false claim',hit,'| not',no,'| does not compile',br,'|',' '.join(sorted(set(names))[:12]),flush=True)
