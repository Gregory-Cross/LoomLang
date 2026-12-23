"""Aimed valid raw collision controls, plus ambiguous written binder ID."""
import json,pathlib,sys,resource
from capture import capture,strict_lines,sha
from template import encode
def simple(role,name):
 top=name if role=='definition' else 'd'
 pool={'e':['tuple',[]],'none':['case','option',2,0,'e'],'v':7}
 decl=[];off='v'
 if role=='choice':decl=[[name,2]];pool['vcase']=['case',name,2,0,'e'];off='vcase'
 return {'batch':'DOT0366','start':'collision','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':off},'offered':['h'],'builtin_pool':['e','none'],'grant':{'W':10,'C':10},'declarations':decl,'program':{'entry':top,'definitions':{top:{'parameters':['p'],'root':'n','sites':{'n':['local',top+'.p']}}}},'selection':[top,'n',1]}
def ambiguous(fix):
 d=simple('choice','a');d['start']='binder-'+('fixed' if fix else 'ambiguous')
 d['program']['definitions']['d']={'parameters':['p'],'root':'callx','sites':{'callx':['call','f',['x']],'x':['local','d.p']}}
 v='other' if fix else 'b0'
 d['program']['definitions']['f']={'parameters':['q'],'rules':[{'patterns':[['var',v]],'body':'r0'}],'sites':{'r0':['case_of','subject','a',[[0,'b']],None],'subject':['local','f.r0.'+v],'b':['local','f.r0.b0']}}
 # Complete coverage: choice count 1; stored choice count too.
 d['declarations']=[['a',1]];d['pool']['vcase']=['case','a',1,0,'e']
 d['selection']=['d','callx',1]
 return d
def inspect(rows):
 tags={'formed_ref':False,'interned_member':False,'WorkHold_phase':False}
 def visit(x,path=()):
  if type(x)is dict:
   if 'interned' in x and path[-1:]!=('choices',):tags['interned_member']=True
   if x.get('phase')=='WorkHold':tags['WorkHold_phase']=True
   for k,v in x.items():visit(v,path+(k,))
  elif type(x)is list:
   if len(x)==2 and x[0]=='formed' and type(x[1])is int:tags['formed_ref']=True
   for v in x:visit(v,path+('*',))
 for r in rows:visit(r)
 return tags
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 exe=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]);out.mkdir()
 assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 ds=[('choice-formed',simple('choice','formed')),('definition-interned',simple('definition','interned')),('choice-interned',simple('choice','interned')),('definition-WorkHold',simple('definition','WorkHold')),('binder-ambiguous',ambiguous(False)),('binder-fixed',ambiguous(True))]
 for name,d in ds:
  b=encode(d);z,r,e=capture(exe,b,d['batch']+'/'+d['start'],'ordinary')
  (out/(name+'.json')).write_bytes(b);(out/(name+'.jsonl')).write_bytes(r);(out/(name+'.stderr')).write_bytes(e)
  rows=strict_lines(r)
  print(json.dumps({'name':name,**z,'diagnostic':e.decode(errors='replace'),'raw_anti_pattern':{'formed_word':b'"formed"' in r,'interned_word':b'"interned"' in r,'interned_key':b'"interned":' in r,'WorkHold_word':b'"WorkHold"'in r},'parsed_structural':inspect(rows)},separators=(',',':')))
