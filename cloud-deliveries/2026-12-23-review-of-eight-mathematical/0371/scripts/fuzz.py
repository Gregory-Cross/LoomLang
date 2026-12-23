"""False questions with evidence changed at random (e3), then a sample of everything on the real evaluator.
usage: LOOM_EVAL=... python3 -B fuzz.py GALLERY_FOLDER E3_FOLDER [RUNS_PER_QUESTION]"""
import sys,os,json,random,copy,pathlib,collections,tempfile,time
import boxes as B
g=B.g;R=random.Random(7);G=g.P;ex=lambda k:g.load((G/'examples'/(k+'.json')).read_bytes())
FAM={'01':'prime','02':'shortest','03':'pell','04':'matrix','05':'planarity','06':'polynomial','07':'code','08':'groups'}
def ch(k,src=None,**c):
    d=copy.deepcopy(ex(k));d['question'].update(c);return (FAM[k[:2]],d['question'],d['evidence'],k)
import boxes2 as Z
C4=ex('08-noniso')['question']['A'];V4=ex('08-noniso')['question']['B']
F=[ch('01-prime',n=4),ch('01-prime7',n=9),ch('01-prime7',n=15),ch('01-composite',n=11),ch('02-distance',distance=3),ch('02-distance',distance=1),ch('02-no-path',edges=[[1,2,1]]),ch('02-unbounded',edges=[[1,1,0]]),
 ch('03-pell',x=17,y=12),ch('03-minus',x=3,y=2),ch('03-minus',x=7,y=5),ch('03-no-minus',d=2),ch('03-no-minus',d=5),ch('04-smith',D=[[3]]),ch('04-smith',D=[[1]]),ch('04-obstruction',b=[2]),ch('04-obstruction',b=[0]),
 ch('05-k5',edges=Z.K5[:-1]),ch('05-k33',edges=Z.K33[:-1]),ch('05-k33',edges=Z.K33[:-1]+[[0,1]]),ch('06-factor',coefficients=[1,0,1]),ch('06-eisenstein',coefficients=[-1,0,1]),ch('06-mod',coefficients=[-1,0,1]),ch('06-multi-prime',coefficients=[1,0,2,0,1]),
 ch('07-code',d=4),ch('07-code',d=2),ch('07-code-strong',d=2),ch('07-code-strong',d=4),ch('07-code-extension',d=2),ch('07-code-too-large',d=3),ch('07-code-zero',G=[[1]]),
 ch('08-noniso',B=C4),ch('08-group',A=[[0,1],[1,1]],B=[[0,1],[1,1]]),ch('08-generated',A=[[0,1],[1,1]],B=[[0,1],[1,1]])]
e=ex('08-noniso')['evidence'];F.append(('groups',{'A':C4,'B':V4,'claim':'iso','method':'full'},{**e,'certificate':[0,1,2,3]},'iso C4 V4'))
c,_=Z.rotcert(5,Z.K5,next(Z.rots(5,Z.K5)));F.append(('planarity',{'n':5,'edges':Z.K5,'claim':'planar'},c,'planar K5'))
def nodes(v,p=()):
    yield p
    if type(v) is dict:
        for k in v:yield from nodes(v[k],p+(k,))
    if type(v) is list:
        for i,x in enumerate(v):yield from nodes(x,p+(i,))
def at(v,p):
    for k in p:v=v[k]
    return v
def mutate(v):
    v=copy.deepcopy(v)
    for _ in range(R.choice([1,1,2,2,3,4])):
        ps=[p for p in nodes(v) if p];p=R.choice(ps);o=at(v,p[:-1]);x=o[p[-1]];r=R.random()
        if type(x) is int and r<.8:o[p[-1]]=max(-9,x+R.choice([-2,-1,1,2]))
        elif type(x) is list and x and r<.5:
            k=R.randrange(4)
            if k==0:x.pop(R.randrange(len(x)))
            if k==1:x.insert(R.randrange(len(x)+1),copy.deepcopy(R.choice(x)))
            if k==2:i,j=R.randrange(len(x)),R.randrange(len(x));x[i],x[j]=x[j],x[i]
            if k==3:x.append(R.choice([0,1,[]]))
        else:o[p[-1]]=copy.deepcopy(at(v,R.choice(ps))) if r<.9 else R.choice([0,1,2,[],[0]])
        if len(json.dumps(v))>9000:break
    return v
def main(n):
    b=B.Box(f'{len(F)} false questions, {n} changed evidences each');seen=[]
    for name,q,e,k in F:
        for i in range(n):
            f=mutate(e) if i else e
            r=b.case(name,q,f,False)
            if r in (False,'result') and R.random()<3/n*2:seen.append((name,q,f))
    b.end()
    # real evaluator against e3: status and price
    T=pathlib.Path(tempfile.mkdtemp());c=collections.Counter();t=time.time();import e3
    for p in sorted((G/'examples').glob('*.json')):
        d=g.load(p.read_bytes());seen.append((FAM[p.name[:2]],d['question'],d['evidence']))
        for _ in range(2):seen.append((FAM[p.name[:2]],d['question'],mutate(d['evidence'])))
    for name,q,f in seen:
        if time.time()-t>200:c['capped']+=1;continue
        d={'question':q,'evidence':f};z=g.run(name,d,os.environ['LOOM_EVAL'],T/'lock')
        if 'price' not in z:c['no run: '+z['status']]+=1;continue
        doc,x=g.make_start(name,d,10**6,10**6);r=e3.from_doc(doc);r=r[0].run(*r[1:]);s=e3.show(r[1])
        st='SHOWN' if s==x else 'NOT_SHOWN' if s in('truth.0(⟨⟩)','option.0(⟨⟩)','unknown.0(⟨⟩)','0') else 'UNKNOWN'
        c['same status and price' if (st,[*r[2:4]],r[4])==(z['status'],z['price'],z['paid_events']) else 'DIFFERENT']+=1;c[z['status']]+=1
    print('real evaluator:',dict(c),'%.0fs'%(time.time()-t))
if __name__=="__main__":main(int(B.av[2]) if len(B.av)>2 else 400)
