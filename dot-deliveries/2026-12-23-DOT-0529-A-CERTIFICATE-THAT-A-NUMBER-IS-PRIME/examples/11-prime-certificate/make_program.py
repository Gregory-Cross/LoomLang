"""Generate the actual edition-4 resolved program. No host primality check."""
import json,sys
from pathlib import Path
L=lambda x:('local',x)
C=lambda x:('literal',x)
P=lambda op,*a:('prim',op,a)
F=lambda d,*a:('call',d,a)
G=lambda v,i:('get',v,C(str(i)))
LEN=lambda v:('length',v)
LET=lambda x,a,b:('let',x,a,b)
def CASE(e,choice,*branches):return ('case_of',e,choice,branches)
T=C('true'); N=C('false')
def EQ(a,b):return CASE(P('compare',a,b),'order',N,T,N)
def LT(a,b):return CASE(P('compare',a,b),'order',T,N,N)
def IF(test,y,n=N):return CASE(test,'truth',n,y)
def AND(*args):
    r=T
    for a in reversed(args):r=IF(a,r)
    return r
def NOT(a):return IF(a,N,T)
Z=C('0'); O=C('1'); TWO=C('2')
def add(a,b=O):return P('add',a,b)
def sub(a,b=O):return P('sub',a,b)
def mul(a,b):return P('mul',a,b)
def div(a,b):return P('divmod',a,b)
def mod(a,b):return G(div(a,b),1)
def half(a):return P('shr',a,O)
def odd(a):return P('and',a,O)
def ls(*names):return [L(x) for x in names]
# Arithmetic loops are ordinary tail calls, final expression in each branch.
defs={}
def define(name,params,body):defs[name]=(params.split(),body)
# pow(base,e,n,acc): right-to-left square-and-multiply. e decreases to zero.
g,e,n,a=ls('g','e','n','a')
define('pow','g e n a',IF(EQ(e,Z),a,
    LET('b',IF(EQ(odd(e),O),mod(mul(a,g),n),a),
        LET('h',half(e),IF(EQ(L('h'),Z),L('b'),
            F('pow',mod(mul(g,g),n),L('h'),n,L('b')))))))
# remove exactly k copies q from residual; zero denotes failure (residual always positive).
r,q,k=ls('r','q','k')
define('strip','r q k',IF(EQ(k,Z),r,
    LET('d',div(r,q),
        IF(AND(EQ(G(L('d'),1),Z),LT(Z,G(L('d'),0))),
            F('strip',G(L('d'),0),q,sub(k)),Z))))
# rows(p,i,n,g,fs,j,prev,r): each row points into the already proved prefix.
p,i,n,g,fs,j,prev,r=ls('p','i','n','g','fs','j','prev','r')
row_next=IF(LT(Z,L('r1')),F('rows',p,i,n,g,fs,add(j),L('q'),L('r1')))
row_strip=LET('r1',F('strip',r,L('q'),L('k')),row_next)
row_test=IF(AND(EQ(G(L('d'),1),Z),NOT(EQ(F('pow',g,G(L('d'),0),n,O),O))),row_strip)
row_quotient=IF(AND(LT(prev,L('q')),LT(L('q'),n)),LET('d',div(sub(n),L('q')),row_test))
row_index=IF(AND(LT(L('ix'),i),LT(Z,L('k'))),LET('q',G(('get',p,L('ix')),0),row_quotient))
row_body=LET('f',('get',fs,j),IF(EQ(LEN(L('f')),TWO),LET('ix',G(L('f'),0),LET('k',G(L('f'),1),row_index))))
define('rows','p i n g fs j prev r',IF(EQ(j,LEN(fs)),EQ(r,O),row_body))
# node fields n,g,fs. rows visited only after full Lucas test.
p,i,v=ls('p','i','v')
define('node','p i v',
  IF(EQ(LEN(v),C('3')),
    LET('n',G(v,0),
      LET('g',G(v,1),
        LET('fs',G(v,2),
          IF(EQ(L('n'),TWO),
             AND(EQ(L('g'),O),EQ(LEN(L('fs')),Z)),
             IF(AND(LT(TWO,L('n')),LT(Z,L('g')),LT(L('g'),L('n')),
                    EQ(F('pow',L('g'),sub(L('n')),L('n'),O),O)),
                F('rows',p,i,L('n'),L('g'),L('fs'),Z,O,sub(L('n'))))))))))
# all nodes verified in ascending index order, not necessarily ascending n.
p,i,m=ls('p','i','m')
define('nodes','p i m',
    IF(EQ(i,m),T,IF(F('node',p,i,('get',p,i)),F('nodes',p,add(i),m))))
# top level binds requested n to last proof node.
x=L('x')
define('verify','x',
    IF(EQ(LEN(x),TWO),
      LET('n',G(x,0),LET('p',G(x,1),LET('m',LEN(L('p')),
        IF(AND(LT(Z,L('m')),EQ(L('n'),G(('get',L('p'),sub(L('m'))),0))),
           F('nodes',L('p'),Z,L('m'))))))))
# All typed semantic failed checks, including bare-none, map to not-shown.
define('check','x',LET('v',F('verify',x),F('answer',L('v'))))
def build():
    out={}
    for d,(params,e) in defs.items():
        sites={}
        def walk(a,env):
            s='s'+str(len(sites));sites[s]=None;op=a[0]
            def w(a):return walk(a,env)
            if op=='local':node=[op,env[a[1]]]
            elif op=='literal':node=list(a)
            elif op in ('call','prim'):node=[op,a[1],[w(x) for x in a[2]]]
            elif op=='get':node=[op,w(a[1]),w(a[2])]
            elif op=='length':node=[op,w(a[1])]
            elif op=='case_of':node=[op,w(a[1]),a[2],[[j,w(x)] for j,x in enumerate(a[3])],None]
            elif op=='let':node=[op,w(a[2]),walk(a[3],dict(env,**{a[1]:d+'.'+s}))]
            else:raise ValueError(a)
            sites[s]=node;return s
        root=walk(e,{x:d+'.'+x for x in params})
        out[d]={'parameters':params,'sites':sites,'root':root}
    out['answer']={'parameters':['v'],'sites':{'yes':['literal','yes'],'no':['literal','no']},'rules':[{'patterns':[['con','truth',1,[]]],'body':'yes'},{'patterns':[['var','ignored']],'body':'no'}]}
    return {'program':{'entry':'check','definitions':out},'declarations':[['prime',1],['not-shown',1]],'builtin_pool':['empty','none'],'pool':{**{str(i):i for i in range(4)},'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'true':['case','truth',2,1,'empty'],'false':['case','truth',2,0,'empty'],'yes':['case','prime',1,0,'empty'],'no':['case','not-shown',1,0,'empty']}}
if __name__=='__main__':
    Path(__file__).with_name('program.json').write_text(json.dumps(build(),separators=(',',':'))+'\n')
