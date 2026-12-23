"""Explicit hand-designed finite controls; expectations from the stated recurrences (not calculator or prior model)."""
EMPTY=('t',());NONE=('c','option',0,EMPTY)
def b(x):return max(1,x.bit_length())
def h(x):return b(x) if type(x) is int else 1
def T(*x):return ('t',x)
def C(j,x,name='c'):return ('c',name,j,x)
def sum3(*q):return tuple(sum(v) for v in zip(*q))
def arithmetic(op,x,y):
    if type(x) is not int or type(y) is not int:return NONE,(h(x)+h(y)+1,0,1)
    a,bw=b(x),b(y);p=b(2*(a+bw+2));m=max(a,bw)
    if op=='add':r=x+y;payment=(a+bw+3*(m+1)+4*p,b(r),1)
    elif op=='sub':r=max(x-y,0);payment=(2*a+bw+4*p+2*(m+1),b(r),1)
    else:r=C(0 if x<y else 1 if x==y else 2,EMPTY,'order');payment=(a+bw+4+4*p+(2*m if a==bw else 0),2,1)
    return r,payment
class Build:
    def __init__(self):
        self.pool={};self.idx={};self.defs={};self.n=0;self.add('main',['p']);self.ref(EMPTY);self.ref(NONE)
    def add(self,d,pars):self.defs[d]={'parameters':pars,'sites':{}}
    def ref(self,v):
        if v in self.idx:return self.idx[v]
        if type(v) is int:raw=v if v<2**64 else ['natural',b(v),bin(v)[2:][::-1]]
        elif v[0]=='t':raw=['tuple',[self.ref(x) for x in v[1]]]
        else:raw=['case',v[1],{'c':2,'option':2,'order':3,'truth':2}[v[1]],v[2],self.ref(v[3])]
        k='v'+str(len(self.pool));self.pool[k]=raw;self.idx[v]=k;return k
    def s(self,d,n):self.n+=1;k='s'+str(self.n);self.defs[d]['sites'][k]=n;return k
    def lit(self,d,x):return self.s(d,['literal',self.ref(x)])
    def loc(self,d,x):return self.s(d,['local',x])
    def root(self,d,s):self.defs[d]['root']=s
    def rules(self,d,rows):self.defs[d]['rules']=[{'patterns':p,'body':s} for p,s in rows]
    def doc(self,name,value=1):
        return {'batch':'dot0312-hand','start':name,'context':{'admission':'candidate','admission_map':'candidate-map','build':'paper-not-installed','descriptors':{'canonical':'E3','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':'a3b-pair'},'export':'b','program':name,'schedule':'no-external-interruption','scope':'serial-root'},'pool':self.pool,'admissions':{'h':self.ref(value)},'offered':['h'],'grant':{'W':10000000,'C':10000000},'declarations':{'c':2},'program':{'entry':'main','definitions':self.defs},'selection':['main','entry',1],'builtin_pool':[self.ref(EMPTY),self.ref(NONE)]}
def chain(k,heads=False):
    x=C(0,EMPTY)
    for i in range(k):x=C(1,T(i+2,x) if heads else x)
    return x

