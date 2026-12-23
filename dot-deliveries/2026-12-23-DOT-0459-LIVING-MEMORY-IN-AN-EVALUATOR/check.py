import collections,json,sys,importlib.util, pathlib
from model import Eval

def convert(d):
 defs={}
 for name,z in d['defs'].items():
  sites={};out={'parameters':z['params'],'sites':sites}
  defs[name]=out
  def rec(s,env):
   a=z['sites'][s];t=a[0]
   if t=='local':sites[s]=[t,env[a[1]]]
   elif t=='let':
    rec(a[2],env);rec(a[3],{**env,a[1]:name+'.'+s});sites[s]=[t,a[2],a[3]]
   elif t=='analysis':
    rec(a[1],env);arms=[]
    for j,(choice,n,b) in enumerate(a[3]):
     rec(b,{**env,n:name+'.'+s+'.b'+str(j)});arms.append([choice,b])
    if a[4] is not None:rec(a[4],env)
    sites[s]=['case_of',a[1],a[2],arms,a[4]]
   else:
    for x in Eval.children(None,a):rec(x,env)
    sites[s]=a
  if 'root' in z:
   out['root']=z['root'];rec(z['root'],{k:name+'.'+k for k in z['params']})
  else:
   out['rules']=[]
   for i,r in enumerate(z['rules']):
    env={}
    def pat(p):
     if p[0]=='var':env[p[1]]=name+'.r'+str(i)+'.'+p[1];return p
     return ['con',p[1],p[2],[] if p[3] is None else [pat(p[3])]]
    patterns=[pat(p) for p in r['patterns']];rec(r['body'],env);out['rules'].append({'patterns':patterns,'body':r['body']})
 pool={k:v if isinstance(v,int) or v[0]=='tuple' else ['case',v[1],3,v[2],v[3]] for k,v in d['pool'].items()}
 return {'pool':pool,'program':{'definitions':defs,'entry':d['entry']},'admissions':{'off':d['arg']},'offered':['off'],'grant':{'W':d['W'],'C':d['C'],'L':10**9}}
def projection(x):
 ev=[]
 for e in x['events']:
  s=e['site'][:];s[1]='$entry' if s[1]=='entry' else s[1]
  ev.append([s,e['row'],e['operands'],e['quote'],e['outcome'],e.get('result')])
 return [x['outcome'],x['value'],x['peak'],x['paid'],ev]

def main():
 oldpath=next(pathlib.Path('../inputs/dot-deliveries').glob('*0344*/model.py'))
 spec=importlib.util.spec_from_file_location('old',oldpath);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 results=collections.Counter()
 for line in open('draws.jsonl'):
  d=json.loads(line);d.update(W=10000,C=10000,L=None)
  a=Eval(d).run();b=old.Model(convert(d)).run()
  results['no_limit_total']+=1
  if projection(a)!=projection(b):results['no_limit_different']+=1;print('difference',d['id'],a['outcome'],b['outcome'],a['peak'],b['peak'],a['paid'],b['paid'])
  if a['outcome']=='return':
   results['returned']+=1
   peak=a['peak'];p=a['paid']
   at=Eval({**d,'L':peak,'W':p[0],'C':p[1]}).run();below=Eval({**d,'L':peak-1,'W':p[0],'C':p[1]}).run()
   results['exact_peak_return']+=at==a
   results['one_less_live']+=below['outcome']=='live'
 print(dict(results))
if __name__=='__main__':main()
