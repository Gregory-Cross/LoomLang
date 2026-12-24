"""Rebuild the 20 benign coherent rename pairs from bound 0648 documents."""
import pathlib,json,hashlib,sys
q=pathlib.Path(sys.argv[1]);w=pathlib.Path(sys.argv[2]);prior=next((q/'inputs/dot-deliveries').glob('*0648*')); entries={r['path']:r for r in json.loads((prior/'OUTPUT_BINDINGS.json').read_text())['files']}
out=[]; summary=[]
for p in sorted((prior/'documents').glob('*.json')):
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==entries['documents/'+p.name]['sha256']
 a=json.loads(b);d=json.loads(b); names=d['program']['definitions']; trans={n:'renamed-'+n for n in names}
 d['program']['entry']=trans[d['program']['entry']]
 d['program']['definitions']={trans[n]:item for n,item in names.items()}
 for name,v in d['program']['definitions'].items():
  for node in v['sites'].values():
   if node[0]=='local':
    prefix,rest=node[1].split('.',1);node[1]=trans[prefix]+'.'+rest
   elif node[0]=='call':node[1]=trans[node[1]]
 d['selection'][0]=trans[d['selection'][0]]
 d['start']=d['start']+'-renamed'
 out.extend([json.dumps(a,separators=(',',':'),ensure_ascii=False),json.dumps(d,separators=(',',':'),ensure_ascii=False)])
 summary.append({'original':a['start'],'translated':d['start'],'definition_map':trans})
raw=('\n'.join(out)+'\n').encode();(w/'panel/rename.jsonl').write_bytes(raw)
print(json.dumps({'pairs':summary,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)},indent=2))