def hand():
    rows=[]
    def add(B,root,result,pay,kind,inp=1,status='return'):
        B.root('main',root); name='H%03d-%s'%(len(rows)+1,kind)
        rows.append((B.doc(name,inp),{'kind':kind,'status':status,'paid':pay,'result_width':h(result) if status=='return' else None,'result':result if status=='return' else None}))
    pairs=[(0,0),(0,1),(1,1),(2,3),(3,4),(4,3),(7,7),(8,7),(31,1),(1<<70,5)]
    # 30 explicit arithmetic cases, 9 wrong-kind.
    for op in ['add','sub','compare']:
        for x,y in pairs+[(EMPTY,8),(C(0,EMPTY),9),(1,T(2,3))]:
            B=Build();r,q=arithmetic(op,x,y)
            if type(x) is int and type(y) is int and (x,y) in [(0,1),(1,1),(7,7),(8,7)]:
                left=B.loc('main','main.p');right=left if x==y else B.lit('main',y)
            else:left=B.lit('main',x);right=B.lit('main',y)
            add(B,B.s('main',['prim',op,[left,right]]),r,sum3((3,0,3),q),op,inp=x if type(x) is int else 1)
    # 9 length controls.
    for v in [EMPTY,T(0),T(2,3),T(1,1,1),T(1,2,3,4),T(1,2,3,4,5,6,7,8),0,1<<70,C(1,1<<70)]:
        B=Build()
        if type(v) is not int and v[0]=='t':r=len(v[1]);q=(1+b(r),b(r),1)
        else:r=NONE;q=(h(v)+1,0,1)
        add(B,B.s('main',['length',B.lit('main',v)]),r,sum3((2,0,2),q),'length')
    # 15 get controls; indices exact boundary, large outside, nonnatural.
    for t,i in [(T(1),0),(T(2,7),1),(T(1,2,3),2),(T(1,2,3,4),3),(T(1,2,3,4,5),4),(T(1,2,3,4,5,6,7,8),7),
                (EMPTY,0),(T(1),1),(T(2,3),2),(T(1,2,3),4),(T(1,2),1024),(EMPTY,1<<70),(1,0),(C(0,EMPTY),3),(T(1,2),NONE)]:
        B=Build(); good=type(t) is not int and t[0]=='t' and type(i) is int
        r=t[1][i] if good and i<len(t[1]) else NONE;q=(2+b(i),0,1) if good and i<len(t[1]) else (h(t)+h(i)+1,0,1)
        idx=B.loc('main','main.p') if i==1 else B.lit('main',i)
        add(B,B.s('main',['get',B.lit('main',t),idx]),r,sum3((3,0,3),q),'get',inp=i if type(i) is int else 1)
    # 5 tuple formations, 5 case formations, 3 let.
    for V in [(),(0,),(1,1),(4,C(1,1<<70)),(1,2,3,4,5,6,7,8)]:
        B=Build();j=len(V);add(B,B.s('main',['tuple',[B.lit('main',v) for v in V]]),T(*V),(sum(map(h,V))+2*j+2,j+1,j+2),'tuple')
    for v in [0,8,1<<70,T(4,5),C(0,1<<70)]:
        B=Build();add(B,B.s('main',['case','c',1,B.lit('main',v)]),C(1,v),(h(v)+4,2,3),'case')
    for v in [0,1<<70,T(3,4)]:
        B=Build();a=B.lit('main',v);B.n+=1;s='s'+str(B.n);z=B.loc('main','main.'+s);B.defs['main']['sites'][s]=['let',a,z];add(B,s,v,(3,0,3),'let')
    # 3 analyses: branch, else, outside (different choice even with else).
    for v in [C(1,5),C(0,5)]:
        B=Build();a=B.lit('main',v);B.n+=1;s='s'+str(B.n);z=B.loc('main','main.'+s+'.b0');e=B.lit('main',8);B.defs['main']['sites'][s]=['case_of',a,'c',[[1,z]],e]
        r=5 if v[1:3]==('c',1) else 8 if v[1]=='c' else NONE;pay=(3,0,3) if v[1]=='c' else (2,0,2);add(B,s,r,pay,'analysis')
    # An uncertain width-one input chooses either a cheap or a more costly continuation.
    B=Build();x=B.loc('main','main.p');one=B.lit('main',1);cmp=B.s('main',['prim','compare',[x,one]]);init=B.lit('main',2);large=B.lit('main',8);le=B.s('main',['let',init,large]);small=B.lit('main',0);other=B.lit('main',3);site=B.s('main',['case_of',cmp,'order',[[0,le],[1,small]],other]);_,q=arithmetic('compare',1,1);add(B,site,0,sum3((4,0,4),q),'analysis',inp=1)
    # 3 plain calls with different arities; two ordered rule controls.
    for V in [(1,),(7,9),(2,4,8)]:
        B=Build();B.add('f',['p'+str(i+1) for i in range(len(V))]);B.root('f',B.loc('f','f.p'+str(len(V))));add(B,B.s('main',['call','f',[B.lit('main',v) for v in V]]),V[-1],(len(V)+3,0,len(V)+3),'call')
    for v in [C(1,EMPTY),3]:
        B=Build();B.add('f',['p']);B.rules('f',[([['con','c',1,[]]],B.lit('f',9))]);status='return' if v==C(1,EMPTY) else 'unmatched';add(B,B.s('main',['call','f',[B.lit('main',v)]]),9 if status=='return' else None,(4,0,4) if status=='return' else (3,0,3),'rule',status=status)
    for v in [1,1<<70]:
        B=Build();s=B.lit('main',v);r,q=arithmetic('add',v,v);add(B,B.s('main',['prim','add',[s,s]]),r,sum3((3,0,3),q),'repeat')
    for v in [0,1<<70]:
        B=Build();add(B,B.loc('main','main.p'),v,(2,0,2),'local',inp=v)
    assert len(rows)==88,len(rows)
    # 4 list length loops (constructor pattern, tuple payload carries head and tail).
    for k in [0,1,3,5]:
        B=Build();B.add('f',['p']);d='f';z=B.lit(d,0);u=B.loc(d,'f.r1.x');i=B.lit(d,1);tail=B.s(d,['get',u,i]);c=B.s(d,['call','f',[tail]]);one=B.lit(d,1);s=B.s(d,['prim','add',[c,one]]);B.rules(d,[([['con','c',0,[]]],z),([['con','c',1,[['var','x']]]],s)])
        pay=(1,0,1)
        for n in range(1,k+1):_,q=arithmetic('add',n-1,1);pay=sum3(pay,(7,0,5),q)
        add(B,B.s('main',['call','f',[B.loc('main','main.p')]]),k,sum3((3,0,3),pay),'list-loop',inp=chain(k,True))
    # 4 doubling accumulator loops; each recursion decrements chain length.
    for k in [0,1,3,5]:
        B=Build();B.add('f',['p','n']);d='f';z=B.loc(d,'f.r0.n');u=B.loc(d,'f.r1.x');x=B.loc(d,'f.r1.n');double=B.s(d,['prim','add',[x,x]]);s=B.s(d,['call','f',[u,double]]);B.rules(d,[([['con','c',0,[]],['var','n']],z),([['con','c',1,[['var','x']]],['var','n']],s)])
        pay=(1,0,1)
        for n in range(k):_,q=arithmetic('add',1<<n,1<<n);pay=sum3(pay,(4,0,4),q)
        add(B,B.s('main',['call','f',[B.loc('main','main.p'),B.lit('main',1)]]),1<<k,sum3((4,0,4),pay),'doubling',inp=chain(k))
    # 4 lexicographic nested loops; outer count and current inner, reset to J.
    for K,J in [(0,2),(1,0),(1,2),(2,2)]:
        B=Build();B.add('f',['o','i']);d='f';z=B.lit(d,0);x=B.loc(d,'f.r1.x');reset=B.lit(d,chain(J));r=B.s(d,['call','f',[x,reset]]);u=B.loc(d,'f.r2.x');outer=B.s(d,['case','c',1,u]);v=B.loc(d,'f.r2.y');c=B.s(d,['call','f',[outer,v]]);one=B.lit(d,1);s=B.s(d,['prim','add',[c,one]])
        B.rules(d,[([['con','c',0,[]],['var','a']],z),([['con','c',1,[['var','x']]],['con','c',0,[]]],r),([['con','c',1,[['var','x']]],['con','c',1,[['var','y']]]],s)])
        pay=(1,0,1);result=0
        for _ in range(K):
            pay=sum3(pay,(3,0,3))
            for _ in range(J):_,q=arithmetic('add',result,1);result+=1;pay=sum3(pay,(7,2,5),q)
        add(B,B.s('main',['call','f',[B.loc('main','main.p'),B.lit('main',chain(J))]]),K*J,sum3((4,0,4),pay),'nested-loop',inp=chain(K))
    assert len(rows)==100,len(rows);return rows
