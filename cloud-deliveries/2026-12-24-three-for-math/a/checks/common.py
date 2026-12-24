import sys,os,json,subprocess,tempfile,importlib.util
S=os.environ['S']
def shelf():
    """run.py of the base with the new kind put in"""
    t=open(S+'/base/examples/run.py').read(); a="    raise ValueError('unknown example kind')"
    assert t.count(a)==1
    t=t.replace(a,open(S+'/A/adapter.py').read()+a).replace('import argparse\n','import argparse\nfrom fractions import Fraction\nfrom math import lcm\n',1)
    m=type(sys)('shelfrun'); m.__file__=S+'/base/examples/run.py'; exec(compile(t,'run.py','exec'),m.__dict__); return m
R=shelf(); P=json.load(open(S+'/A/program.json')); EV=S+'/loom-linux/evaluator'
def go(doc,b,timeout=60):
    p=subprocess.run(['timeout',str(timeout),EV,doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True)
    ls=p.stdout.splitlines()
    if p.returncode or not ls: return ('exit',p.returncode,p.stderr[:200]),None,len(p.stdout)
    d=json.loads(ls[-1])
    if d.get('kind')!='public-projection': return ('?',d),None,len(p.stdout)
    pr=d['projection'];end=next(pr[k] if k=='result' else (k,pr[k]) for k in('result','stop','failure') if k in pr)
    return end,json.loads(ls[-2]).get('committed_pair'),len(p.stdout)
def mine(data,W=10**9,C=10**9,prog=None):
    doc,b,claim=R.make_start(prog or P,'inequalities',{'data':data,'grant':{'W':W,'C':C}},'a4-pair')
    return go(doc,b)+(claim,)
def raw(value,W=10**9,C=10**9,prog=None):
    """any input value, not through the adapter"""
    old=R.adapt; R.adapt=lambda k,x:(value,None)
    try: doc,b,_=R.make_start(prog or P,'value',{'data':0,'grant':{'W':W,'C':C}},'a4-pair')
    finally: R.adapt=old
    return go(doc,b)
