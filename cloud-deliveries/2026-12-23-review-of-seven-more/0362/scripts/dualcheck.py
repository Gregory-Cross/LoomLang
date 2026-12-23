"""Usage: dualcheck.py PRICE_DIR EV_DIR (reader/ beside price/). The author's optional dual.py on documents the evaluator refuses, and on 300 admitted ones."""
import sys,copy,collections,json,random
sys.path[:0]=[sys.argv[1],sys.argv[2]]
import gen,model,loomrun,dual,proposer
raw=lambda d:json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
C=collections.Counter(); ex={}
def E1(d): d['program']['definitions']['main']['sites']['zz']=['literal','k0']
def E2(d): d['pool']['dup']=['tuple',[]]
def E3(d): d['admission_mode']='program-choice-roots'
def E4(d): d['context']['schedule']={'selection':['main','nosite',1],'after':'hold','cause':'x'}
def E5(d): d['pool']['w']=['natural',3,'10']
def E6(d): d['program']['definitions']['main']['parameters']=['entry']
def E7(d): d['declarations'].append(['truth',2])
def E8(d): d['pool']['q']=['case','c',9,1,'k0']; d['builtin_pool'].append('q')
def E9(d): d['program']['definitions']['main']['sites']['zz']=['case','c',7,d['program']['definitions']['main']['root']]; d['program']['definitions']['main']['root']='zz'
def E10(d): d['program']['definitions']['un']={'parameters':[],'root':'a','sites':{'a':['call','un',[]]}}
def E11(d): s=d['program']['definitions']['main']; s['sites']['zz']=['prim','add',['zy','zx']]; s['sites']['zy']=['case_of','zw','c',[],'zv']; s['sites']['zw']=['literal','k1']; s['sites']['zv']=['literal','k0']; s['sites']['zx']=s['sites'][s['root']] if s['sites'][s['root']][0] in('literal','local') else ['literal','k0']; s['sites'].update({}); s['sites']={k:v for k,v in s['sites'].items() if k in('zz','zy','zx','zw','zv')}; s['root']='zz'
N={'none':None,'site off the tree':E1,'two labels one value':E2,'refused member':E3,'schedule on unknown site':E4,'natural width wrong':E5,'parameter named entry':E6,'built-in choice declared':E7,'stored count wrong':E8,'case number out of range':E9,'empty-argument call, never reached':E10,'analysis as operand (B14)':E11}
for s in range(30000,30300):
    base,_,g=gen.program(s)
    try: model.M(base,True).go()
    except model.Big: continue
    for n,f in N.items():
        d=copy.deepcopy(base)
        if f: f(d)
        b=raw(d); r=loomrun.run(b); ev='starts' if r['status'] in('return','failure','stop') else 'refused'
        for arm,mk in(('A',proposer.build_a),('B',proposer.build_b)):
            try: c=mk(b); t=dual.verify(b,c,arm)[0]; import checker_a,checker_b; u=(checker_a if arm=='A' else checker_b).verify(b,c)[0]
            except Exception as e: t=u='no certificate ('+type(e).__name__+')'
            C[n,'evaluator '+ev,arm,'checker '+u,'dual '+t]+=1
for k,v in sorted(C.items()): print(*k,v,sep=' | ')
