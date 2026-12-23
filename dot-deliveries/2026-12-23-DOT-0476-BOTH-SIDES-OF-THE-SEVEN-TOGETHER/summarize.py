import collections,json,pathlib,hashlib,shutil
q=pathlib.Path(__file__).resolve().parent.parent;d=q/'delivery';p=q/'private-ledgers';p.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
names=['PRE','PRE-R1','PRE-CORRECT','PRE-CORRECT-LAST','SEVEN','ADDITIONAL','RULES-R2','STRUCTURAL','LIMITS','READER-RUN']
summary={}
for name in names:
 f=d/(name+'.jsonl')
 if not f.exists():continue
 b=f.read_bytes();rows=[]
 for line in b.splitlines():
  try:rows.append(json.loads(line))
  except json.JSONDecodeError:pass
 def class_(r):
  if r.get('equal') and r.get('ref_terminal_kind') in ('pre-entry','public-projection') and r.get('ref',{}).get('exit')==0:return 'complete-byte-equal'
  if r.get('equal') and r.get('ref',{}).get('exit')==2:return 'both-tool-refuse-no-record'
  if 'blocked_category' in r:return 'compiler-intake-blocked'
  return 'incomplete-or-different'
 stats=collections.Counter(class_(r) for r in rows)
 summary[name]={'rows':len(rows),'sha256':sha(b),'bytes':len(b),'classes':dict(stats),'observer':dict(collections.Counter(r['observer'] for r in rows)),'subjects':len(set(r['input_sha256'] for r in rows))}
 # readable small controls retained separately. Large per-arm ledgers retained locally; digest/size binds omission.
 if name in ['SEVEN','ADDITIONAL','RULES-R2','PRE','PRE-R1','STRUCTURAL']:
  shutil.move(str(f),p/f.name)
  sample=rows[:4]+rows[-4:] if len(rows)>8 else rows
  (d/(name+'-SAMPLE.json')).write_text(json.dumps(sample,indent=2)+'\n')
for f in d.glob('*.err'):
 if f.stat().st_size:
  b=f.read_bytes();shutil.move(str(f),p/f.name);summary[f.name]={'bytes':len(b),'sha256':sha(b)}
(d/'PUBLIC-PANEL-SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
