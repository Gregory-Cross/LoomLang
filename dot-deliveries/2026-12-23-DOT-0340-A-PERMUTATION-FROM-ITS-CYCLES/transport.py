"""Shared wire transport only: interns admitted literal data, never computes witnesses or checks.
"""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent
PROGRAMS={k:json.loads((ROOT/name).read_text()) for k,name in [('constructor','CONSTRUCTOR.json'),('checker','CHECKER.json')]}
def make_doc(which,value,key,W=10_000_000,C=10_000_000):
    pool={'e':['tuple',[]],'none':['case','option',2,0,'e'],'yes':['case','truth',2,1,'e'],'no':['case','truth',2,0,'e'],'n0':0,'n1':1,'n2':2}
    def intern(x):
        if type(x) is int:
            assert x>=0;k='n'+str(x);pool[k]=x;return k
        assert isinstance(x,(list,tuple)),repr(x)
        fields=[intern(y) for y in x];v=['tuple',fields]
        for k,r in pool.items():
            if r==v:return k
        k='t'+str(len(pool));pool[k]=v;return k
    r=intern(value)
    return {'admissions':{'h':r},'batch':'DOT0340-'+which,'builtin_pool':['e','none'],
      'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P-'+which,'schedule':'no-external-interruption','scope':'serial-root'},
      'declarations':[],'grant':{'C':C,'W':W},'offered':['h'],'pool':pool,'program':PROGRAMS[which],
      'selection':['d','entry',1],'start':key}
def bytes_doc(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def digest(data):return hashlib.sha256(data).hexdigest()
