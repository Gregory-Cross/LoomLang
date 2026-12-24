"""Validate original against archive and compare all candidate records as public digests."""
import pathlib,csv,json,hashlib,collections
p=pathlib.Path('work/compiler/m2/editions/E4/tests')
r=list(csv.DictReader((p/'SET.tsv').open(),delimiter='\t'))
expected={(x['name'],x['observer']):x for x in csv.DictReader((p/'expected.tsv').open(),delimiter='\t')}
starts=(p/'starts.jsonl').read_bytes().split(b'\n')[:-1]
assert len(r)==len(starts)==552
rows={}
for name in ['old','A','B','AB','B-independent']:
 d=list(map(json.loads,open(name+'-private.jsonl')));assert len(d)==1104
 assert len({(x['index'],x['observer']) for x in d})==1104
 for x in d:
  assert x['start_sha256']==hashlib.sha256(starts[x['index']]+b'\n').hexdigest()
  assert x['start_sha256']==r[x['index']]['sha256']
  if name=='old':
   w=expected[(r[x['index']]['name'],x['observer'])]
   assert (x['exit'],x['bytes'],x['sha256'])==(int(w['exit']),int(w['bytes']),w['sha256']),x
 rows[name]={(x['index'],x['observer']):x for x in d}
# each row carries exact observed digest/length. No raw records or internal event values.
header='name\tobserver\tarm\texit\tbytes\tsha256\trecord_changed\tending_line_changed\tsemantic_outcome_changed\n'
for arm in ['A','B','AB','B-independent']:
 c=collections.Counter();docs=collections.defaultdict(set);chunk=[header];sz=len(header);n=1
 for key,o in rows['old'].items():
  x=rows[arm][key]
  changes=[(o['exit'],o['bytes'],o['sha256'])!=(x['exit'],x['bytes'],x['sha256']), o['ending_sha256']!=x['ending_sha256'] or o['exit']!=x['exit'], o['semantic_sha256']!=x['semantic_sha256'] or o['exit']!=x['exit']]
  name=r[key[0]]['name']
  if x['exit'] not in (0,2):c['incomplete']+=1; docs['incomplete'].add(name)
  for k,ch in zip(('record','ending_line','semantic_outcome'),changes):
   c[k]+=ch
   if ch:docs[k].add(name)
  line='\t'.join(map(str,[name,key[1],arm,x['exit'],x['bytes'],x['sha256'],*map(int,changes)]))+'\n'
  if sz+len(line)>85000:pathlib.Path(f'delivery/VARIANT-{arm}-{n:02}.tsv').write_text(''.join(chunk));n+=1;chunk=[header];sz=len(header)
  chunk.append(line);sz+=len(line)
 if len(chunk)>1:pathlib.Path(f'delivery/VARIANT-{arm}-{n:02}.tsv').write_text(''.join(chunk))
 print(json.dumps({'arm':arm,'runs':dict(c),'documents':{k:len(v) for k,v in docs.items()},'parts':n,'semantic_documents':sorted(docs['semantic_outcome'])}))
assert rows['B']==rows['AB'],'literal both must equal B'
