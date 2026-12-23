"""Own E3 selfchecker, authored before reading peer review. No native execution."""
import json, hashlib, itertools, pathlib

N=17
def compact(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def natural(n): return ('lit',n)
def var(n): return ('var',n)
def call(f,*args):return ('call',f,args)
def prim(op,a,b):return ('prim',op,(a,b))
def get(a,b):return ('get',a,b)
def length(a):return ('length',a)
def let(v,a,b):return ('let',v,a,b)
def compare(a,b):return prim('compare',a,b)
def eq(a,b):return call('equal',a,b)
def lt(a,b):return call('less',a,b)
def then(c,a,b):return ('if',c,a,b)
def add(a,b):return prim('add',a,b)
def plus1(a):return add(a,natural(1))
def edge(g,i,j):return get(get(g,i),j)
Z=natural(0); O=natural(1); END=natural(17); EIGHT=natural(8)
def sumtree(xs):
    if len(xs)==1:return xs[0]
    m=len(xs)//2
    return add(sumtree(xs[:m]),sumtree(xs[m:]))

class Writer:
    def __init__(self,name,params):
        self.name=name;self.params=list(params); self.sites={}; self.n=0
    def make(self,e,env):
        self.n+=1; o='s'+str(self.n); self.sites[o]=None
        tag,*a=e
        if tag=='lit': node=['literal','n'+str(a[0])]
        elif tag=='var':node=['local',env[a[0]]]
        elif tag in ('call','prim'):node=[tag,a[0],[self.make(x,env) for x in a[1]]]
        elif tag in ('get','length'):node=[tag,*[self.make(x,env) for x in a]]
        elif tag=='let':
            v,x,b=a; node=['let',self.make(x,env),self.make(b,{**env,v:self.name+'.'+o})]
        elif tag=='if':
            c,x,y=a
            # c is a guaranteed natural boolean. Compare uses paid local/argument,
            # never a direct analysis operand.
            node=['case_of',self.make(compare(c,O),env),'order',[[1,self.make(x,env)]],self.make(y,env)]
        else:raise ValueError(e)
        self.sites[o]=node;return o
    def plain(self,e):
        return dict(parameters=self.params,sites=self.sites,root=self.make(e,{p:self.name+'.'+p for p in self.params}))
    def order_rule(self,ordinal):
        root1=self.make(O,{})
        root0=self.make(Z,{})
        return dict(parameters=self.params,sites=self.sites,rules=[
            dict(patterns=[['con','order',ordinal,[]]],body=root1),
            dict(patterns=[['var','rest']],body=root0)])

def definitions():
    d={}
    def defn(n,p,e):d[n]=Writer(n,p).plain(e)
    d['is_equal']=Writer('is_equal',['value']).order_rule(1)
    d['is_less']=Writer('is_less',['value']).order_rule(0)
    defn('equal',['a','b'],call('is_equal',compare(var('a'),var('b'))))
    defn('less',['a','b'],call('is_less',compare(var('a'),var('b'))))
    g=var('g'); i=var('i'); j=var('j'); row=var('row'); x=var('x')
    defn('main',['g'],then(eq(length(g),END),
        then(call('degrees',g,Z),
             then(call('validate_rows',g,Z),
                 then(call('clique',g,Z,Z,Z,Z,Z,Z), Z,
                      then(call('clique',g,O,Z,Z,Z,Z,Z),Z,O)),Z),Z),Z))
    # Degree 8 is necessary on any symmetric loopless (4,4)-Ramsey graph of 17
    # vertices. It is a fast screen, not the certificate of validity.
    defn('degrees',['g','i'],
         then(eq(i,END),O,
              let('row',get(g,i),
                  then(eq(length(row),END),
                      then(eq(sumtree([get(row,natural(k)) for k in range(N)]),EIGHT),
                           call('degrees',g,plus1(i)),Z),Z))))
    defn('validate_rows',['g','i'],
        then(eq(i,END),O,
             then(call('validate_row',g,i,get(g,i),Z),
                  call('validate_rows',g,plus1(i)),Z)))
    defn('validate_row',['g','i','row','j'],
         then(eq(j,END),O,
              let('x',get(row,j),
                  then(lt(x,natural(2)),
                    then(eq(i,j),
                        then(eq(x,Z),call('validate_row',g,i,row,plus1(j)),Z),
                        then(eq(x,edge(g,j,i)),call('validate_row',g,i,row,plus1(j)),Z)),Z))))
    # Enumerate four increasing vertices with a depth recursion, no pruning except
    # failing an edge against previous vertices. k = chosen count, u/v/w previous
    # vertices. All indices are naturals and are only read at corresponding k.
    k=var('k'); c=var('c'); u=var('u'); v=var('v'); w=var('w'); t=var('t')
    defn('adjoin',['g','c','k','u','v','w','t'],
        then(eq(k,Z),O,
            then(eq(edge(g,u,t),c),
                then(eq(k,O),O,
                    then(eq(edge(g,v,t),c),
                        then(eq(k,natural(2)),O,eq(edge(g,w,t),c)),Z)),Z)))
    # t is candidate start. If a candidate joins, recurse advancing chosen count;
    # on failed or exhausted child advance t and retain old tuple. No duplicate leaves.
    recur0=call('clique',g,c,O,t,v,w,plus1(t))
    recur1=call('clique',g,c,natural(2),u,t,w,plus1(t))
    recur2=call('clique',g,c,natural(3),u,v,t,plus1(t))
    child=then(eq(k,Z),recur0,then(eq(k,O),recur1,then(eq(k,natural(2)),recur2,O)))
    rest=call('clique',g,c,k,u,v,w,plus1(t))
    defn('clique',['g','c','k','u','v','w','t'],
        then(eq(t,END),Z,
             then(call('adjoin',g,c,k,u,v,w,t),let('found',child,then(var('found'),O,rest)),rest)))
    return d

def matrix():
    S={a*a%N for a in range(1,N)}
    return tuple(tuple(int(i!=j and (j-i)%N in S) for j in range(N)) for i in range(N))

def document(table,name='baseline'):
    pool={f'n{x}':x for x in range(18)}
    # Use extensional keys to ensure distinct catalogue values (including controls
    # where rows alias). Values encode only naturals and finite tuples.
    lab={x:f'n{x}' for x in range(18)}
    def intern(value):
        if value in lab:return lab[value]
        if type(value) is int:key='n'+str(value);pool[key]=value
        else:
            assert type(value) is tuple
            children=[intern(v) for v in value]
            key='t'+str(len(lab));pool[key]=['tuple',children]
        lab[value]=key;return key
    empty=intern(())
    pool['none']=['case','option',2,0,empty]
    graph=intern(table)
    return {'batch':'DOT0306','start':name,'context':{'admission':'selfcheck','admission_map':'M0','build':'reference-linux','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'ramsey17-selfcheck','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':graph},'offered':['input'],'grant':{'W':10000000,'C':1000000},'declarations':[],'program':{'entry':'main','definitions':definitions()},'selection':['main','entry',1],'builtin_pool':[empty,'none']}

def controls():
    b=matrix()
    def edit(changes):
        a=[list(r) for r in b]
        for i,j,x in changes:a[i][j]=x
        return tuple(map(tuple,a))
    for i in range(N):
        for j in range(N):
            yield f'cell-{i:02}-{j:02}',edit([(i,j,1-b[i][j])])
            yield f'badbit-{i:02}-{j:02}',edit([(i,j,2)])
    for i,j in itertools.combinations(range(N),2):
        yield f'pair-{i:02}-{j:02}',edit([(i,j,1-b[i][j]),(j,i,1-b[j][i])])
    for quad in itertools.combinations(range(N),4):
        for c in (0,1):
            pairs=[(i,j,c) for i,j in itertools.combinations(quad,2)]
            changes=pairs+[(j,i,c) for i,j,c in pairs]
            yield 'plant-'+str(c)+'-'+'-'.join(f'{i:02}' for i in quad),edit(changes)
    yield 'shape-short',b[:-1]
    yield 'shape-long',b+(b[0],)
    yield 'row-short',(b[0][:-1],)+b[1:]
    yield 'row-long',(b[0]+(0,),)+b[1:]
    yield 'row-natural',(0,)+b[1:]
    a=[list(r) for r in b];a[0][1]=()
    yield 'cell-tuple',tuple(map(tuple,a))
    yield 'input-natural',0

if __name__=='__main__':
    target=pathlib.Path(__file__).resolve().parent/'SELFCHECK-start.json'
    target.write_text(compact(document(matrix()))+'\n')
    print(target.name,hashlib.sha256(target.read_bytes()).hexdigest())
