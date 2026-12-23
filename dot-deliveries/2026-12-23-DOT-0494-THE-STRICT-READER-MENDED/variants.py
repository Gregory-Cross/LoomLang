import json,copy,os
from panel import *
from compare import actual
import reader
def variant(c,j,pair):
 x=copy.deepcopy(base);x['start']=f'C{c}-{j}-{pair}';x['pool']['three']=j+3
 f=x['program']['definitions'];s=f['d']['sites'];g=x['grant'];p=x['pool']
 if c==2:x['rule_mode']='guard-free-first-match'
 elif c==3:del g['C']
 elif c==4:x['declarations']=[['a',j],['a',j]]
 elif c==5:x['declarations']={'X.Y':j}
 elif c==6:x=six(1);x['start']=f'C{c}-{j}-{pair}';x['pool']['three']=j+3
 elif c==7:p['bad']=['tuple',['bad']]
 elif c==8:x=six(6);x['pool']['bad'][3]=1;x['start']=f'C{c}-{j}-{pair}';x['pool']['three']=j+3
 elif c==9:f['g']={'parameters':['u','v'],'sites':{'n':['local','g.r0.z']},'rules':[{'patterns':[['var','z'],['var','z']],'body':'n'}]}
 elif c==10:x['selection'][2]=0
 elif c==11:
  f['g']={'parameters':['a'],'sites':{'n':['local','g.r0.v'],'sub':['literal','two'],'br':['literal','three'],'c':['case_of','sub','truth',[[0,'br']],None],'len':['length','c']},'rules':[{'patterns':[['var','v']],'body':'n'},{'patterns':[['var','v']],'body':'len'}]}
  # all-written branch coverage must be valid independently
  f['g']['sites']['fallback']=['literal','two'];f['g']['sites']['c'][4]='fallback'
  s['call']=['call','g',['l']];f['d']['root']='call'
 elif c==12:s.update(b=['literal','two'],e=['literal','three'],b2=['literal','two'],a=['case_of','l','truth',[[0,'b'],[0,'b2']],'e']);f['d']['root']='a'
 elif c==13:s['t']=['tuple',['l','l']];f['d']['root']='t'
 elif c==14:x=six(4);x['start']=f'C{c}-{j}-{pair}';x['pool']['three']=j+3
 elif c==15:x['admissions']={}
 elif c in (18,19):
  f['g']={'parameters':['a'],'sites':{},'rules':[]}
  if c==19:
   x['context']['descriptors']['profile']='a3a-pair'
   f['g']['sites']={'n':['local','g.r0.z']};f['g']['rules']=[{'patterns':[['var','z']],'body':'n'}]
 elif c==20:x['grant']={};x['admissions']={}
 else:raise ValueError(c)
 if pair:
  if c in (3,20):x['declarations']=[['option',2]]
  else:x['grant']={}
 return x
def norm(z):return z[:1] if z[0]=='taken' else z[:1] if z[0]=='refused' and z[1]!='multiple grounds' else z
if __name__=='__main__':
 for i in range(1,7):
  for o in ('ordinary','linked-exact'):
   x=six(i);z=reader.classify(dump(x),o);a=actual(x,o);print(json.dumps([f'six{i}',o,z,a,norm(z)==norm(a)]))
 for c in [2,3,4,5,6,7,8,9,10,11,12,13,14,15,18,19,20]:
  for pair in (0,1):
   for j in range(30):
    x=variant(c,j,pair);o='linked-exact' if c==10 or j%2 else 'ordinary';z=reader.classify(dump(x),o);a=actual(x,o);print(json.dumps([x['start'],o,z,a,norm(z)==norm(a)]))
