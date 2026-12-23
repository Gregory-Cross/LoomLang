"""E3 constructor source. Compile a small lexical AST to ordinary E3 sites.
Only the constructor's algorithm is here; the verifier is a separate program.
"""
import json,sys
V=lambda x:('v',x)
N=lambda k:('n',k)
E=('empty',)
C=lambda f,*a:('call',f,a)
T=lambda *a:('tuple',a)
G=lambda a,i:('get',a,i)
L=lambda a:('length',a)
A=lambda a,b:('prim','add',a,b)
S=lambda a,b:('prim','sub',a,b)
Q=lambda a,b:('prim','compare',a,b)
B=lambda name,a,b:('let',name,a,b)
Ch=lambda subject,branches,otherwise:('case',subject,branches,otherwise)
Eq=lambda a,b,y,n:Ch(Q(a,b),[(1,y)],n)
zero,one,two=map(N,(0,1,2))
p=lambda *names:[V(n) for n in names]
D={}
def fun(name,params,body):D[name]=(params.split(),body)
# Multiply by 2^k (then Mersenne scale = 2^k-1).  No product primitive.
x,k=p('x','k')
fun('pow','x k',Eq(k,zero,x,C('pow',A(x,x),S(k,one))))
fun('scale','x k',S(C('pow',x,k),x))
# Point = (numerator, Mersenne exponent, predecessor-left flag).
p0,p1=p('p','q'); a,b,k,l=p('a','b','k','l')
fun('pcmp','p q',B('a',G(p0,zero),B('b',G(p1,zero),B('k',G(p0,one),B('l',G(p1,one),
    Eq(k,l,Q(a,b),Q(C('scale',a,l),C('scale',b,k))))))))
# Insert point into an ascending linked tuple list. Equal fractions have equal flags.
u,xs=p('u','xs');h,t=p('h','t')
fun('insert','u xs',Eq(L(xs),zero,T(u,E),B('h',G(xs,zero),B('t',G(xs,one),
    Ch(C('pcmp',u,h),[(2,T(h,C('insert',u,t)))],T(u,xs))))))
# Generate d-2^i for i=1,...,k-1; first of those has left predecessor.
k,d,r,z,flag,xs=p('k','d','r','z','flag','xs')
fun('more','k d r z flag xs',Eq(r,zero,xs,C('more',k,d,S(r,one),A(z,z),zero,
    C('insert',T(S(d,z),k,flag),xs))))
# O_1 = 1; O_2 = 1/3 repeated twice; O_k includes 1/(2^k-1) and k-1 remaining points.
k,xs=p('k','xs');d=V('d')
fun('part','k xs',Eq(k,one,C('insert',T(one,one,zero),xs),
    Eq(k,two,C('insert',T(one,two,one),C('insert',T(one,two,one),xs)),
       B('d',S(C('pow',one,k),one),C('more',k,d,S(k,one),two,one,C('insert',T(one,k,one),xs))))))
# Build sorted points and number of decreasing predecessor positions.
parts,i,n,xs,left,k,ys,delta=p('parts','i','n','xs','left','k','ys','delta')
fun('build','parts i n xs left',Eq(i,n,T(xs,left),
    B('k',G(parts,i),B('ys',C('part',k,xs),B('delta',Eq(k,one,zero,two),
       C('build',parts,A(i,one),n,ys,A(left,delta)))))))
# Read target points in ascending order.  Predecessors on left are L,L-1,...;
# those on right are L+1,L+2,..., exactly inverse of valley.
xs,l,r,h,t=p('xs','l','r','h','t')
fun('emit','xs l r',Eq(L(xs),zero,E,B('h',G(xs,zero),B('t',G(xs,one),
    Eq(G(h,two),one,T(l,C('emit',t,S(l,one),r)),T(r,C('emit',t,l,A(r,one))))))))
parts,b,l=p('p','b','l')
fun('d','p',B('b',C('build',parts,zero,L(parts),E,zero),B('l',G(b,one),C('emit',G(b,zero),l,A(l,one)))))

def compile_def(name,params,term):
    sites={};counter=0
    def put(e,env):
        nonlocal counter
        site='s'+str(counter);counter+=1;tag=e[0];a=e[1:]
        if tag=='v': row=['local',env[a[0]]]
        elif tag=='n': row=['literal','n'+str(a[0])]
        elif tag=='empty': row=['literal','e']
        elif tag=='call': row=['call',a[0],[put(x,env) for x in a[1]]]
        elif tag=='tuple': row=['tuple',[put(x,env) for x in a[0]]]
        elif tag=='get': row=['get',put(a[0],env),put(a[1],env)]
        elif tag=='length': row=['length',put(a[0],env)]
        elif tag=='prim': row=['prim',a[0],[put(a[1],env),put(a[2],env)]]
        elif tag=='let': row=['let',put(a[1],env),put(a[2],dict(env,**{a[0]:name+'.'+site}))]
        elif tag=='case': row=['case_of',put(a[0],env),'order',[[j,put(x,env)] for j,x in a[1]],None if a[2] is None else put(a[2],env)]
        else: raise ValueError(tag)
        sites[site]=row;return site
    root=put(term,{x:name+'.'+x for x in params})
    return dict(parameters=params,root=root,sites=sites)
def program():return {'entry':'d','definitions':{name:compile_def(name,*defn) for name,defn in D.items()}}
if __name__=='__main__':
    print(json.dumps(program(),sort_keys=True,separators=(',',':')))
