"""Build exact candidate grown set in scratch; no repo writes, no raw record delivery."""
import pathlib,json,csv,lzma,hashlib,sys,shutil,subprocess
r=pathlib.Path(sys.argv[1]);w=r/'work';before=w/'compiler/m2/editions/E4/tests';after=w/'grown-tests';d=r/'delivery'
h=lambda b:hashlib.sha256(b).hexdigest()
shutil.copytree(before,after)
adds=list(csv.DictReader((w/'added-set.tsv').open(),delimiter='\t'));starts=(w/'final-added-starts.jsonl').read_bytes().split(b'\n')[:-1]
rec=[json.loads(l) for l in (w/'final-records.jsonl').open()];comp=[json.loads(l) for l in (w/'final-comparison.jsonl').open()]
assert len(adds)==len(starts)==272 and len(rec)==len(comp)==544 and all(x['agree'] for x in comp)
wants={l.split('\t')[0]:l.split('\t')[1] for l in next(r.glob('inputs/cloud-deliveries/*what-tests-miss/results/wants.tsv')).read_text().splitlines()}
def append(f,b):
 with (after/f).open('ab') as q:q.write(b)
append('starts.jsonl',b''.join(x+b'\n' for x in starts))
for i,(s,b) in enumerate(zip(adds,starts)):
 name=s['name'];x=comp[2*i];assert x['name']==name and x['observer']=='ordinary'
 fact=wants[name]+'. Final page: '+x['ending']
 if x['ending']=='return':fact+='; result '+str(x['public'].get('result'))
 if x['ending']=='stop':fact+='; '+str(x['detail'].get('axis',x['detail'].get('after','ordered')))
 if x['ending']=='pre-entry':fact+='; '+str(x['detail'].get('cause',''))
 fact=fact.replace('\t',' ').replace('\n',' ')
 line=[name,'small',s['from'],s['key'],s['section'],fact,'1',h(b+b'\n')]
 append('SET.tsv',('\t'.join(line)+'\n').encode());append('KEYS.tsv',(name+'\t'+s['key']+'\n').encode())
for x,(name,o,text) in zip(comp,rec):
 b=text.encode();assert x['name']==name and x['observer']==o and x['bytes']==len(b) and x['model_sha']==h(b)
 append('expected.tsv',('\t'.join(map(str,[name,o,x['model_exit'],len(b),h(b)]))+'\n').encode())
oldraw=lzma.decompress((before/'records.jsonl.xz').read_bytes());newraw=(w/'final-records.jsonl').read_bytes()
# Exact canonical triple encoding (already written with separators no spaces)
(after/'records.jsonl.xz').write_bytes(lzma.compress(oldraw+newraw,format=lzma.FORMAT_XZ,preset=6))
p=after/'README.md';s=p.read_text();assert '178 documents'in s and 'all 564'in s;s=s.replace('178 documents','450 documents').replace('all 564','all 836')
p.write_text(s)
# SHA order retained as in prior table.
names=[l.split('  ',1)[1] for l in (before/'SHA256SUMS').read_text().splitlines()]
(after/'SHA256SUMS').write_text(''.join(h((after/n).read_bytes())+'  '+n+'\n' for n in names))
# Exact text-only unified patch with standard repo-relative paths, no raw archive bytes.
patch=b''
for n in ('KEYS.tsv','README.md','SET.tsv','SHA256SUMS','expected.tsv','starts.jsonl'):
 a=before/n;b=after/n
 q=subprocess.run(['diff','-u','--label','a/compiler/m2/editions/E4/tests/'+n,'--label','b/compiler/m2/editions/E4/tests/'+n,str(a),str(b)],capture_output=True)
 assert q.returncode==1
 patch+=('diff --git a/compiler/m2/editions/E4/tests/'+n+' b/compiler/m2/editions/E4/tests/'+n+'\n').encode()+q.stdout
(w/'grown-text.patch').write_bytes(patch)
# digest manifest of before/after for all actual files; archive recipe verifies full digest.
manifest=[]
for n in names+['SHA256SUMS']:
 a=(before/n).read_bytes();b=(after/n).read_bytes();manifest.append(dict(path=n,before_sha=h(a),after_sha=h(b),before_bytes=len(a),after_bytes=len(b)))
(d/'GROWN-BINDINGS.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('docs',len(adds)+564,'small',178+272,'observers',2*(len(adds)+564),'archive',h((after/'records.jsonl.xz').read_bytes()),'patch bytes',len(patch),'sha',h(patch))
