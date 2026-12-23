"""Educational finite table proof checker; uses sealed 0330 graph notation/meter."""
import base_checker as bc
from base_checker import Case,v,z,one,two,three,four,T,F,iff,order,gates,lets,f,fn,eq,le,lt,natok,inc,at,get,length,let,add,sub,choose,lit,cmp
# retain arithmetic comparisons only.
for key in list(bc.D):
    if key not in ('eq','le','lt','natok'):del bc.D[key]
def V(s):return v(s)
A,B,G,M,n,i,j,k,x,y,zv,p,q,r,s,t,c,a,b,g,w=map(V,'A B G M n i j k x y z p q r s t c a b g w'.split())
def mul(G,x,y):return get(get(G,x),y)
def gs(xs,ok=T):return gates(xs,ok)
def checklen(x,n):return eq(length(x),n)
# all values natural and < n
fn('vector','M n k i',order(cmp(i,k),gs([lt(at('M',i),n)],f('vector',M,n,k,inc(i))),T,F))
fn('distinctPrior','M x i',iff(eq(i,z),T,gs([iff(eq(get(M,sub(i,one)),x),F,T)],f('distinctPrior',M,x,sub(i,one)))))
fn('distinct','M n i',order(cmp(i,n),gs([f('distinctPrior',M,get(M,i),i)],f('distinct',M,n,inc(i))),T,F))
fn('rows','G n i',order(cmp(i,n),let('r',get(G,i),gs([checklen(r,n),f('vector',r,n,n,z)],f('rows',G,n,inc(i)))),T,F))
fn('ids','G M n i',order(cmp(i,n),let('x',get(M,i),gs([eq(mul(G,z,i),i),eq(mul(G,i,z),i),eq(mul(G,i,x),z),eq(mul(G,x,i),z)],f('ids',G,M,n,inc(i)))),T,F))
# associativity third argument ranges over all elements or the supplied distinct generators.
fn('assocK','G M n k i j t mode',order(cmp(t,k),let('x',iff(eq(V('mode'),z),t,get(M,t)),gs([eq(mul(G,mul(G,i,j),x),mul(G,i,mul(G,j,x)))],f('assocK',G,M,n,k,i,j,inc(t),V('mode')))),T,F))
fn('assocJ','G M n k i j mode',order(cmp(j,n),gs([f('assocK',G,M,n,k,i,j,z,V('mode'))],f('assocJ',G,M,n,k,i,inc(j),V('mode'))),T,F))
fn('assocI','G M n k i mode',order(cmp(i,n),gs([f('assocJ',G,M,n,k,i,z,V('mode'))],f('assocI',G,M,n,k,inc(i),V('mode'))),T,F))
# word rows (element, prior row index, generator-list index). first must be 0.
def el(w,i):return get(get(w,i),z)
fn('wordPrior','w x i',iff(eq(i,z),T,gs([iff(eq(el(w,sub(i,one)),x),F,T)],f('wordPrior',w,x,sub(i,one)))))
fn('wordRows','G M w n k i',order(cmp(i,n),
  let('r',get(w,i),gs([checklen(r,three)],lets([('x',get(r,z)),('p',get(r,one)),('q',get(r,two))],gs([lt(x,n),lt(p,i),lt(q,k),f('wordPrior',w,x,i),eq(mul(G,el(w,p),get(M,q)),x)],f('wordRows',G,M,w,n,k,inc(i)))))),T,F))
fn('words','G M w n k',gs([checklen(w,n),le(k,n),f('vector',M,n,k,z),f('distinct',M,k,z),checklen(get(w,z),three),eq(el(w,z),z),eq(get(get(w,z),one),z),eq(get(get(w,z),two),z)],f('wordRows',G,M,w,n,k,one)))
fn('group','A n mode',gs([checklen(A,four),lt(z,n)],lets([('G',get(A,z)),('M',get(A,one)),('g',get(A,two)),('w',get(A,three))],gs([checklen(G,n),f('rows',G,n,z),checklen(M,n),f('vector',M,n,n,z),f('ids',G,M,n,z)],
  iff(eq(V('mode'),z),f('assocI',G,g,n,n,z,z),let('k',length(g),gs([natok(k),f('words',G,g,w,n,k)],f('assocI',G,g,n,k,z,one))))))))
