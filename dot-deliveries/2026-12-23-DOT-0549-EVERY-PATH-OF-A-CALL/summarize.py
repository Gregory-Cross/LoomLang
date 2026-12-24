import pathlib,json,collections,hashlib
p=pathlib.Path(__file__).resolve().parent;res={};hashes={};largest=[];dif=[]
for rev,patterns in [('cross',['E3-*.jsonl','E4-*.jsonl','NEW-*.jsonl','PILOT.jsonl']),('ordinary',['R2-*.jsonl']),('final',['R3-*.jsonl'])]:
 s=collections.Counter();reasons=collections.Counter();hs={}
 for pat in patterns:
  for f in sorted(p.glob(pat)):
   group=(f.name.split('-')[1] if rev!='cross' else f.name.split('-')[0]).split('.')[0].upper()
   for line in f.read_text().splitlines():
    d=json.loads(line);s[group+' documents']+=1;s[group+' '+d['emit']]+=1
    if d.get('gcc')!='OK':s[group+' '+d.get('gcc','no gcc')]+=1;reasons[(group,d.get('reason',''))]+=1
    for x in d.get('functions',[]):
     s[group+' bodies']+=1;s[group+' '+x['old']+' -> '+x['new']]+=1;hs[(group,d['name'],x['function'])]=x['asm_sha256'];largest.append((x['instructions'],rev,group,d['name'],x['function'],x.get('new_seconds')))
     if x['old']!=x['new']:dif.append((rev,group,d['name'],x['function'],x['old'],x['new']))
 res[rev]={'counts':dict(sorted(s.items())), 'no_body_reasons':[{'group':g,'reason':r,'n':n} for (g,r),n in sorted(reasons.items())]};hashes[rev]=hs
common=set(hashes['cross'])&set(hashes['ordinary'])&set(hashes['final']);print(json.dumps({'panels':res,'before_after_asm_same':sum(hashes['cross'][k]==hashes['ordinary'][k]==hashes['final'][k] for k in common),'common_bodies':len(common),'changed_acceptance':dif,'largest':sorted(largest,reverse=True)[:8]},indent=2))
