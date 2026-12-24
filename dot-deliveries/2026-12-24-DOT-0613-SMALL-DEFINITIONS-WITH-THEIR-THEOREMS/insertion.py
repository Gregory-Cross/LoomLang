"""Check exact original source graph preservation and fresh local binder prefixes."""
import json,copy
from pathlib import Path
from drawer import install,NAMES,intern
from native import empty
def check(before,after,name):
 assert before['program']['entry']==after['program']['entry']
 assert before['declarations']==after['declarations'] and before['builtin_pool']==after['builtin_pool']
 old=before['program']['definitions'];new=after['program']['definitions']
 assert name not in old and set(new)==set(old)|{name}
 assert all(old[k]==new[k] for k in old)
 assert all(after['pool'][k]==v for k,v in before['pool'].items())
 D=new[name]
 for row in D['sites'].values():
  if row[0]=='local':assert row[1].split('.')[0]==name and row[1].split('.')[1] in D['parameters']
  assert row[0]!='call'
def exercise(p):
 d=p
 for k in NAMES:
  a,n=install(d,k);check(d,a,n);d=a
  a,n=install(d,k);check(d,a,n);assert n!=k;d=a
 return d
if __name__=='__main__':
 import sys
 p=json.loads(Path(sys.argv[1]).read_text())
 exercise(p);exercise(empty());print('40 sequential insertion checks pass, original contexts preserved')
 before=empty();before['program']['definitions']['bit']={'parameters':['x'],'root':'s0','sites':{'s0':['local','bit.x']}}
 after,n=install(before,'bit')
 for i in range(2):
  a=copy.deepcopy(after)
  if i==0:a['program']['definitions']['bit']=copy.deepcopy(a['program']['definitions'][n])
  else:
   for x in a['program']['definitions'][n]['sites'].values():
    if x[0]=='local':x[1]=x[1].replace(n+'.','bit.',1);break
  try:check(before,a,n)
  except AssertionError:print('mutation',i,'caught')
  else:raise AssertionError('mutation survived')
