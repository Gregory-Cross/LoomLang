'''Native Linux execution with exact bound emitter; safe aggregate and digests only.
Same compiled program is reused across full, one work short, and scheduled stop offers (metadata may be regenerated in prepare).'''
import pathlib,sys,json,os,hashlib,collections,subprocess,time,copy
q=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(q/'inputs/cloud-deliveries/2026-12-23-last-place-final/tools'));import draw
import lab_linux as lab
# E4 manifest generator's site tuples, independently observed in complete reference stream.
def status(w,g):
 if w[0]==g[0]==0 and w[1]==g[1] and g[2]=='' and lab.balanced(g[3]):return 'exact'
 if w[0]==g[0]==2 and not w[1] and not g[1]:return 'refused-both'
 if g[0]==3 and b'"cause":"stack guard"' in g[1][-6000:]:return 'stack-guard-incomplete'
 if g[2]=='timeout':return 'timeout'
 return 'DIFFERENT'

def end(r):
 if r[0]!=0:return None
 try:return json.loads(r[1].splitlines()[-1])
 except (IndexError,ValueError):return None

def run(seed):
 d=draw.make(seed);data=lab.data_of(d);at=q/'work'/'active';stats=collections.Counter();details=[]
 try:
  made=lab.texts(data);at=lab.image(made,at);sites=lab.a1_bundle.handed(data)
 except Exception as e:
  return {'seed':seed,'build':'ERROR','error':str(e)[:350],'counts':{},'details':[]}
 try:
  w=lab.evaluated(data,'ordinary',seconds=20)
  # find first reached committed cross handover in noninitial activation from reference stream; only chosen manifest sites.
  rows=[json.loads(x) for x in w[1].splitlines()] if w[0]==0 else []
  hs={x[2] for x in sites};lastpaid=next((x['committed_pair'] for x in reversed(rows) if 'committed_pair' in x),None)
  marker=next((x for x in rows if x.get('event')=='call' and x.get('site') in hs and x.get('activation',0) not in (None,0,1) and x.get('terminal',{}).get('commit')),None)
  scenarios=[('ample',d)]
  if lastpaid and lastpaid[0]>0:
   cut=copy.deepcopy(d);cut['grant']={'W':lastpaid[0]-1,'C':lastpaid[1]};scenarios.append(('work-one-short',cut))
  if marker:
   stop=copy.deepcopy(d);stop['context']['schedule']={'selection':[marker['definition'],marker['occurrence'],marker['visit']],'after':'commit','cause':'dot-test'};scenarios.append(('outside-stop-after-commit',stop))
  for name,doc in scenarios:
   raw=lab.data_of(doc)
   for obs in lab.BOTH:
    try:
     want=w if name=='ample' and obs=='ordinary' else lab.evaluated(raw,obs,seconds=20)
     got=lab.run(at,raw,obs,seconds=20)
     verdict=status(want,got);stats[name+':'+verdict]+=1
     row={'scenario':name,'observer':obs,'status':verdict,'exit':[want[0],got[0]],'bytes':[len(want[1]),len(got[1])],'sha256':[hashlib.sha256(x[1]).hexdigest() for x in (want,got)],'diag_bytes':[len(want[2]),len(got[2])],'balanced':lab.balanced(got[3])}
     if verdict!='exact' and verdict!='refused-both':row['stderr_digest']=hashlib.sha256(got[2].encode()).hexdigest()
     details.append(row)
    except (subprocess.TimeoutExpired,ValueError,RuntimeError,KeyError) as e:stats[name+':INCOMPLETE']+=1;details.append({'scenario':name,'observer':obs,'status':'INCOMPLETE','error':type(e).__name__})
  return {'seed':seed,'build':'OK','statics':len(sites),'scheduled':bool(marker),'counts':dict(stats),'details':details}
 except Exception as e:
  return {'seed':seed,'build':'OK','error':str(e)[:300],'counts':dict(stats),'details':details}
 finally:at.unlink(missing_ok=True)
if __name__=='__main__':
 seeds=json.loads((q/'delivery/PANEL.json').read_text())['seeds'];lo,hi=map(int,sys.argv[1:])
 for seed in seeds[lo:hi]:print(json.dumps(run(seed),separators=(',',':')),flush=True)
