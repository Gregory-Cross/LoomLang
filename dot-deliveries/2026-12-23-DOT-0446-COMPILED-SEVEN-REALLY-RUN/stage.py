import pathlib,hashlib,json,csv,re,subprocess
q=pathlib.Path('.').resolve(); out=q/'delivery'; src=q/'inputs'; git=['git','--git-dir='+str(q.parent/'public-queue-r4/repo.git')]; base='93fdc265e41a1e910689d3c11165d84f41b45463'
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(path):return subprocess.check_output(git+['show',base+':'+path])
d=src/'dot-deliveries/2026-12-23-DOT-0436-SEVEN-OPERATIONS-REALLY-RUN'
p=src/'cloud-deliveries/2026-12-23-seven-in-todays-evaluator'
c=src/'cloud-deliveries/2026-12-23-seven-in-compiled-programs'
r=src/'cloud-deliveries/2026-12-23-review-of-compiled-seven'
records=[]
def stage(path,h,where):
 b=raw(path);assert sha(b)==h,(path,sha(b),h); f=q/'source'/path; f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 records.append({'path':path,'sha256':h,'bytes':len(b),'commit':base,'authority':where})
for x in json.loads((d/'EXTRA-SOURCE-BINDINGS.json').read_text()):
 assert x['commit']==base
 stage(x['path'],x['sha256'],'0446-bound 0436 EXTRA-SOURCE-BINDINGS.json')
for x in csv.DictReader((d/'COMPILER-PREIMAGE-AUDIT.tsv').open(),delimiter='\t'):
 stage(x['path'],x['base_bytes_sha256'],'0446-bound 0436 COMPILER-PREIMAGE-AUDIT.tsv base_bytes_sha256 (previous-card authorization is not current authority)')
(out/'EXTRA-SOURCE-BINDINGS.json').write_text(json.dumps(records,indent=2)+'\n')
auth={x['path'] for x in records}
patches=[p/'patches'/n for n in ('1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch')]+[r/'patches/1-bitwise.patch',c/'patches/2-mul-and-divmod.patch',c/'patches/3-development-tests.patch',r/'patches/4-kept-test.patch']
known_new=set(); audit=[]
for i,patch in enumerate(patches,1):
 s=patch.read_text()
 for b in re.split(r'(?m)^diff --git ',s)[1:]:
  n=re.match(r'a/(.*?) b/(.*?)\n',b).group(2)
  new='\nnew file mode ' in b
  status='new from sealed patch' if new else 'prior patch output' if n in known_new else 'verified base' if n in auth else 'MISSING BOUND PREIMAGE'
  if new:known_new.add(n)
  audit.append({'order':i,'patch':str(patch.relative_to(src)),'path':n,'status':status})
(out/'PATCH-PREIMAGES.json').write_text(json.dumps(audit,indent=2)+'\n')
for x in audit:
 if x['status'].startswith('MISSING'):print(x)
# For the evaluator only, apply exact patch order but omit the unbound non-build helper.
for patch in patches[:4]:
 args=['git','apply','--exclude=compiler/m2/development/stream_reference.py']
 for flag in ('--check',None):
  subprocess.run(args+([flag] if flag else [])+[str(patch)],cwd=q/'source',check=True)
post=[]
for x in records:
 if x['path'].startswith('reference/'):
  b=(q/'source'/x['path']).read_bytes();post.append({'path':x['path'],'sha256':sha(b),'bytes':len(b)})
(out/'PATCHED-REFERENCE-BINDINGS.json').write_text(json.dumps(post,indent=2)+'\n')
print('staged',len(records),'reference+compiler exact base inputs; evaluator patches applied')
