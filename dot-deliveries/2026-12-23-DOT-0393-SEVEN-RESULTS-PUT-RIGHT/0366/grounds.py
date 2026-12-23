"""Additional real receipt vocabulary controls; one ground where possible."""
import copy,json,pathlib,sys,resource
from collision import simple
from template import doc,encode
from capture import capture,sha
def cases():
 base=simple('definition','d')
 def d():return copy.deepcopy(base)
 q=d();q['grant'].pop('C');yield 'missing-required-grant',q
 q=d();q['selection']=['d','n',0];yield 'visit-zero',q
 q=d();q['selection']=['d','missing',1];yield 'unknown-occurrence',q
 q=doc();q['selection']=['ZZTopSafe','ZZSiteSafe',1];yield 'structural-selection',q
 q=d();q['offered']=['absent'];yield 'unadmitted-handle',q
 q=d();q['declarations']=[['option',2]];yield 'built-in-choice-redeclared',q
 q=d();q['declarations']=[['unused',2],['unused',2]];yield 'duplicate-choice-declaration',q
 q=d();q['pool']['badcase']=['case','missing',1,0,'e'];q['admissions']['h']='badcase';yield 'choice-descriptor-outside-program',q
 q=d();q['declarations']=[['c',2]];q['pool']['badcase']=['case','c',2,2,'e'];q['admissions']['h']='badcase';yield 'root-case-number-out-of-range',q
 for x,c,j in [('undeclared-choice','missing',0),('case-number-out-of-range','c',2)]:
  q=d();q['declarations']=[['c',2]];z=q['program']['definitions']['d'];z['sites']['mk']=['case',c,j,'n'];z['root']='mk';yield x,q
 for x,c,arms,els in [('undeclared-analysis-choice','missing',[],True),('duplicate-branch-number','c',[0,0],True),('branch-number-out-of-range','c',[2],True),('incomplete-case-coverage','c',[0],False)]:
  q=d();q['declarations']=[['c',2]];z=q['program']['definitions']['d'];aa=[]
  for i,j in enumerate(arms):k='b'+str(i);z['sites'][k]=['literal','v'];aa.append([j,k])
  if els:z['sites']['elseSite']=['literal','v']
  z['sites']['a']=['case_of','n',c,aa,'elseSite' if els else None];z['root']='a';yield x,q
 for x,params,patterns in [('empty-rule-definition',['q'],None),('rule-head-arity',['q'],[]),('duplicate-pattern-variable',['q','r'],[['var','x'],['var','x']]),('undeclared-pattern-choice',['q'],[['con','missing',0,[]]]),('pattern-alternative-out-of-range',['q'],[['con','c',2,[]]])]:
  q=d();q['declarations']=[['c',2]];z={'parameters':params,'sites':{} if patterns is None else {'bodySite':['literal','v']},'rules':[] if patterns is None else [{'patterns':patterns,'body':'bodySite'}]};q['program']['definitions']['f']=z;yield x,q
 for phase in ('before-quote','hold','commit'):
  q=doc();q['context']['schedule']={'selection':['ZZTopSafe','ZZCall',1],'after':phase,'cause':'chosen-cause'};yield 'host-'+phase,q
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));exe=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]);out.mkdir(exist_ok=True)
 assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 for name,d in cases():
  d['start']=name
  b=encode(d)
  for obs in ('ordinary','linked-exact'):
   z,r,e=capture(exe,b,d['batch']+'/'+d['start'],obs);f=name+'-'+obs
   (out/(f+'.jsonl')).write_bytes(r);(out/(f+'.json')).write_bytes(b);(out/(f+'.stderr')).write_bytes(e)
   try:
    rows=[json.loads(x)for x in r.splitlines()];reports=[x['report']['cause']for x in rows if x.get('kind')=='pre-entry']
   except Exception:reports=[]
   print(json.dumps({'control':name,'observer':obs,**z,'reports':reports,'diagnostic':e.decode(errors='replace')[:400]},separators=(',',':')))
