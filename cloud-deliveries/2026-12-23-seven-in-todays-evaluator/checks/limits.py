"""limits.py EVALUATOR IMAGE_WITH_BOUND_40 : what a paid result beyond the build does. The second image differs in digits_bound only."""
import sys,json,subprocess
ev,low=sys.argv[1:3]
def run(e,op,x,y,grant,sch='no-external-interruption'):
    nat=lambda v:['natural',v.bit_length() or 1,bin(v)[2:][::-1]]
    d={'admissions':{'h':'x'},'batch':'L','builtin_pool':[],'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':sch,'scope':'serial-root'},'declarations':[],'grant':grant,'offered':['h'],'pool':{'x':nat(x),'y':nat(y)},'program':{'definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['prim',op,['a','b']],'a':['literal','x'],'b':['literal','y']}}},'entry':'d'},'selection':['d','r',1],'start':'s'}
    b=json.dumps(d).encode(); p=subprocess.run([e,'L/s','ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=30)
    L=p.stdout.decode().splitlines(); pr=json.loads(L[-1]).get('projection') if L else None
    return p.returncode,len(L),pr and (pr.get('stop') or 'result'),p.stderr.decode().strip()
G={'W':10**9,'C':10**9}; H=lambda a:{'selection':['d','r',1],'after':a,'cause':'k'}; bad=0
def want(name,got,code,end,err):
    global bad; ok=got[0]==code and (code==4 or got[2]==end) and (err in got[3] if err else not got[3]); bad+=not ok; print('ok  ' if ok else 'WRONG',name,got)
m='binary digits, and it forms at most 40'
want('shl, 40 digits',run(low,'shl',1,39,G),0,'result','')
want('shl, 41 digits',run(low,'shl',1,40,G),4,None,'has 41 '+m)
want('mul, 40 digits',run(low,'mul',2**20-1,2**20-3,G),0,'result','')
want('mul, 41 digits',run(low,'mul',2**20,2**20+3,G),4,None,'has 41 '+m)
want('mul by 0',run(low,'mul',2**60,0,G),0,'result',''); want('0 shifted',run(low,'shl',0,60,G),0,'result','')
want('add, 42 digits: no limit there',run(low,'add',2**41-1,1,G),0,'result','')
for op,x,y in(('mul',2**20,2**20+3),('shl',1,40)):
    want(op+' stop at hold comes first',run(low,op,x,y,G,H('hold')),0,{'cause':'k'},'')
    want(op+' stop after commit is not reached',run(low,op,x,y,G,H('commit')),4,None,'has 41 '+m)
    want(op+' construction refused first',run(low,op,x,y,{'W':10**9,'C':40}),0,{'axis':'construction'},'')
    want(op+' work refused first',run(low,op,x,y,{'W':20,'C':90}),0,{'axis':'work'},'')
want('real bound, 1 by 2^24-1',run(ev,'shl',1,2**24-1,G),4,None,'has 16777216 binary digits, and it forms at most 8000000')
want('real bound, 1 by 8000000',run(ev,'shl',1,8000000,G),4,None,'has 8000001 binary digits')
print('wrong',bad); sys.exit(bool(bad))
