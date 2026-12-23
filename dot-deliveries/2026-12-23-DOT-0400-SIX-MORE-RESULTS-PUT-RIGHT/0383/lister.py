"""Bounded exact grammar, immutable tuple AST, de Bruijn variables."""
import functools,itertools
U=('length','tuple1','case0','case1','add*','sub*','compare*')
B=('tuple2','get','add','sub','compare')
A=('a0','a1','a01')
@functools.cache
def count(n,k=1):
    if n<=0:return 0
    if n==1:return 4+k
    return 7*count(n-1,k)+sum(5*count(i,k)*count(n-1-i,k)+count(i,k)*count(n-1-i,k+1) for i in range(1,n-1))+sum(count(i,k)*count(j,k+1)*(2*count(n-1-i-j,k)+count(n-1-i-j,k+1)) for i in range(1,n-2) for j in range(1,n-1-i))
@functools.cache
def tree(n,k=1):
    if n<=0:return ()
    if n==1:return tuple([('lit',i) for i in (0,1,2)]+[('empty',)]+[('var',i) for i in range(k)])
    a=[(op,x) for op in U for x in tree(n-1,k)]
    for i in range(1,n-1):
        j=n-1-i
        a += [(op,x,y) for op in B for x in tree(i,k) for y in tree(j,k)]
        a += [('let',x,y) for x in tree(i,k) for y in tree(j,k+1)]
    for i in range(1,n-2):
        for j in range(1,n-1-i):
            l=n-1-i-j
            a += [(op,x,y,z) for op in A for x in tree(i,k) for y in tree(j,k+1) for z in tree(l,k+(op=='a01'))]
    assert len(a)==count(n,k)==len(set(a));return tuple(a)
def roots(n):
    yield from tree(n)
    for op,c in [('call',2),('rule',2),('rules',3)]:
        for x in tree(n-c):yield (op,x)
def rootcount(n):return count(n)+2*count(n-2)+count(n-3)
def doc(ast,key,profile='a3b-pair'):
    defs={};pool={'z':0,'one':1,'two':2,'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
    def dfn(d,params):
        S={};defs[d]={'parameters':params,'sites':S}
        def enc(t,env):
            s='s'+str(len(S));S[s]=None;op=t[0]
            E=lambda x:enc(x,env)
            if op=='lit':n=['literal',['z','one','two'][t[1]]]
            elif op=='var':n=['local',env[t[1]]]
            elif op=='empty':n=['tuple',[]]
            elif op=='let':n=['let',E(t[1]),enc(t[2],[d+'.'+s]+env)]
            elif op=='length':n=['length',E(t[1])]
            elif op=='tuple1':n=['tuple',[E(t[1])]]
            elif op=='tuple2':n=['tuple',[E(t[1]),E(t[2])]]
            elif op in ('case0','case1','case2'):n=['case','c',int(op[-1]),E(t[1])]
            elif op in ('add','sub','compare'):n=['prim',op,[E(t[1]),E(t[2])]]
            elif op.endswith('*'):a=E(t[1]);n=['prim',op[:-1],[a,a]]
            elif op=='get':n=['get',E(t[1]),E(t[2])]
            elif op in A:
                subject=E(t[1]);b0=enc(t[2],[d+'.'+s+'.b0']+env)
                if op=='a01':b1=enc(t[3],[d+'.'+s+'.b1']+env);n=['case_of',subject,'c',[[0,b0],[1,b1]],None]
                else:n=['case_of',subject,'c',[[int(op[-1]),b0]],E(t[3])]
            elif op in ('call','rule','rules'):
                arg=E(t[1]);n=['call','f',[arg]];f=dfn('f',['p'])
                if op=='call':defs['f']['root']=f(('var',0),['f.p'])
                else:
                    rs=[{'patterns':[['con','c',0,[['var','x']]]],'body':f(('var',0),['f.r0.x'])}]
                    if op=='rules':rs.append({'patterns':[['var','x']],'body':f(('lit',1),['f.r1.x'])})
                    defs['f']['rules']=rs
            elif op=='unknown':n=['local','main.absent']
            else:raise ValueError(op)
            S[s]=n;return s
        return enc
    enc=dfn('main',['p']);defs['main']['root']=enc(ast,['main.p'])
    return {'batch':'dot0383','start':key,'context':{'admission':'K0','admission_map':'M0','build':'H0','descriptors':{'canonical':'E3','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':profile},'export':'b','program':key,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':'two'},'offered':['h'],'grant':{'W':10000,'C':10000},'declarations':[['c',2]],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':['empty','none']}
if __name__=='__main__':
    for n in range(1,7):
        print(n,rootcount(n),len(set(roots(n))) if rootcount(n)<=20000 else 'NOT LISTED')
