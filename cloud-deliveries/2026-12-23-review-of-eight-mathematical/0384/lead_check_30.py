from e3 import *
# loop(n,k,acc): n=0 -> acc ; else loop(n-1,k,acc+e(k)),  e = get(<k>... ) : own example: e = length(k) (k a tuple)
def prog(new):
    C=['case_of','t','order',[[1,'ret']],'go']; 
    s={'root0':C,'t':['prim','compare',['n1','z']],'n1':['local','f.n'],'z':['literal','0'],'ret':['local','f.a'],
       'go':['call','f',['sub','k2','add']+(['w2'] if new else [])],'sub':['prim','sub',['n2','o']],'n2':['local','f.n'],'o':['literal','1'],'k2':['local','f.k'],
       'add':['prim','add',['a1','e']],'a1':['local','f.a']}
    if new: s['e']=['local','f.w']; s['w2']=['local','f.w']
    else: s['e']=['length','k3']; s['k3']=['local','f.k']
    m={'r':['call','f',['g','k','z']+(['e'] if new else [])],'g':['get','p1','z1'],'p1':['local','m.p'],'z1':['literal','0'],'k':['get','p2','o1'],'p2':['local','m.p'],'o1':['literal','1'],'z':['literal','0']}
    if new: m['e']=['length','k9']; m['k9']=['get','p3','o3']; m['p3']=['local','m.p']; m['o3']=['literal','1']
    return {'entry':'m','definitions':{'m':{'parameters':['p'],'root':'r','sites':m},'f':{'parameters':['n','k','a']+(['w'] if new else []),'root':'root0','sites':s}}}
pool={'0':0,'1':1}
for n in range(0,6):
    r=[native(start(prog(x),pool,[],(n,(3,4,5)),10**6,10**6)) for x in (0,1)]
    q=1+1+2; # read k + length(3 fields): work 1+(1+2)=4, construction 2
    print(n,r[0][:4],r[1][:4],'saved W',r[0][2]-r[1][2],'C',r[0][3]-r[1][3],'| row 30: W',(n-1)*4-(2*n-1),'C',(n-1)*2)
