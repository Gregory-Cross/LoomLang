"""Build compact coverage matrix and exact finite measured-cover certificate."""
import argparse,collections,json,hashlib,time,shutil
from pathlib import Path

def read(p):return [json.loads(l) for l in p.read_bytes().splitlines()] if p.exists() else []
def load(p):return json.loads(p.read_bytes())
def dump(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def j(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False)
def split(d,name,header,lines,cap=180000):
 n=1;text=header+'\n'
 for s in lines:
  if not isinstance(s,str):s='\t'.join(map(str,s))
  s+='\n'
  if len(text.encode())+len(s.encode())>cap:(d/f'{name}-{n:02}.tsv').write_text(text);n+=1;text=header+'\n'
  text+=s
 if text!=header+'\n':(d/f'{name}-{n:02}.tsv').write_text(text)

def cover(sets,universe):
 ids=sorted(universe);idx={x:i for i,x in enumerate(ids)};full=(1<<len(ids))-1
 masks={k:sum(1<<idx[x] for x in s) for k,s in sets.items() if s}
 # A unit-cost cover can replace dominated sets by supersets without losing covered faults.
 retained=[]
 for k in sorted(masks,key=lambda k:(-masks[k].bit_count(),k)):
  if not any(masks[k]&~masks[q]==0 for q in retained):retained.append(k)
 if not universe:return {'selected':[],'greedy':[],'root_lower_bound':0,'proved_minimum':True,'nodes':0,'seconds':0,'nondominated':0,'packing':[]}
 options={1<<i:[q for q in retained if masks[q]>>i&1] for i in range(len(ids))}
 todo=full;greedy=[]
 while todo:
  k=max(retained,key=lambda k:((todo&masks[k]).bit_count(),k));greedy.append(k);todo&=~masks[k]
 best=greedy[:];path=[];start=time.monotonic();nodes=0;stopped=False;seen={}
 def lower(rem,details=False):
  if not rem:return (0,[]) if details else 0
  maxcov=max((masks[q]&rem).bit_count() for q in retained);cap=(rem.bit_count()+maxcov-1)//maxcov
  packed=[];used=set()
  for bit in sorted((b for b in options if rem&b),key=lambda b:(len(options[b]),b)):
   if not used&set(options[bit]):used.update(options[bit]);packed.append(bit)
  lo=max(cap,len(packed));return (lo,packed) if details else lo
 lb,packed=lower(full,True)
 def dfs(rem):
  nonlocal nodes,best,stopped
  nodes+=1
  if nodes>=200000 or time.monotonic()-start>=20:stopped=True;return
  if not rem:
   if len(path)<len(best):best=path[:]
   return
  if len(path)+lower(rem)>=len(best):return
  if seen.get(rem,10**9)<=len(path):return
  seen[rem]=len(path);bit=min((b for b in options if b&rem),key=lambda b:len(options[b]))
  for q in sorted(options[bit],key=lambda q:(-(rem&masks[q]).bit_count(),q)):
   path.append(q);dfs(rem&~masks[q]);path.pop()
   if stopped:return
 dfs(full)
 return {'selected':best,'greedy':greedy,'root_lower_bound':lb,'proved_minimum':not stopped or len(best)==lb,'nodes':nodes,'seconds':round(time.monotonic()-start,4),'nondominated':len(retained),'packing':[{'mutation':ids[b.bit_length()-1],'retained_detectors':options[b]} for b in packed],'node_cap':200000,'time_cap_s':20}

def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--delivery',type=Path,required=True);a=p.parse_args();w,d=a.work,a.delivery
 panel=load(w/'panel.json');prep={x['id']:x for x in load(w/'prepared.json')};F=load(d/'FAULTS.json');safe=load(d/'SAFE-NUMERIC-R1.json') if (d/'SAFE-NUMERIC-R1.json').exists() else {'not_run':[]};
 if 'replacement' in safe:F.append(safe['replacement'])
 G=load(d/'GENERATED-FAULTS.json') if (d/'GENERATED-FAULTS.json').exists() else [];Gresults=load(w/'GENERATED.json') if (w/'GENERATED.json').exists() and (w/'GENERATED.json').stat().st_size else [];gmap={r['mutation']:r for r in Gresults};F.extend(dict(id=g['id'],file='generated program.c ('+g['document']+')',line=g['line'],function='report-only image constant',reason='wrong displayed '+g['old_key']+' key in one generated report string',kind='generated-display',document=g['document']) for g in G);M=read(w/'markers.jsonl');B=read(w/'baseline.jsonl');R=read(w/'reference.jsonl');S=read(w/'singles.jsonl');N=read(w/'numeric.jsonl')
 if (w/'N15-EXTRA.json').exists():
  extra=load(w/'N15-EXTRA.json');key=(extra['mutation'],extra['id'],extra['observer']);old=next((q for q in N if (q['mutation'],q['id'],q['observer'])==key),None)
  if old:assert old['status']==extra['status'] and old['run']['sha256']==extra['run']['sha256']
  else:N.append(extra)
  dump(d/'N15-EXTRA.json',extra)
 obs=('ordinary','linked-exact');order=[(r['id'],o) for r in panel for o in obs];base={(r['id'],r['observer']):r for r in B};ref={(r['id'],r['observer']):r for r in R};markers={(r['id'],r['observer']):r for r in M};singles={r['mutation']:r for r in S};num={(r['mutation'],r['id'],r['observer']):r for r in N};row_by={r['id']:r for r in panel}
 print('rows',len(B),len(R),len(M),len(S),len(N));baseline=[];measure={k:set() for k in row_by};direct={};notices=[];tables=[];open_rows=[];compiled_only=collections.Counter();states=collections.Counter()
 for id,o in order:
  p=prep[id];b=base.get((id,o));r=ref.get((id,o));m=markers.get((id,o));
  baseline.append([id,o,row_by[id]['sha256'],row_by[id]['bytes'],p['problem'],p['bundle'],j(b['build']) if b else 'NOT RUN',j(b['run']) if b else 'NOT RUN',b['complete'] if b else False,j(r['run']) if r else 'NOT RUN',r['exact_agreement'] if r else False,r['first_difference_line'] if r else None,m['status'] if m else 'NOT RUN',m.get('first_reverse_difference') if m else None])
 # All paths in build error diagnostics are sanitized in delivery, not used as source or semantic output.
 def clean(x):return str(x).replace(str(w.resolve()),'<scratch>').replace(str(d.resolve()),'<delivery>')
 split(d,'BASELINE','id\tobserver\tinput_sha256\tbytes\temitter_problem\tbundle\tbuild\tcompiled_run\tcomplete\treference_run\texact_agreement\tfirst_difference_line\tmarker_status\tfirst_reverse_difference',[clean('\t'.join(map(str,r))).split('\t') for r in baseline])
 for f in F:
  mid=f['id'];codes=[];first=None;notice_count=0;actual_count=0;relative_count=0;first_relative=None;sing=singles.get(mid);was_direct=bool(sing and sing['status']=='verified')
  for id,o in order:
   b=base.get((id,o));r=ref.get((id,o));eligible=bool(b and b['complete'] and r and r['exact_agreement']);m=markers.get((id,o));n=num.get((mid,id,o));line=None;observed=False;actual=False
   if f['kind']=='pure-record-key':
    if m and m['status']=='validated':
     observed=mid in m['notices'];line=m['notices'].get(mid)
     actual=bool(was_direct and (sing['witness']['id'],sing['witness']['observer'])==(id,o))
     code='V' if actual else 'M' if observed else '='
    else:code='?'
   elif f['kind']=='generated-display':
    if id!=f['document']:code='X'
    else:
     gr=next((x for x in gmap.get(mid,{}).get('observations',[]) if x['observer']==o),None)
     if gr and gr['status']=='verified':observed=True;actual=True;line=gr['first_difference_line'];code='A'
     else:code='?'
   else:
    if n and n['status'] in ('noticed','unchanged'):
     observed=n['status']=='noticed';line=n.get('first_difference_line');actual=observed;code='A' if observed else '='
    else:code='?'
   if observed:
    relative_count+=1
    if first_relative is None:first_relative=dict(id=id,observer=o,line=line,actual=actual)
   if not eligible and code!='X':code='B' if observed else '?' # relative-only not passing baseline; no accepted cover.
   if eligible and observed:
    measure[id].add(mid);notice_count+=1;actual_count+=actual
    if first is None:first=dict(id=id,observer=o,line=line,actual=actual)
   if eligible and actual:direct.setdefault(mid,[]).append(id)
   codes.append(code)
  tables.append([mid,''.join(codes)])
  val=dict(id=mid,file=f['file'],line=f['line'],function=f['function'],reason=f['reason'],kind=f['kind'],noticed_eligible_cells=notice_count,actual_noticed_eligible_cells=actual_count,relative_noticed_cells=relative_count,first=first,first_relative=first_relative,single=sing)
  notices.append(val)
  if first is None:open_rows.append(val)
 split(d,'MATRIX','mutation\tcodes_in_observation_order',tables);dump(d/'MATRIX-COLUMNS.json',[{'id':i,'observer':o} for i,o in order]);dump(d/'NOTICE-SUMMARY.json',json.loads(clean(json.dumps(notices,ensure_ascii=False))))
 # Minimum over observed matrix, not unmeasured/unsafe variants. Remove exact duplicate inputs if masks agree.
 unique={};dup_mismatch=[];sets={}
 for row in panel:
  id=row['id'];key=row['sha256']
  if key not in unique:unique[key]=id;sets[id]=set(measure[id])
  else:
   first=unique[key]
   if measure[id]!=measure[first]:dup_mismatch.append([id,first])
   for ob in obs:
    x=base.get((id,ob));y=base.get((first,ob))
    if x and y and x['complete'] and y['complete']:assert x['run']['sha256']==y['run']['sha256']
   sets[first].update(measure[id])
 universe=set().union(*sets.values());sol=cover(sets,universe)
 # Retain the separately frozen key+generated minimum if its actual numeric rows cover the full universe; map identical raw docs to one representative.
 if (d/'KEY-GENERATED-COVER.json').exists():
  fixed=[unique[row_by[x]['sha256']] for x in load(d/'KEY-GENERATED-COVER.json')['selected']]
  if len(set(fixed))==len(sol['selected'])==len(fixed) and set().union(*(sets[x] for x in fixed))==universe:
   sol['alternate_search_solution']=sol['selected'];sol['selected']=fixed;sol['selection_reason']='fixed key+generated minimum with complete safe numeric selected-doc check, exact duplicate raw inputs mapped to canonical representative'
 dump(d/'PANEL-INDEX.json',[{k:r[k] for k in ('id','bank','name','sha256','bytes')} for r in panel]);sol.update(covered=len(universe),faults=len(F),unnoticed=sorted({f['id'] for f in F}-universe),duplicate_coverage_mismatch=dup_mismatch,selected_documents=[dict(row_by[id],notices=sorted(sets[id]),observers=[o for o in obs if ref.get((id,o),{}).get('exact_agreement')]) for id in sol['selected']]);dump(d/'CHOSEN.json',sol)
 # Selected docs, actual observed baseline raw (small files only) for review and exact expected evidence.
 keep=set(sol['selected']);keep.update(q['first']['id'] for q in notices if q['first'] is not None);keep.update(q['first_relative']['id'] for q in notices if q['first_relative'] is not None)
 docs=d/'selected-starts';docs.mkdir(exist_ok=True);rawdir=d/'chosen-raw';rawdir.mkdir(exist_ok=True);raw_index=[]
 for id in sorted(keep):
  f=w/'docs'/(id+'.json');b=f.read_bytes();assert sha(b)==row_by[id]['sha256'];shutil.copyfile(f,docs/f.name)
 for id in sol['selected']:
  for o in obs:
   r=base.get((id,o));p=w/'baseline-raw'/(id+'-'+o+'.jsonl')
   if r and r['complete'] and p.exists():
    item=dict(id=id,observer=o,bytes=p.stat().st_size,sha256=sha(p.read_bytes()),kept=p.stat().st_size<=180000)
    if item['kept']:shutil.copyfile(p,rawdir/p.name)
    raw_index.append(item)
 dump(d/'CHOSEN-RAW-INDEX.json',raw_index)
 # Source-level survivor ledger; exact locations, no unsafe execution prescription.
 with (d/'OPEN-FAULTS.md').open('w') as h:
  h.write('# Unnoticed-by-eligible-baseline fault rows\n\nNo witness in checked matrix is not global equivalence. Unrun, baseline-incompatible, and unreachable legacy/reader code differ. Only E3 disallows reading, legacy profile paths may be unreachable by edition rule. Other rows need an independently accepted compiled start or a separate proof. No unsafe runtime/ownership changes proposed.\n\n')
  for q in open_rows:
   f=next(x for x in F if x['id']==q['id']);reason='no observed eligible record in this panel; see source and relative notice count'
   inactive={'K003':'E3 sets LOOM_A3: #else line146 excluded', 'K008':'A1_PLANT_A18 absent in production/no-plant lane', 'K018':'E3-a prohibits reading; source line488 confirms', 'K113':'E3 third(r) true, !third(r) condition false', 'K133':'E3 sets LOOM_A2: #else line185 excluded'}
   if f['id'] in inactive:reason='conditional E3 nonreach proof: '+inactive[f['id']]
   elif f['id'] in safe['not_run']:reason='NOT RUN: pre-mutation safety review; possible unknown construction component read, replaced by separate display-only N16'
   elif f['kind']=='pure-record-key' and f['file'].endswith('a1_records.c') and (f['function']=='reading' or f['function']=='a1_project' and f['line']>=932):reason='E3 excludes reading; legacy reader-only branch is not an E3 witness (source E3-a and a1_project reader guard)'
   elif q['relative_noticed_cells']:reason='relative compiled difference observed, but baseline not exact evaluator agreement in relevant rows'
   elif f['kind']=='pure-record-key' and q['single'] and q['single']['status']=='built-not-run-no-observed-witness':reason='source edit compiled; no validated marker reach in checked complete panel; isolated runtime NOT RUN'
   h.write(f"- {q['id']} `{q['file']}:{q['line']}` {q['function']}: {reason}.\n")
 # summarize
 info={'panel_docs':len(panel),'compiled_bundles':len({p['bundle'] for p in prep.values() if p['bundle']}),'emitter_supported':sum(p['bundle'] is not None for p in prep.values()),'baseline_rows':len(B),'complete_compiled':sum(x['complete'] for x in B),'reference_rows':len(R),'reference_complete':sum(x['complete'] for x in R),'exact_agreement':sum(x['exact_agreement'] for x in R),'by_bank':{},'markers_rows':len(M),'marker_status':dict(collections.Counter(x['status'] for x in M)),'single_rows':len(S),'single_status':dict(collections.Counter(x['status'] for x in S)),'numeric_rows':len(N),'numeric_status':dict(collections.Counter(x['status'] for x in N)),'faults':len(F),'generated_variants':len(G),'generated_built':sum(x['built'] for x in Gresults),'generated_verified':sum(any(y['status']=='verified' for y in x['observations']) for x in Gresults),'first_notice_bank':dict(collections.Counter(q['first']['id'].split('-')[0] if q['first'] else 'not-noticed' for q in notices)),'relative_notice_count':sum(q['relative_noticed_cells']>0 for q in notices),'covered':len(universe),'chosen_count':len(sol['selected']),'proven_minimum':sol['proved_minimum'],'root_lower_bound':sol['root_lower_bound'],'greedy_count':len(sol['greedy']),'nodes':sol['nodes'],'chosen_ids':sol['selected'],'direct_noticed_mutants':len(direct)}
 for bank in ('E3','0304','SUP','NEW'):
  info['by_bank'][bank]={'docs':sum(r['bank']==bank for r in panel),'compiled_complete':sum(x['complete'] for x in B if row_by[x['id']]['bank']==bank),'exact':sum(x['exact_agreement'] for x in R if row_by[x['id']]['bank']==bank)}
 dump(d/'SUMMARY.json',info);print(json.dumps(info,indent=2))
 # Compact original per-cell actual digests and first output record, not just aggregate.
 split(d,'MARKER-OBSERVATIONS','id\tobserver\tstatus\tstdout_sha256\tstdout_bytes\texit\tfirst_reverse_difference\tnoticed_site_first_lines',[[q['id'],q['observer'],q['status'],(q.get('run') or {}).get('sha256'),(q.get('run') or {}).get('bytes'),(q.get('run') or {}).get('exit'),q.get('first_reverse_difference'),j(q['notices'])] for q in M])
 split(d,'NUMERIC-OBSERVATIONS','mutation\tid\tobserver\tstatus\tfirst_difference_line\tstdout_sha256\tstdout_bytes\texit\terror\timage_sha256',[[q['mutation'],q['id'],q['observer'],q['status'],q.get('first_difference_line'),(q.get('run') or {}).get('sha256'),(q.get('run') or {}).get('bytes'),(q.get('run') or {}).get('exit'),(q.get('run') or {}).get('error'),q.get('build_sha')] for q in N])
 split(d,'SINGLE-BUILDS','mutation\tstatus\tbuild\twitness',[[q['mutation'],q['status'],clean(j(q['build'])),clean(j(q['witness']))] for q in S])
 split(d,'PREPARED-BINDINGS','id\tbundle\tproblem\toffer_sha256_by_observer\tunit_sha256',[[q['id'],q['bundle'],q['problem'],j(q.get('offer_sha')),j(q.get('unit_sha'))] for q in prep.values()])
 buildlog=[]
 for path in sorted((w/'build-logs').glob('*.json')):
  q=load(path);buildlog.append([path.stem,q['status'],q['error'],q['seconds'],q.get('unit'),q.get('object_sha256'),q.get('image_sha256'),q['stdout_sha256'],q['stderr_sha256'],clean(q['stderr']).replace('\n','\\n').replace('\t','\\t')])
 split(d,'BUILD-LOGS','cache_key\texit\terror\twall_s\tunit\tobject_sha256\timage_sha256\tstdout_sha256\tstderr_sha256\tbounded_diagnostic',buildlog)
 if Gresults:dump(d/'GENERATED-RESULTS.json',Gresults)
 for name in ('NEW-CHECK.json','MEASURE.json'):
  if (w/name).exists():shutil.copyfile(w/name,d/name)
 for path in w.glob('*.log'):
  (d/path.name).write_text(clean(path.read_text(errors='replace')))
if __name__=='__main__':main()
