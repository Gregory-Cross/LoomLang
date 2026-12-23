"""The program's own score on single long shapes, through model.py's rules, with the true values beside.

usage: python3 -I encoding.py MODEL.py START.json"""
import sys,json,copy,importlib.util
sp=importlib.util.spec_from_file_location('m',sys.argv[1]);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
sys.setrecursionlimit(20000)
doc=json.load(open(sys.argv[2]))
def score(cells):
    n=len(cells);d=copy.deepcopy(doc)
    # main(n) := score(n, cells, empty), cells as a literal tuple tree in the same definition
    sites={};k=[0]
    def new(x):k[0]+=1;s='t%d'%k[0];sites[s]=x;return s
    def lit(v):
        nm='q%d'%v if v!='e' else 'empty'
        if v!='e':d['pool'][nm]=v
        return new(['literal',nm])
    # literal codes above; keep them out of the width table by using width/base defaults
    t=lit('e')
    for x,y in cells:t=new(['tuple',[lit(2048+x+64*y),t]])
    r=new(['call','score',[new(['local','main.n']),t,lit('e')]])
    d['program']['definitions']['main']={'parameters':['n'],'sites':sites,'root':r}
    return m.run(d,n,maxev=3*10**7)[0][0][:2]
def true(cells):
    s=set(cells);N=lambda v:[(v[0]+1,v[1]),(v[0]-1,v[1]),(v[0],v[1]+1),(v[0],v[1]-1)]
    c=0
    for r in s:
        q=s-{r};st=[next(iter(q))];seen=set(st)
        while st:
            for w in N(st.pop()):
                if w in q and w not in seen:seen.add(w);st.append(w)
        c+=seen!=q
    return sum(w not in s for v in s for w in N(v)),c
for name,f in (('row of n-1 and the cell above its left end',lambda n:[(x,0) for x in range(n-1)]+[(0,1)]),
               ('row of n',lambda n:[(x,0) for x in range(n)]),
               ('root and a row of n-1 going left above it',lambda n:[(0,0)]+[(-x,1) for x in range(n-1)])):
    for n in (14,63,64,65,66):
        a,b=score(f(n)),true(f(n));print(n,name,'program',a,'true',b,'OK' if a==b else 'WRONG')
