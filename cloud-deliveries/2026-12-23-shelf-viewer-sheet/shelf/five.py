"""five.py SHELF EVALUATOR LOOM_JS : five own inputs per program through the shelf's own runner; ending against own oracle, price against main's second evaluator."""
import sys,json,subprocess,tempfile,hashlib,os;from pathlib import Path;from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent));from truth import *
shelf,ev,lj=map(os.path.abspath,sys.argv[1:4]);H=hashlib.sha256(open(ev,'rb').read()).hexdigest()
opt=lambda j,p:{'case':'option','number':j,'payload':p}
def P(n,**k): return {'question':{'n':n,'claim':'prime'},'evidence':{'proof':k.get('c') or pratt(n)}}
def D(n,s,t,E,d=None): x=walk_cert(n,s,t,E);return {'question':{'n':n,'s':s,'t':t,'edges':E,'claim':'distance','distance':dist(n,s,t,E) if d is None else d},'evidence':x}
def L(d,xy=None): a,p,x,y=pell_cf(d);x,y=xy or (x,y);return {'question':{'d':d,'claim':'plus','x':x,'y':y},'evidence':{'a0':a,'period':p}}
def G(n,E,rot): return {'question':{'n':n,'edges':E,'claim':'planar'},'evidence':planar_cert(n,E,rot)}
def EI(f,p,s): return {'question':{'coefficients':f,'claim':'eisenstein'},'evidence':{'prime':p,'shift':s}}
def MO(f,*r): return {'question':{'coefficients':f,'claim':'mod'},'evidence':{'rows':[{'prime':p,'factors':fs} for p,fs in r]}}
def C(Gm,n,d,w): return {'question':{'n':n,'G':Gm,'d':d,'claim':'plain'},'evidence':{'witness':[w,[sum(a*r[j] for a,r in zip(w,Gm))%2 for j in range(n)]],'lower':table(Gm,n)}}
K4=[[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]]
Y,N='SHOWN','NOT_SHOWN'
IN={'01':[(0,2),(1,3),(4,6),(1000,1002),(2**70,2**70+2)],'02':[(0,6),(5,6),(6,6),(7,7),(2**70,2**70)],
'03':[(1,1),(2,3),(4,10),(9,45),(20,210)],'04':[([7],7),([0,0],0),([2,4,2],8),([2**40,1],2**40+1),(list(range(12)),66)],
'05':[(opt(1,8),8),(opt(1,[1,2]),'⟨1,2⟩'),(5,0),([],0),({'case':'order','number':1,'payload':[]},0)],
'06':[([5,3],'truth.0(⟨⟩)'),([0,0],'truth.1(⟨⟩)'),([7,3],'truth.0(⟨⟩)'),([2**41,2**40],'truth.1(⟨⟩)'),([3,6],'truth.0(⟨⟩)')],
'07':[([[],0],'truth.1(⟨⟩)'),([[],1],'truth.0(⟨⟩)'),([[2,4,2],9],'truth.0(⟨⟩)'),([[1,1,1,1,1],5],'truth.1(⟨⟩)'),([[100],99],'truth.0(⟨⟩)')],
'08':[(P(2),Y),(P(13),Y),(P(8,c=pratt(7)),N),(P(9,c={'g':2,'factors':[{'q':2,'k':3,'t':4,'proof':{'leaf':True}}]}),N),(P(31),Y)],
'09':[(D(3,1,3,[[1,2,5],[2,3,-3],[1,3,4]]),Y),(D(2,1,1,[[1,2,1]]),Y),(D(3,1,3,[[1,2,5],[2,3,-3],[1,3,4]],3),'UNKNOWN'),(D(2,1,2,[[1,2,1],[2,1,-2]],-1),N),(D(4,1,4,[[1,2,1],[2,4,1],[1,3,1],[3,4,0],[4,4,0]]),Y)],
'10':[(L(3),Y),(L(3,(7,4)),N),(L(7),Y),(L(13),Y),(L(5,(4,2)),N)],
'11':[(G(1,[],[[]]),Y),(G(2,[],[[],[]]),Y),(G(2,[[0,1]],[[0],[1]]),Y),(G(4,K4,[[0,2,4],[1,8,6],[3,7,10],[5,11,9]]),Y),(G(4,[[0,1],[2,3]],[[0],[1],[2],[3]]),Y)],
'12':[(EI([4,0,1],2,0),'REJ'),(EI([-4,0,1],4,0),'REJ'),(EI([1,1,1],3,1),Y),(MO([1,1,1],(2,[[1,1,1]])),Y),(MO([1,0,0,0,1],(2,[[1,1]]*4),(3,[[2,1,1],[2,2,1]])),'REJ')],
'13':[(C([[1,1,0],[0,1,1]],3,2,[1,0]),Y),(C([[1,1,0],[0,1,1]],3,1,[1,0]),'REJ'),(C([[0,0,0]],3,3,[1]),'REJ'),(C([[1,1,1,1]],4,4,[1]),Y),(C([[1,0],[1,0]],2,1,[1,0]),Y)]}
def go(a):
    name,i,x,want=a
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'x.json';f.write_text(json.dumps({'data':x,'grant':{'W':10**6,'C':10**6}}))
        p=subprocess.run([sys.executable,'-B',shelf+'/run.py',name,'--evaluator',ev,'--sha256',H,'--lock',t+'/l','--input',str(f),'--records',t+'/r'],capture_output=True,text=True)
        if not p.stdout: return name,i,want,{'status':'REFUSED '+p.stderr.strip()[:100]},''
        return name,i,want,json.loads(p.stdout),(Path(t)/f'r/{name}-practice.start.json').read_text()
names=sorted(p.name for p in Path(shelf).iterdir() if p.is_dir())
with ThreadPoolExecutor(3) as ex: R=list(ex.map(go,[(n,i,x,w) for n in names for i,(x,w) in enumerate(IN[n[:2]])]))
js=subprocess.run(['node',str(Path(__file__).parent/'second.mjs'),lj],input='\n'.join(r[4] for r in R if r[4]),capture_output=True,text=True).stdout.splitlines();js=iter(map(json.loads,js))
bad=0
for n,i,w,r,s in R:
    j=next(js) if s else {}
    e=r.get('ending',{});m=r.get('meaning');val=str(e.get('result','')).replace(' ','')
    if int(n[:2])<=7: ok=val==str(w)
    else: ok=w is None or (m!=Y and m!='RETURNED' if w=='REJ' else m==w)
    second=j.get('paid')==[str(v) for v in r.get('paid',[])] and str(j.get('result','')).replace(' ','')==val if 'paid' in r else None
    bad+=not ok or second is False
    print(n,i+1,'want',str(w)[:28],'|',m,str(e)[:60],r.get('paid'),r.get('caps'),'| value',('OK' if ok else 'WRONG'),'| price by second evaluator',second,r['status'] if r['status']!='PRACTICE_NOT_COMPARED' else '')
print('faults',bad)
