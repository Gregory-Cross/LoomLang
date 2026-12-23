"""Restricted explicit projection adapter. Does NOT implement M2 or missing PI.
Independent normalized reader is a separate author implementation."""
import pathlib,sys,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'reader'))
import reader_v2,reader
import guard_io
def project(d):
 # Exact generated-envelope shape only; do not hide unknown fields or infer admission from it.
 if set(d)!={'batch','start','context','pool','admissions','offered','grant','declarations','program','selection','builtin_pool'}:raise ValueError('outer members not projected')
 c=d['context'];p=d['program']
 if set(c)!={'admission','admission_map','build','descriptors','export','program','schedule','scope'} or set(p)!={'entry','definitions'}:raise ValueError('context/program members')
 if set(c['descriptors'])!={'canonical','hash','profile'}:raise ValueError('descriptor shape')
 if type(d['declarations']) is not list:raise ValueError('not ordered declaration pairs')
 definitions={}
 for n,z in p['definitions'].items():
  if set(z) not in ({'parameters','sites','root'},{'parameters','sites','rules'}):raise ValueError('def shape')
  definitions[n]={'params':z['parameters'],'sites':z['sites'],**({'root':z['root']} if 'root'in z else {'rules':z['rules']})}
 if len(d['offered'])!=1:raise ValueError('not one offered')
 return {'profile':c['descriptors']['profile'],'entry':p['entry'],'choices':d['declarations'],'pool':d['pool'],'builtin_pool':d['builtin_pool'],'definitions':definitions,'admission_map':d['admissions'],'offered':d['offered'][0],'grant':d['grant'],'observer':'ordinary','selection':d['selection'],'schedule':c['schedule']}
def raw_independent(b):
 # Independently decoded bytes (reader's own strict pair and scalar hooks); this adapter is not its wire admission.
 return json.loads(b.decode('utf-8'),object_pairs_hook=reader.pairs,parse_constant=reader.no_number,parse_float=reader.no_number)
def check(b,shared=None):
 try:
  ind=project(raw_independent(b));norm=json.dumps(ind,ensure_ascii=False,separators=(',',':')).encode()
  status,ans=reader_v2.read(norm)
  if shared is None:shared=guard_io.loads(b)
  sh=project(shared)
  equal=(ind==sh)
  return {'status':status,'projection_equal':equal,'fingerprint':ans['sha256'] if status=='ADMITTED-SUBSET' else None,'reason':None if status=='ADMITTED-SUBSET' else ans}
 except (Exception,) as e:return {'status':'UNSUPPORTED','reason':type(e).__name__+':'+str(e),'projection_equal':None}
