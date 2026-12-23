"""Translate sealed fixture starts independently of expected record stream. Then compare selected fields."""
from pathlib import Path
import argparse,base64,lzma,json,hashlib,collections

def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def archive(path):
 d=json.loads(lzma.decompress(base64.b64decode(Path(path).read_bytes())))
 assert sha(canon(d['starts']))==d['starts_sha256']
 assert sha(canon(d['records']))==d['records_sha256']
 by={s['start']:sha(canon(s)) for s in d['starts']}
 for r in d['records']:
  assert by[r['start']]==r['document_sha256']
  assert sha(b''.join(canon(x) for x in r['records']))==r['sha256']
 return d

def refname(x):return ':'.join(map(str,x)) if isinstance(x,list) else x

def start(s,p):
 pool=s['pool']
 def val(label):
  v=pool[label];return dict(kind='natural' if isinstance(v,int) else v[0],ref='canonical:natural-zero' if v==0 else label,number=v if isinstance(v,int) else 0)
 d=s['program']['definitions'][s['program']['entry']]
 assert len(s['program']['definitions'])==1
 x=s['admissions'][s['offered'][0]]
 instructions=[dict(site='d.entry',event='entry',**val(x))]
 def visit(site):
  v=d['sites'][site];r='d.'+site
  if v[0]=='local':instructions.append(dict(site=r,event='local',**val(x)))
  elif v[0]=='literal':instructions.append(dict(site=r,event='literal',**val(v[1])))
  else:
   assert v[0]=='prim' and len(v[2])==2
   for child in v[2]:visit(child)
   instructions.append(dict(site=r,event=v[1],kind='',ref='',number=0))
 visit(d['root'])
 h=s['context']['schedule'];hs,hv,hook=('',0,'') if isinstance(h,str) else ('.'.join(h['selection'][:2]),h['selection'][2],h['after'])
 return dict(id=s['start'],policy=p,profile=s['context']['descriptors']['profile'],work=s['grant']['W'],construction=s['grant']['C'],hookSite=hs,hookVisit=hv,hook=hook,instrs=instructions)

def prepare(path, out):
 a=archive(path)
 docs=a['starts']; assert len(docs)==2000
 with open(out,'wb') as f:
  for d in docs:
   for p in ['R+1','2(max+1)']: f.write(canon(start(d,p)))
 print('prepared',len(docs)*2)

def project(e):
 f={z['phase']:z for z in e['fragments']}
 q=f.get('Quote',{});stage=f.get('Stage',{});w=f.get('WorkCheck',{}).get('width_evidence',{})
 s=e['terminal'].get('stop',{})
 stop=s.get('after',s.get('axis',''))
 common=dict(site=e['site'],event=e['event'],visit=e['visit'],phases=[z['phase'] for z in e['fragments']],requested=e['requested'] or [None,None],
     quoteRequest=q.get('requested',[None,None]),deficits=e['deficits'] or [None,None],before=e['balances_before'],settled=e['settled'],debit=e['event_debit'],
     held=e['holds_reached'],released=e['holds_released'][0] if e['holds_released'] else None,stop=stop,S=w.get('possible_widths'),D=w.get('deficit_image'))
 if s.get('phase')=='HostStop' and not stop:common['stop']=s.get('after','')
 if e['event'] not in ('entry','local','literal'):
  common['row']=q.get('e4_price',{}).get('route','')
  for key,v in [('size',f.get('SizePass',{})),('emission',stage)]:
   common[key]=[dict(i,reference=refname(i['reference'])) for i in v['digit_ranges']] if 'digit_ranges' in v else None
  forms=[]
  if stage:
   ref=refname(stage['reference'])
   if 'natural' in stage:
    forms.append(dict(ref=ref,kind='natural',natural=stage['natural'],slots=[]))
   elif stage.get('header',{}).get('kind')=='tuple':
    for s1 in stage.get('natural_stages',[]):
     forms.append(dict(ref=refname(s1['reference']),kind='natural',natural=s1['natural'],slots=[]))
    forms.append(dict(ref=ref,kind='tuple',natural=None,slots=list(map(refname,stage['slots']))))
   common['resultRef']=ref
  common['forms']=forms
 return common

def actual_project(e):
 d=dict(e)
 d['resultRef']=d['result']['reference'] if d['result'] else None
 return d

def compare(path, result, out):
 a=archive(path); expected={(x['start'],x['policy'],x['observer']):x for x in a['records']}
 act={(r['id'],r['policy']):r for l in open(result) if (r:=json.loads(l))}
 assert len(act)==4000, len(act)
 diffs=[];cnt=collections.Counter();cases=collections.Counter()
 # compare both observer-independent transaction projections to each observer record
 for (name,p,obs),ex in expected.items():
  r=act[name,p]; cnt['streams']+=1
  ee=[e for e in ex['records'] if e['kind']=='private-event']
  if ex['exit']!=0:
   if r['status'] not in ('malformed-op','malformed-profile'):diffs.append([name,p,obs,'admission-op',r['status'],ex['exit']])
   else:cnt[r['status']]+=1
   continue
  if len(ee)!=len(r['events']):diffs.append([name,p,obs,'event-count',len(r['events']),len(ee)])
  for e,f in zip(ee,r['events']):
   wanted=project(e);actual=actual_project(f)
   cnt['events']+=1
   if e['event'] not in ('entry','local','literal'):cnt['new-op']+=1
   for k,v in wanted.items():
    # certificate quote uses route field not necessarily priced row; normalize symbolic route later only if discrepancy documented.
    cnt['field-checks']+=1
    if actual[k]!=v:diffs.append([name,p,obs,e['occurrence']+'.'+k,actual[k],v]);cases[k]+=1
  if ee:
   ending=ee[-1]['terminal'].get('stop',{})
   last=ex['records'][-1]['projection']
   if 'result' in last:
    z=r.get('result')
    if z:
     vv=z['content']; text='⟨'+','.join(map(str,vv))+'⟩' if isinstance(vv,list) else 'option.0(⟨⟩)' if vv=='none' else vv
     cnt['result-checks']+=1
     if text!=last['result']:diffs.append([name,p,obs,'result',text,last['result']]);cases['result']+=1
   if obs=='linked-exact':
    # projection only records selected debit and available; visit selection is part of bound document.
    d=next(s for s in a['starts'] if s['start']==name)
    selection=d['selection']; sel=next((z for z in r['events'] if z['site']=='.'.join(selection[:2]) and z['visit']==selection[2]),None)
    if 'selected_debit' in last and sel:
     cnt['sample-checks']+=1
     if last['selected_debit']!=sel['debit']:diffs.append([name,p,obs,'selected-debit',sel['debit'],last['selected_debit']]);cases['selected-debit']+=1
 print(dict(cnt),'differences',len(diffs),dict(cases))
 Path(out).write_text(json.dumps({'counts':dict(cnt),'differenceCounts':dict(cases),'differences':diffs},indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['prepare','compare']);ap.add_argument('archive');ap.add_argument('file');ap.add_argument('out',nargs='?');a=ap.parse_args()
 if a.phase=='prepare':prepare(a.archive,a.file)
 else:compare(a.archive,a.file,a.out)
