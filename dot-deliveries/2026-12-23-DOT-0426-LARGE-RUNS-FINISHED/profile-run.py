import stream as s
case=next(s.a_cases())
base=next(x for x in s.readrows(s.HERE/'RUNS.jsonl')if x['key']==case[0])
s.BIN=s.R/'profile-build/evaluator'
key,d,raw,m,source=case
out=s.run('profile-petersen',d,raw,m,'experimental timing sample')
out['same_raw']=out['record_sha256']==base['record_sha256'] and out['record_bytes']==base['record_bytes'] and out['exit']==0
(s.HERE/'PROFILE-RUN.json').write_bytes(s.enc(out))
print(out)
