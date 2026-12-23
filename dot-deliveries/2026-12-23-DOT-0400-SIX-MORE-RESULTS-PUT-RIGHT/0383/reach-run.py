"""R1 capture and comparison against frozen hand-ledger; only old exact reference executable."""
import pathlib,sys,json,subprocess,tempfile,resource,fcntl,hashlib,time,collections,itertools
P=pathlib.Path(__file__).resolve().parent;EXE=pathlib.Path(sys.argv[1]);LOCK=pathlib.Path(sys.argv[2])
assert hashlib.sha256(EXE.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
resource.setrlimit(resource.RLIMIT_AS,(1073741824,)*2);resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,)*2);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def sha(b):return hashlib.sha256(b).hexdigest()
def keys(x,k):
 if type(x)is dict:return ([x[k]]if k in x else[])+[v for y in x.values()for v in keys(y,k)]
 if type(x)is list:return [v for y in x for v in keys(y,k)]
 return []
def analyze(a,b,rc,expected,d,obs):
 rows=[json.loads(l)for l in a.splitlines()]
 if rc!=0:return {'class':'diagnostic'if rc==2 and not rows and b else 'other','stderr':b.decode(errors='replace')[:500]},[]
 if rows and rows[0]['kind']=='pre-entry':return {'class':'ground','cause':rows[0]['report']['cause'],'report':rows[0]['report']},[]
 if not rows or rows[-1]['kind']!='public-projection':return {'class':'incomplete'},[]
 ev=[r for r in rows if r['kind']=='private-event'];ss=[r for r in rows if r['kind']=='private-structure']
 paid=[r for r in ev if 'commit'in r['terminal']]
 events=[[r['site'],r['event'],*r['event_debit'],r['activation']]for r in paid]
 unpaid=[r for r in ev if 'commit'not in r['terminal']]
 st=[]
 for r in ss:
  selection=r.get('selection')
  if type(selection)is dict:selection=selection['kind']+(':'+str(selection['position'])if selection['kind']=='branch'else'')
  st.append([r['site'],r['transition'],selection])
 projection=rows[-1]['projection'];term={k:projection[k]for k in ('result','stop','failure')if k in projection}
 result={'class':'run','events':events,'terminal':term,'struct':st,'projection':projection,'unpaid':[[r['site'],r['event'],r['requested'],r['deficits']]for r in unpaid],'checks':{},'exact_visits':[r['visit']for r in ev]}
 checks=result['checks']
 # All paid visits must be chronological per written site; structure has independent counters.
 counter=collections.Counter()
 for r in ev:
  counter[r['site']]+=1
  if r['visit']!=counter[r['site']]:checks['ready visits']=False;break
 else:checks['ready visits']=True
 bal=[d['grant']['W'],d['grant']['C']];idx=0;sel=None
 for r in ev:
  pre=bal[:];bal=[x-y for x,y in zip(bal,r['event_debit'])]
  if pre!=r['balances_before'] or bal!=r['settled']:checks['balances']=False
  if 'commit'in r['terminal']:
   idx+=1
   if r['terminal']['commit']['commit_ordinal']!=idx:checks['commit ordinals']=False
   if [r['definition'],r['occurrence'],r['visit']]==d['selection']:sel=[r['event_debit'],bal[:]]
 checks.setdefault('balances',True);checks.setdefault('commit ordinals',True)
 if obs=='linked-exact':
  sel=sel or[[0,0],bal];checks['sample']=sel==[projection['selected_debit'],projection['available']]
 for flag in expected.get('flags',[]):
  if flag=='branch-bound-prefix-3':checks[flag]=3 in keys(next(r for r in ev if r['site']=='main.x'),'bound_at_prefix')
  elif flag=='activation-3':checks[flag]=any(r['activation']==3 for r in ev)
  elif flag=='rule-bound-prefix-5':checks[flag]=5 in keys(next(r for r in ev if r['site']=='f.x'),'bound_at_prefix')
  elif flag=='nested-head':checks[flag]=2 in keys(ss,'payload_depth')
  elif flag=='head-rejected':checks[flag]=any(r.get('rejected')for r in ss)
  elif flag=='compare-digits':
   ds=next(v for r in ev if r['event']=='compare'for v in keys(r,'digit_reads'));checks[flag]=[x['index']for x in ds]==[2,2,1,1]
  elif flag=='old-interned-equal':
   vals=[next(y for y in r['fragments']if y['phase']=='Stage')for r in ev if r['site']in ('main.a','main.b')]
   checks[flag]=len(vals)==2 and all(v.get('interned') is True for v in vals)and vals[0]['reference']==vals[1]['reference']
  elif flag=='get-second':checks[flag]=term.get('result')==1
  elif flag=='bare-none-call-producer':
   target=ev[-1]if d['start'].endswith('operand')else next(r for r in ev if r['site']=='main.r')
   fields=target.get('source',{}).get('operands',[])if target['event']!='call'else next(x['prepayment']for x in target['fragments']if x['phase']=='Quote')
   result['producer-fields']=fields;first=fields[0];checks[flag]=first['position']==1 and first['paid_event']['site']=='main.q' and first['paid_event']['commit_ordinal']==3 and 'origin'not in first
  elif flag=='new-fresh-names-not-native':result['new-name-record']='NOT RUN on old reference'
 special=expected.get('special',{})
 if special.get('unreached'):checks['unreached']=any(x[-1]=='unreached'for x in st)
 if 'released'in special:checks['hold release']=special['released'] in keys(unpaid,'holds_released') or any(special['released'] in r.get('holds_released',[])for r in unpaid)
 return result,rows
