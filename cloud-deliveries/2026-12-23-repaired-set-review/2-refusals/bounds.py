"""Limits that no document of the set reaches: length, framing, exact bounds. Usage: python3 -I bounds.py REF DOCUMENTS"""
import sys,subprocess,json
REF,D=sys.argv[1:]
b=open(D+'/a-let-of-a-call-counts-all-commits.json','rb').read()[:-1]
def go(label,data,num=None,key='v/1'):
    p=subprocess.run([REF,key,'ordinary','program-stdin',str(len(data)) if num is None else num],input=data,capture_output=True,timeout=60)
    print(json.dumps([label,p.returncode,p.stdout.count(b'\n'),p.stderr.decode(errors='replace').strip()[:160]]))
go('as it is',b); go('LF at the end',b+b'\n'); go('tab, CR, space, LF around',b' \t\r\n'+b+b' \t\r\n')
go('8,000,000 bytes with spaces',b+b' '*(8000000-len(b))); go('8,000,001 bytes',b+b' '*(8000001-len(b)))
go('number with a leading zero',b,'0'+str(len(b))); go('number one too small',b,str(len(b)-1)); go('number one too large',b,str(len(b)+1)); go('no bytes',b'')
T=json.loads(b)
def pool(n,refs):  # a tuple walk: refs children of a shared leaf
    d=json.loads(b); d['pool']={'i':1,'t':['tuple',['i']*n]}; d['admissions']={'h':'t'}; return json.dumps(d).encode()
go('99,999 slots: 100,000 visits',pool(99999,0)); go('100,000 slots: 100,001 visits',pool(100000,0))
def res(n,decl):
    d=json.loads(b); d['pool']={'i':1,'c':['case','z',1,0,'i'],'t':['tuple',['c']*n]}; d['builtin_pool']=['t']; return json.dumps(d).encode()
go('100,000 reserved grounds',res(100000,0)); go('100,001 reserved grounds',res(100001,0)); go('1 reserved ground',res(1,0))
def lab(n):
    d=json.loads(b); d['pool']={'i':1}; d['builtin_pool']=[]
    for k in range(n): d['pool']['n%d'%k]=k+2; d['builtin_pool'].append('n%d'%k)
    return json.dumps(d).encode()
go('100,000 reserved labels',lab(100000)); go('100,001 reserved labels',lab(100001))
