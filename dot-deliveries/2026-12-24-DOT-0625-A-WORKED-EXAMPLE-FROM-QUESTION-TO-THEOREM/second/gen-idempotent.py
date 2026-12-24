from pathlib import Path
import json,sys
# Draft only; no executed or proved statement.
# Each syntax tree gets a fresh occurrence; no reuse between branches.
s={}; ctr=0
def node(k,*args):
 global ctr
 n=f's{ctr:02}';ctr+=1;s[n]=[k,*args];return n
def lit(v):return node('literal',v)
def p():return node('local','main.x')
def m():return node('get',p(),lit('zero'))
def e():return node('get',p(),lit('one'))
def op(o,a,b):return node('prim',o,[a,b])
def guard(a,b,ordn,then):return node('case_of',op('compare',a,b),'order',[[ordn,then]],lit('none'))
rem=node('get',op('divmod',op('mul',e(),e()),m()),lit('one'))
eq=op('compare',rem,e())
below=guard(e(),m(),0,eq)
above=guard(e(),lit('one'),2,below)
root=guard(node('length',p()),lit('two'),1,above)
d={'batch':'math625','start':'idempotent-draft','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'idempotent','scope':'serial-root','schedule':'no-external-interruption'},'pool':{'zero':0,'one':1,'two':2,'three':3,'six':6,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'certificate':['tuple',['six','three']]},'admissions':{'input':'certificate'},'offered':['input'],'grant':{'W':1000000,'C':1000000},'declarations':[],'program':{'entry':'main','definitions':{'main':{'parameters':['x'],'root':root,'sites':s}}},'selection':['main',eq,1],'builtin_pool':[]}
out=Path(sys.argv[1]);out.write_text(json.dumps(d,indent=2)+'\n')
