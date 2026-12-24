import pathlib,csv,hashlib,json,lzma,sys,collections
r=pathlib.Path(sys.argv[1]);t=r/'work/compiler/m2/editions/E4/tests';o=r/'delivery'
h=lambda b:hashlib.sha256(b).hexdigest()
for l in (t/'SHA256SUMS').read_text().splitlines():
 a,b=l.split('  ');assert h((t/b).read_bytes())==a,b
starts=(t/'starts.jsonl').read_bytes().split(b'\n')[:-1]
sets=list(csv.DictReader((t/'SET.tsv').open(),delimiter='\t'))
expected=list(csv.DictReader((t/'expected.tsv').open(),delimiter='\t'))
pred=list(map(json.loads,(r/'candidate.jsonl').read_text().splitlines()))
assert len(sets)==len(starts) and len(expected)==len(pred)==2*len(starts)
for s,v in zip(starts,sets):assert h(s+b'\n')==v['sha256']
archive={}
for line in lzma.open(t/'records.jsonl.xz','rt'):
 n,ob,x=json.loads(line);archive[n,ob]=x
counts=collections.Counter();bad=[]
with (o/'archive-comparison.tsv').open('w') as f:
 f.write('name\tobserver\tstart_sha\tcandidate_exit\tbytes\tcandidate_sha\texpected_exit\tbytes\texpected_sha\tverdict\n')
 for i,(p,e) in enumerate(zip(pred,expected)):
  s=sets[i//2];assert p['index']==i//2 and p['observer']==e['observer'] and s['name']==e['name']
  assert p['start_sha256']==s['sha256']
  raw=archive.get((e['name'],e['observer']),'').encode();assert len(raw)==int(e['bytes']) and h(raw)==e['sha256']
  good=(p['exit'],p['bytes'],p['sha256'])==(int(e['exit']),int(e['bytes']),e['sha256'])
  counts['match' if good else 'difference']+=1
  if not good:bad.append([e['name'],e['observer'],p['exit'],p['bytes'],int(e['exit']),int(e['bytes'])])
  f.write('\t'.join(map(str,[e['name'],e['observer'],s['sha256'],p['exit'],p['bytes'],p['sha256'],e['exit'],e['bytes'],e['sha256'],'MATCH' if good else 'DIFFERENCE']))+'\n')
print(dict(counts),'docs',len(sets),'archive verified',len(expected),'differences',bad)
