import pathlib,json,sys,collections
Q=pathlib.Path(sys.argv[1]);D=Q/'delivery';arms=['old','sites','defs','distinct','combined','scope','combined4','branches','combined5']
def load(n):return list(map(json.loads,(Q/(n+'.jsonl')).open()))
covered={};stats={};disagreements=[];statuses=collections.Counter();counts=collections.Counter()
for name,ns in [('draw-runs',arms[:5]),('draw-lexical',[arms[0],*arms[5:7]]),('draw-continuation',None)]:
 x=load(name);stats[name]={'rows':len(x),'documents':len({r['id']for r in x})}
 for row in x:
  pairs=list(zip(ns,row['agree'])) if ns else list(row['agree'].items())
  info=list(zip(ns,row['arms'])) if ns else list(row['arms'].items())
  for n,v in info:counts[n]+=1;statuses[(n,v['exit'],v['fault'])]+=1
  if not all(ok for n,ok in pairs):disagreements.append((row['id'],row['observer'],pairs))
  else:covered.setdefault((row['id'],row['observer']),set()).update(n for n,ok in pairs)
good={k[0] for k,v in covered.items()if v==set(arms)}
both={id for id in good if all(covered.get((id,o),set())==set(arms) for o in ('ordinary','linked-exact'))}
bad=[r['id']for r in load_draw() if r['id'] not in good] if False else [r['id']for r in map(json.loads,(Q/'draw/panel.jsonl').open())if r['id']not in good]
stats.update(complete_unique=len(good),both_observers=len(both),missing=bad,disagreements=disagreements,arm_attempts=dict(counts),exit_fault_counts=[{'arm':n,'exit':rc,'fault':f,'count':c}for (n,rc,f),c in statuses.items()])
timing={}
for file in ('timing','timing4','timing5','timing-long-small'):
 rows=load(file);timing[file]={'rows':len(rows),'families':dict(collections.Counter(r['family']for r in rows)),'caps':sum(v['regular']['fault']is not None for r in rows for v in r['results'].values()),'regular_mismatches':sum(not v.get('equal_old',True) and v['regular']['fault']is None and r['results']['old']['regular']['fault']is None for r in rows if r['profile']=='a3b-pair'for v in r['results'].values()),'timing_bytes_mismatch':sum(not v.get('timed_same_stdout',True)for r in rows for v in r['results'].values())}
stats['timing']=timing
(D/'SUMMARY.json').write_text(json.dumps(stats,indent=2)+'\n')
print(json.dumps(stats,indent=2))
