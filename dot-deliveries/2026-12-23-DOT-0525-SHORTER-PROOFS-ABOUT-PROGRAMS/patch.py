import difflib,pathlib,json,hashlib,sys
q=pathlib.Path(sys.argv[1]);base=q/'inputs/reference/lean/E3';work=q/'work';out=q/'delivery';rep=q/'patch-replay'
paths={}
for n in ['ProofTools','SearchShort','Increasing']:
 p=f'LoomE3/Programs/{n}.lean';paths[p]=(work/p).read_text()
p='LoomE3.lean';paths[p]=(base/p).read_text()+''.join('import LoomE3.Programs.'+n+'\n' for n in ['ProofTools','SearchShort','Increasing'])
p='README.md';paths[p]=(base/p).read_text()+'''
## Reusable priced proof examples (candidate)
- Programs/ProofTools.lean: checked comparison, field and ruled-call combinators, with loop adapter.
- Programs/SearchShort.lean: same search program and exact price, reduced proof plumbing.
- Programs/Increasing.lean: a list is strictly increasing precisely when its program returns truth.1 at the derived exact price.
'''
p='THEOREMS.md';paths[p]=(base/p).read_text()+'''
### Reusing exact proof steps
SearchShort.correct proves the existing Search correctness statement (every natural and natural list; no schedule) with unchanged price and source program.
Increasing.correct proves Returns on every encoded finite natural list, at the exact recursive price; Increasing.enters verifies admission and Increasing.exact_spec identifies truth.1 with pairwise strict increase. Other shaped inputs and scheduled interruption are outside these theorem claims. A too-small allowance is not claimed to return a value.
'''
patch='';manifest=[]
for p,v in paths.items():
 b=base/p;old=b.read_text() if b.exists() else '';path='reference/lean/E3/'+p
 patch+=''.join(difflib.unified_diff(old.splitlines(keepends=True),v.splitlines(keepends=True),fromfile='a/'+path if b.exists() else '/dev/null',tofile='b/'+path))
 target=rep/path;target.parent.mkdir(parents=True,exist_ok=True)
 if b.exists():target.write_bytes(b.read_bytes())
 manifest.append({'path':path,'pre_sha256':hashlib.sha256(old.encode()).hexdigest() if b.exists() else None,'post_sha256':hashlib.sha256(v.encode()).hexdigest(),'bytes':len(v.encode())})
(out/'ProofTools.patch').write_text(patch)
(out/'PATCH-MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
