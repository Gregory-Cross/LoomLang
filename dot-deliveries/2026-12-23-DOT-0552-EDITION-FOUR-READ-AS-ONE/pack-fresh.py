import pathlib,hashlib,json,collections,importlib.util,sys
p=pathlib.Path(sys.argv[1]);d=p/'delivery'
sp=importlib.util.spec_from_file_location('g',d/'fresh-generate.py');g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
rows=[json.loads(l) for l in (p/'fresh.jsonl').read_text().splitlines()]
assert [r['index'] for r in rows]==list(range(len(rows)))
cnt=collections.Counter();status=collections.Counter();corpus=hashlib.sha256()
header='index\top\tarm\tobserver\tstart_sha256\texit\tbytes\tmodel_sha256\tref_sha256_or_equal\tverdict\n'
chunk=[header];size=len(header);parts=1
for (i,op,arm,o,doc),x in zip(g.starts(),rows):
 b=(json.dumps(doc,separators=(',',':'))+'\n').encode();corpus.update(b)
 assert (x['index'],x['op'],x['arm'],x['observer'],x['start_sha256'])==(i,op,arm,o,hashlib.sha256(b).hexdigest())
 m,t=x['model'],x['target'];v='match' if m==t and m[0] in (0,2) else 'different' if m[0] in (0,2) and t[0] in (0,2) else 'incomplete';assert v==x['verdict']
 cnt[op,arm,v]+=1;status[op,arm,o,m[0],doc['pool']['x']==0,doc['pool']['x']==doc['pool']['y']]+=1
 line='\t'.join(map(str,[i,op,arm,o,x['start_sha256'],m[0],m[1],m[2],('=' if m==t else json.dumps(t,separators=(',',':'))),v]))+'\n'
 if size+len(line)>75000:
  (d/f'FRESH-{parts:03}.tsv').write_text(''.join(chunk));parts+=1;size=len(header);chunk=[header]
 chunk.append(line);size+=len(line)
if len(chunk)>1:(d/f'FRESH-{parts:03}.tsv').write_text(''.join(chunk))
if len(rows)==20000:assert corpus.hexdigest()==(d/'FRESH-CORPUS-FREEZE.txt').read_text().splitlines()[0].split()[2]
print(json.dumps({'rows':len(rows),'parts':parts,'runs':[(*k,v) for k,v in sorted(cnt.items())],'status':[(*k,v) for k,v in sorted(status.items())],'ledger_sha256':hashlib.sha256((p/'fresh.jsonl').read_bytes()).hexdigest(),'generated_prefix_sha256':corpus.hexdigest()},indent=2))