# map bijective and multiplication-preserving
fn('mapJ','A B M n i j',order(cmp(j,n),gs([eq(get(M,mul(A,i,j)),mul(B,get(M,i),get(M,j)))],f('mapJ',A,B,M,n,i,inc(j))),T,F))
fn('mapI','A B M n i',order(cmp(i,n),gs([f('mapJ',A,B,M,n,i,z)],f('mapI',A,B,M,n,inc(i))),T,F))
fn('iso','A B M n',gs([checklen(M,n),f('vector',M,n,n,z),f('distinct',M,n,z),f('mapI',A,B,M,n,z)],lit('isomorphic')))
# first return to identity at exactly k; no need to search other orders.
fn('power','G x k i y',let('r',mul(G,y,x),let('t',inc(i),iff(eq(r,z),eq(t,k),iff(lt(t,k),f('power',G,x,k,t,r),F)))))
fn('count','G n k i c',order(cmp(i,n),f('count',G,n,k,inc(i),iff(f('power',G,i,k,z,z),inc(c),c)),c,z))
fn('noniso','A B c n',gs([checklen(c,three)],lets([('k',get(c,z)),('x',get(c,one)),('y',get(c,two))],gs([lt(z,k),le(k,n),le(x,n),le(y,n),iff(eq(x,y),F,T),eq(f('count',A,n,k,z,z),x),eq(f('count',B,n,k,z,z),y)],lit('nonisomorphic')))))
fn('check','x',gs([checklen(x,four)],lets([('A',get(x,z)),('B',get(x,one)),('m',get(x,two)),('c',get(x,three)),('n',length(get(A,z)))],gs([lt(z,n),le(V('m'),one),f('group',A,n,V('m')),f('group',B,n,V('m'))],
    choose(c,'claim',('a',f('iso',get(A,z),get(B,z),a,n)),('b',f('noniso',get(A,z),get(B,z),b,n)))))))
# B14 live operand rule: use identity call around direct case analysis, recursively.
fn('identity','x',x)
def transport(e):
    op,*a=e
    def wrap(v):
        t=v
        while t[0]=='let':t=t[3]
        return f('identity',v) if t[0]=='case_of' else v
    if op in ('local','literal'):return e
    if op=='call':return op,a[0],tuple(map(transport,a[1]))
    if op=='tuple':return op,tuple(map(transport,a[0]))
    if op=='case_of':return op,transport(a[0]),a[1],tuple((x,transport(b)) for x,b in a[2])
    if op=='let':return op,a[0],transport(a[1]),transport(a[2])
    if op=='prim':return op,a[0],wrap(transport(a[1])),wrap(transport(a[2]))
    if op in ('get','length'):return op,*[wrap(transport(x)) for x in a]
    raise ValueError(op)
for name,(ps,b) in list(bc.D.items()):bc.D[name]=ps,transport(b)
bc.PROGRAM=bc.compile_program()
bc.CONSTANTS={k:v for k,v in bc.CONSTANTS.items() if k not in ('largest','no-complete')}
ISO=Case('isomorphic',0,());NON=Case('nonisomorphic',0,())
bc.CONSTANTS.update(isomorphic=ISO,nonisomorphic=NON)
bc.DECL={'claim':2,'isomorphic':1,'nonisomorphic':1,'option':2,'truth':2,'order':3}
def document(x,id):
    d=bc.document(x,id,{'W':10_000_000,'C':10_000_000});d['batch']='DOT0346';d['context']['program']='group-certificate';return d
class Model(bc.PaperModel):
    def charge(self,*a):
        if self.count>=300000:raise RuntimeError('event-cap')
        return super().charge(*a)
def verdict(v):return 'iso' if v==ISO else 'noniso' if v==NON else 'refused'
