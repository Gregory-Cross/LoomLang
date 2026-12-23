import importlib.util,sys,json,copy,base64
from pathlib import Path
p=Path(__file__).resolve().parent/'r1-tests.py'
sp=importlib.util.spec_from_file_location('r1_tests',p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
D=p.parent
def docs(rule):
 main={'parameters':['p'],'root':'call','sites':{'call':['call','f',['a','b']],'a':['get','p0','i0'],'p0':['local','main.p'],'i0':['literal','zero'],'b':['get','p1','i1'],'p1':['local','main.p'],'i1':['literal','one']}}
 if rule:
  def head(a,b,r):return dict(patterns=[a,b],body=r)
  V,K=m.V,m.K
  f={'parameters':['a','b'],'rules':[head(K(0,V('x')),V('b'),'r0'),head(K(1,V('x')),K(0,V('y')),'r1'),head(K(1,V('x')),K(1,V('y')),'r2'),head(V('a'),V('b'),'r3')],'sites':{'r0':['literal','zero'],'r1':['literal','zero'],'r2':['local','f.r2.y'],'r3':['literal','none']}}
 else:
  f={'parameters':['a','b'],'root':'outer','sites':{'outer':['case_of','ar','option',[[0,'az'],[1,'inner']],None],'ar':['local','f.a'],'az':['literal','zero'],'inner':['case_of','br','option',[[0,'bz'],[1,'value']],None],'br':['local','f.b'],'bz':['literal','zero'],'value':['local','f.inner.b1']}}
 return dict(program=dict(entry='main',definitions=dict(main=main,f=f)),declarations=[],pool={'zero':0,'one':1,'empty':['tuple',[]],'none':['case','option',2,0,'empty']},builtin_pool=[])
def model():
 panel=[];summary=[]
 for tag,v,expected,save in [('both-one',(m.Case('option',1,7),m.Case('option',1,3)),'3',2),('one-zero',(m.Case('option',1,7),m.Case('option',0,4)),'0',2),('zero-short-circuit',(m.Case('option',0,4),9),'0',1),('second-wrong',(m.Case('option',1,7),5),'option.0(⟨⟩)',1),('first-wrong',(5,m.Case('option',1,7)),'option.0(⟨⟩)',0),('both-wrong',(5,7),'option.0(⟨⟩)',0)]:
  rr=[]
  for rule in (False,True):
   key='two-level-'+tag+('-rules'if rule else '-branches')
   s=m.start(docs(rule),v,key,grant=(100,100))
   val,price,err,fb=m.modelstart(s);assert err is None and val==expected
   rr.append(price)
   for obs in ('ordinary','linked-exact'):
    panel.append(dict(key=key+'-'+obs,cohort='new-control',observer=obs,input_b64=base64.b64encode(m.enc(s)).decode(),expect=dict(status=0,paid=price[:2],projection={'result':int(val)if val.isdigit()else val},selections=None,extra={})))
  assert rr[0][0]-rr[1][0]==save and rr[0][1]==rr[1][1],tag
  summary.append(dict(tag=tag,expected=expected,price=rr,work_saved=save))
 (D/'R1-TWO-LEVEL-MODEL.jsonl').write_bytes(b''.join(m.enc(x)for x in summary))
 (D/'R1-TWO-LEVEL-PLAN.jsonl').write_bytes(b''.join(m.enc(x)for x in panel))
 print('model',len(summary),'native plan',len(panel))
def native():
 with (D/'R1-TWO-LEVEL-NATIVE.jsonl').open('x',buffering=1)as f:
  for a in map(json.loads,(D/'R1-TWO-LEVEL-PLAN.jsonl').read_text().splitlines()):
   got,raw,err=m.native(a);f.write(m.enc(got).decode());print(got['key'],got['match'],flush=True)
if __name__=='__main__':model()if sys.argv[1]=='model'else native()