def expected_compare(act,exp):
 if act['class']!=exp['class']:return False,{'class':[exp['class'],act['class']]}
 if act['class']=='ground':return act['cause']==exp['cause'],{'cause':[exp['cause'],act['cause']]}if act['cause']!=exp['cause']else{}
 if act['class']=='diagnostic':return True,{}
 if act['class']!='run':return False,{'unrecognized':act}
 diff={}
 for k in ('events','terminal','struct'):
  # old reference may record additional structural-only lines; retain exact mismatch
  want=exp[k]
  if k=='struct'and exp['special'].get('unreached'):want=want+[['main.r','rule-selection','unreached']]
  if act[k]!=want:diff[k]=[want,act[k]]
 if 'unpaid'in exp['special'] and act['unpaid']!=[exp['special']['unpaid']]:diff['unpaid']=[[exp['special']['unpaid']],act['unpaid']]
 for k,v in act['checks'].items():
  if not v:diff[k]=False
 return not diff,diff
def run(panel,outpath,rawdir):
 rawdir.mkdir(exist_ok=False);summary=collections.Counter()
 with outpath.open('w')as out:
  for row in panel:
   d=row['doc'];b=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode();exp=row['expected']
   for obs in row.get('observers',['ordinary','linked-exact']):
    with tempfile.TemporaryFile()as a,tempfile.TemporaryFile()as e,open(LOCK,'a')as lk:
     fcntl.flock(lk,fcntl.LOCK_EX)
     try:
      try:r=subprocess.run([str(EXE.resolve()),d['batch']+'/'+d['start'],obs,'program',b.hex()],stdout=a,stderr=e,timeout=3);rc=r.returncode;cap=None
      except subprocess.TimeoutExpired:rc=None;cap='timeout'
     finally:fcntl.flock(lk,fcntl.LOCK_UN)
     a.seek(0);e.seek(0);aa=a.read(8000001);ee=e.read(8000001)
    if len(aa)>8000000 or len(ee)>8000000:cap='stream-cap'
    try:
     if cap:act={'class':'CAP'};rs=[];ok=False;diff={'cap':cap}
     else:act,rs=analyze(aa,ee,rc,exp,d,obs);ok,diff=expected_compare(act,exp)
    except Exception as e:act={'class':'compare-error','error':str(e)};rs=[];ok=False;diff=act
    result={'key':row['key'],'observer':obs,'input_sha256':sha(b),'stdout_sha256':sha(aa),'stderr_sha256':sha(ee),'stdout_bytes':len(aa),'stderr_bytes':len(ee),'exit':rc,'cap':cap,'match':ok,'actual':act,'diff':diff}
    out.write(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n');out.flush();summary[(act['class'],ok)]+=1
    (rawdir/(row['key']+'-'+obs+'.stdout')).write_bytes(aa);(rawdir/(row['key']+'-'+obs+'.stderr')).write_bytes(ee);(rawdir/(row['key']+'-'+obs+'.json')).write_bytes(b)
 print(summary,flush=True)
if __name__=='__main__':
 p=pathlib.Path(sys.argv[3]);run(json.load(open(p)),pathlib.Path(sys.argv[4]),pathlib.Path(sys.argv[5]))
