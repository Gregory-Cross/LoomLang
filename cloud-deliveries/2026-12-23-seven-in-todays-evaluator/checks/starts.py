"""starts.py EVALUATOR OUT : makes the kept starts of the seven operations. Each is run once with plenty; its grant is then set by what
that run paid. Letters: F funds the root exactly, W and C one unit less of work or construction, WC both, Z none of either left at the root,
Q and Y a stop before the quote, H at hold, M after commit, HC a stop at hold that a short construction forestalls."""
import json,subprocess,sys
ev,out=sys.argv[1:3]; big={'W':10**9,'C':10**9}; L=[]
def nat(v): s=bin(v)[2:]; return ['natural',len(s),s[::-1]]
def doc(name,sites,pool,grant=big,schedule='no-external-interruption',defs=None,sel=('d','r',1),inp=None,builtin=(),root='r'):
    return {'admissions':{'h':inp or next(iter(pool))},'batch':'S7','builtin_pool':list(builtin),'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':schedule,'scope':'serial-root'},
     'declarations':[],'grant':grant,'offered':['h'],'pool':pool,'program':{'definitions':{'d':{'parameters':['p'],'root':root,'sites':sites},**(defs or {})},'entry':'d'},'selection':list(sel),'start':name}
D=lambda d:json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def run(d,o='ordinary'):
    b=D(d).encode(); return subprocess.run([ev,d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=30)
def events(d):
    p=run(d); assert p.returncode==0,(d['start'],p.stderr); return [e for e in map(json.loads,p.stdout.splitlines()) if e.get('kind')=='private-event']
def stop(after,at=('d','r',1)): return {'selection':list(at),'after':after,'cause':'halt'}
def add(d): L.append(D(d))
def every(name,sites,pool,which,**k):
    e=[x for x in events(doc(name,sites,pool,**k)) if (x['definition'],x['occurrence'])==('d','r')][0]; T=e['committed_pair']; w,c=e['event_debit']
    G={'F':T,'W':[T[0]-1,T[1]],'C':[T[0],T[1]-1],'WC':[T[0]-1,T[1]-1],'Z':[T[0]-w,T[1]-c]}
    for x in which.split():
        if x in('C','WC') and c==0: continue
        if x in G: add(doc(name+'-'+x,sites,pool,{'W':G[x][0],'C':G[x][1]},**k))
        else:
            g=G['C'] if x=='HC' else T
            if x=='HC' and c==0: continue
            add(doc(name+'-'+x,sites,pool,{'W':g[0],'C':g[1]},stop({'Y':'before-quote','H':'hold','HC':'hold','M':'commit'}[x]),**k))
ALL='F W C WC Z Y H HC M'
def two(op,x,y,which,tag):
    pool={'x':nat(x) if x>9 else x}; b='x'
    if y!=x: pool['y']=nat(y) if y>9 else y; b='y'
    every(f'{op}-{tag}',{'r':['prim',op,['a','b']],'a':['local','d.p'],'b':['literal',b]},pool,which)
OPS='mul divmod shl shr and or xor'.split(); W=1<<64
for op in OPS:
    sh=op[:2]=='sh'
    two(op,45,3 if sh else 6,ALL,'ordinary')
    for tag,x,y in(('0-0',0,0),('0-1',0,1),('1-0',1,0),('1-1',1,1),('0-y',0,5),('x-0',45,0),('equal',6,6)): two(op,x,y,'F W C',tag)
    for tag,x,y in((('31',(1<<31)-1,1),('32',1<<31,32),('33',(1<<32)+1,31),('64',W-1,64),('65',W+5,63)) if sh else (('31-32',(1<<31)-1,1<<31),('64-64',W-1,W-1),('65-64',W,W-1),('65-1',W+1,1),('64-65',W-1,W))): two(op,x,y,'F W C',tag)
two('divmod',5,45,ALL,'short'); two('divmod',45,0,ALL,'by-zero'); two('divmod',44,45,'F C','short-equal-width'); two('divmod',W-1,(1<<32)-1,'F','no-rest')
two('shr',45,45,ALL,'far'); two('shr',45,6,'F W C','near-edge'); two('shr',(1<<1503)+3,1024,'F','1504-1024'); two('and',10,5,'F','disjoint'); two('xor',43,45,'F','cancels-top'); two('sub',45,6,ALL,'ranges'); two('add',45,6,ALL,'ranges'); two('compare',45,43,'F W C Y H M','ranges'); two('compare',45,6,'F','no-ranges')
# the certificate: the same shift certified and priced, the ends of D
for x,y in((1,2),(2,4),(1,4),(2,16),(0,1<<70)):
    for w in(0,1,2,3,7,8):
        for c in(0,1,5,6): add(doc(f'cert-{x}-{y if y<99 else "2e70"}-{w}-{c}',{'r':['prim','shl',['a','b']],'a':['literal','x'],'b':['literal','y']},{'x':x,'y':nat(y) if y>9 else y},{'W':3+w,'C':c}))
# wrong kinds, each side and both
for op in OPS:
    for tag,a,b in(('left','t','x'),('right','x','t'),('both','t','c'),('none','n','x')):
        every(f'{op}-kind-{tag}',{'r':['prim',op,['a','b']],'a':['literal',a],'b':['literal',b]},{'x':5,'t':['tuple',['x']],'c':['case','order',3,1,'x'],'e':['tuple',[]],'n':['case','option',2,0,'e']},'F W Y H M' if tag=='left' else 'F')
# names: zero as a value, the standing zero, the parts of a division
g=lambda s,i,k:{k:['get',s,k+'i'],k+'i':['literal',i]}
S=lambda **k:k
for nm,pool in(('nil',{'x':12,'y':5,'one':1,'nil':0}),('bare',{'x':12,'y':5,'one':1})):
    two_=S(r=['tuple',['q','s','q2','s2']],q=['prim','divmod',['a','b']],a=['literal','x'],b=['literal','y'],s=['prim','sub',['a1','b1']],a1=['literal','y'],b1=['literal','x'],q2=['prim','divmod',['a2','s3']],a2=['literal','x'],s3=['prim','xor',['a3','b3']],a3=['literal','x'],b3=['literal','x'],s2=['prim','mul',['a4','b4']],a4=['literal','y'],b4=['literal','one'])
    every('names-'+nm,two_,pool,'F W C M')
    use=S(r=['let','z',"v"],z=['prim','divmod',['a','n']],a=['literal','x'],n=['prim','sub',['c','c']],c=['literal','x'],v=['prim','shl',['w','one']],w=['get','lz','i'],lz=['local','d.r'],i=['prim','sub',['c2','c2']],c2=['literal','x'],one=['literal','one'])
    add(doc('standing-zero-as-operand-'+nm,use,pool,sel=('d','v',1)))
    # both parts taken out after the tuple has gone; the parts as arguments of a rule-less call that jumps
    gcd={'g':{'parameters':['s','t'],'root':'k','sites':{'k':['case_of','cm','order',[[1,'end']],'go'],'cm':['prim','compare',['t1','z1']],'t1':['local','g.t'],'z1':['prim','sub',['t2','t2']],'t2':['local','g.t'],'end':['local','g.s'],'go':['call','g',['t3','rm']],'t3':['local','g.t'],'rm':['get','dv','one'],'dv':['prim','divmod',['s1','t4']],'s1':['local','g.s'],'t4':['local','g.t'],'one':['literal','one']}}}
    add(doc('euclid-'+nm,{'r':['call','g',['a','b']],'a':['literal','big'],'b':['literal','x']},{**pool,'big':nat(3*2**40*7+90)},defs=gcd))
add(doc('dividend-lives-in-the-pair',S(r=['let','z','v'],z=['prim','divmod',['a','n']],a=['prim','add',['x1','x1']],x1=['literal','x'],n=['prim','sub',['x1b','x1b']],x1b=['literal','x'],v=['prim','or',['w','y']],w=['get','lz','i'],lz=['local','d.r'],i=['literal','one'],y=['prim','mul',['w2','y2']],w2=['get','lz2','i2'],lz2=['local','d.r'],i2=['literal','one'],y2=['literal','y']),{'x':12,'y':5,'one':1},sel=('d','v',1)))
for a in('before-quote','hold','commit'): # a division between two formations: which numbers are taken
    add(doc('parts-stop-'+a,S(r=['tuple',['s','q','m']],s=['prim','add',['a','a']],a=['literal','x'],q=['prim','divmod',['a1','b']],a1=['literal','x'],b=['literal','y'],m=['prim','or',['a2','b2']],a2=['literal','x'],b2=['literal','y']),{'x':12,'y':5},schedule=stop(a,('d','q',1))))
# one child in both places
for op in OPS: add(doc(op+'-shared',{'r':['prim',op,['a','a']],'a':['prim','add',['b','b']],'b':['literal','x']},{'x':3}))
# beyond the build
for nm,y in(('limit-shl-2e24',1<<24),('limit-shl-8e6',8000000)): add(doc(nm,{'r':['prim','shl',['a','b']],'a':['literal','x'],'b':['literal','y']},{'x':1,'y':nat(y)}))
add(doc('limit-shl-0',{'r':['prim','shl',['a','b']],'a':['literal','x'],'b':['literal','y']},{'x':0,'y':nat(1<<24)}))
for a in('hold','before-quote'): add(doc('limit-shl-'+a,{'r':['prim','shl',['a','b']],'a':['literal','x'],'b':['literal','y']},{'x':1,'y':nat(1<<24)},schedule=stop(a)))
names=[json.loads(l)['start'] for l in L]; assert len(set(names))==len(names)
open(out,'w',encoding='utf-8').write('\n'.join(L)+'\n'); print(len(L),'starts')
