"""A second E3 program. This file imports no constructor or representation code.
Input is tuple (flat partition, flat permutation). Only literal truth.1 accepts.
The ranking/sign-point construction is not used anywhere in this checker.
"""
import json
# Independent expression representation: dictionaries with lexical names.
def e(tag,*args):return {'tag':tag,'args':args}
def ref(x):return e('read',x)
def literal(x):return e('literal',x)
def call(f,*xs):return e('apply',f,xs)
def pair(x,y):return e('tuple',(x,y))
def get(x,i):return e('get',x,i)
def size(x):return e('length',x)
def plus(a,b):return e('binary','add',a,b)
def minus(a,b):return e('binary','sub',a,b)
def cmp(a,b):return e('binary','compare',a,b)
def let(x,init,body):return e('bind',x,init,body)
def branch(subject,arms,default=None):return e('choice',subject,arms,default)
def eq(a,b,y,n):return branch(cmp(a,b),[(1,y)],n)
def gt(a,b,y,n):return branch(cmp(a,b),[(2,y)],n)
def lt(a,b,y,n):return branch(cmp(a,b),[(0,y)],n)
# To accept a natural/tuple, compare its natural header/result; foreign tags yield none, not accept.
def natural(x,body):return branch(cmp(x,literal('n0')),[],body)
Z,O,T=map(lambda n:literal('n'+str(n)),(0,1,2))
EMPTY=literal('e');NONE=literal('none');YES=literal('yes');NO=literal('no')
def refs(s):return [ref(x) for x in s.split()]
functions=[]
def define(name,params,body):functions.append((name,params.split(),body))
# Independently check every part positive and compute the input total.
ps,i,n,total,k=refs('ps i n total k')
define('partsum','ps i n total',eq(i,n,total,let('k',get(ps,i),
    gt(k,Z,call('partsum',ps,plus(i,O),n,plus(total,k)),NONE))))
# Compare a fixed value to each later value; equality detects duplicate; greater adds inversion.
w,n,x,j,s,y=refs('w n x j s y')
define('scan','w n x j s',eq(j,n,s,let('y',get(w,j),branch(cmp(x,y),[
    (0,call('scan',w,n,x,plus(j,O),s)),(1,NONE),(2,call('scan',w,n,x,plus(j,O),plus(s,O)))],None))))
# One-based descent weight i+1 at adjacent comparison; no final neighbour read.
w,n,x,j=refs('w n x j')
define('adj','w n x j',eq(j,n,Z,gt(x,get(w,j),j,Z)))
# Check range and uniqueness while accumulating independent inversion and descent sums.
w,n,i,iv,mj,x,s,j,dm=refs('w n i iv mj x s j dm')
define('stat','w n i iv mj',eq(i,n,pair(iv,mj),let('x',get(w,i),lt(x,O,NONE,gt(x,n,NONE,
    let('j',plus(i,O),let('s',call('scan',w,n,x,j,iv),natural(s,let('dm',call('adj',w,n,x,j),
    call('stat',w,n,j,s,plus(mj,dm)))))))))))
# Direct cycle traversal: representative iff no smaller label encountered. Bound by n even though
# permutation check already ensures closure. Return positive cycle length or zero for non-rep.
w,n,start,current,t,y,step=refs('w n start current t y step')
define('walk','w n start current t',eq(t,n,NONE,let('y',get(w,minus(current,O)),let('step',plus(t,O),
    lt(y,start,Z,eq(y,start,step,call('walk',w,n,start,y,step)))))))
# Gather each cycle length once, by its least label.  Linked list internal to this checker only.
w,n,i,acc,m=refs('w n i acc m')
advance=eq(m,Z,call('cyclens',w,n,plus(i,O),acc),call('cyclens',w,n,plus(i,O),pair(m,acc)))
define('cyclens','w n i acc',gt(i,n,acc,let('m',call('walk',w,n,i,i,Z),natural(m,advance))))
# Delete one matching occurrence, return none if absent; no reliance on constructor ordering.
m,xs,h,t,rest=refs('m xs h t rest')
define('erase','m xs',eq(size(xs),Z,NONE,let('h',get(xs,Z),let('t',get(xs,O),eq(m,h,t,
    let('rest',call('erase',m,t),natural(size(rest),pair(h,rest))))))))
ps,i,n,xs,rest=refs('ps i n xs rest')
define('consume','ps i n xs',eq(i,n,eq(size(xs),Z,YES,NO),let('rest',call('erase',get(ps,i),xs),
    natural(size(rest),call('consume',ps,plus(i,O),n,rest)))))
# Whole-input contract: shape 2, positive partition, same nonzero n, range/distinctness,
# inv=maj, consume precisely the multiset of cycle lengths.
p,ps,w,n,np,total,st,ls=refs('p ps w n np total st ls')
success=let('ls',call('cyclens',w,n,O,EMPTY),call('consume',ps,Z,np,ls))
stat_ok=eq(get(st,Z),get(st,O),success,NO)
total_ok=eq(total,n,let('st',call('stat',w,n,Z,Z,Z),stat_ok),NO)
n_ok=gt(n,Z,let('total',call('partsum',ps,Z,np,Z),total_ok),NO)
shape_ok=let('ps',get(p,Z),let('w',get(p,O),let('n',size(w),let('np',size(ps),n_ok))))
define('d','p',eq(size(p),T,shape_ok,NO))

class Encoder:
    def __init__(self, name, params):
        self.name=name;self.env={x:f'{name}.{x}' for x in params};self.sites={};self.id=0
    def node(self,x,env):
        k=f'o{self.id}';self.id+=1
        tag=x['tag']; a=x['args']; rec=lambda y:self.node(y,env)
        if tag=='read': row=['local',env[a[0]]]
        elif tag=='literal': row=['literal',a[0]]
        elif tag=='apply': row=['call',a[0],[rec(y) for y in a[1]]]
        elif tag=='tuple': row=['tuple',[rec(y) for y in a[0]]]
        elif tag=='get': row=['get',rec(a[0]),rec(a[1])]
        elif tag=='length': row=['length',rec(a[0])]
        elif tag=='binary': row=['prim',a[0],[rec(a[1]),rec(a[2])]]
        elif tag=='bind':
            left=rec(a[1]); new=env.copy();new[a[0]]=f'{self.name}.{k}'
            row=['let',left,self.node(a[2],new)]
        elif tag=='choice': row=['case_of',rec(a[0]),'order',[[n,rec(b)] for n,b in a[1]],None if a[2] is None else rec(a[2])]
        else: raise ValueError(tag)
        self.sites[k]=row;return k

def program():
    d={}
    for f,ps,x in functions:
        b=Encoder(f,ps);root=b.node(x,b.env);d[f]={'parameters':ps,'root':root,'sites':b.sites}
    return {'entry':'d','definitions':d}
if __name__=='__main__':print(json.dumps(program(),sort_keys=True,separators=(',',':')))
