import pathlib,json,lzma,hashlib,base64,collections,resource
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
p=pathlib.Path(__file__).resolve().parent
def rows(n):return list(map(json.loads,(p/n).open()))
a=rows('replay.jsonl');b=rows('added.jsonl');c=rows('binder-retry.jsonl');d=rows('baseline.jsonl');m=rows('reader-mutations.jsonl')
s={};target={'name_records':5322,'corpus_records':400,'ground_records':46,'collision_records':6}
for g,n in target.items():
 x=[i for i in a if i['archive']==g]
 s[g]={'target':n,'run':len(x),'exact':sum(i['exact'] for i in x),'input_match':sum(i['input_match'] is True for i in x),'alpha_byte_equal':sum(i['alpha_byte_equal'] is True for i in x),'alpha_byte_different':sum(i['alpha_byte_equal'] is False for i in x),'faults':sum(i['fault'] is not None for i in x),'child_wall_seconds':sum(i['wall_s']for i in x),'max_stdout_bytes':max((i['bytes'] for i in x),default=0)}
s.update(new_panel={'first_runs':len(b),'first_matches':sum(i['match']for i in b),'first_discrepancies':[(i['i'],i['observer'],i['details']) for i in b if not i['match']], 'retry_runs':len(c),'retry_matches':sum(i['match']for i in c)},baseline={'run':len(d),'exact':sum(i['exact'] for i in d)},reader_mutations={'run':len(m),'caught':sum(i['caught'] is True for i in m)})
(p/'SUMMARY.json').write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n')
index={}
for n in ('replay.jsonl','added.jsonl','binder-retry.jsonl'):
 f=p/n;raw=f.read_bytes();b=base64.b64encode(lzma.compress(raw,preset=6)).decode();chunks=[]
 for i in range(0,len(b),80000):
  name=n+f'.{i//80000+1:02}.xz.b64';(p/name).write_text(b[i:i+80000]+'\n');chunks.append(name)
 index[n]={'chunks':chunks,'raw_bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'records':len(raw.split(b'\n'))-1,'encoding':'strip LF, concatenate base64 chunks, decode then xz decompress'}
 assert lzma.decompress(base64.b64decode(''.join((p/c).read_text().strip()for c in chunks)))==raw
 f.unlink()
(p/'ARCHIVE-0393.json').write_text(json.dumps(index,indent=2)+'\n')
