import hashlib,json,pathlib,subprocess,shutil
Q=pathlib.Path(__file__).resolve().parents[1];D=Q/'delivery';S=Q/'suite';G=Q.parent/'public-queue-r4/repo.git';SHA=lambda b:hashlib.sha256(b).hexdigest()
source='cloud-deliveries/2026-12-22-tests-for-the-freeze';commit='7e886442520efec97ae880691c9aee405ba01609';base='e28a039cd2a833427b9fce6cfe2321a429c5151c'
def git(*a):return subprocess.check_output(['git',f'--git-dir={G}',*a])
files=json.loads((Q/'public-inputs.json').read_bytes())['files'];checked=[]
for r in files:
 p=Q/'inputs'/r['path'];b=p.read_bytes();assert SHA(b)==r['sha256'] and len(b)==r['bytes'],r['path'];checked.append(r)
print('explicit bindings',len(checked))
for name in git('ls-tree','-r','--name-only',commit,source+'/set',source+'/rules/sentences.tsv',source+'/run_set.py',source+'/tools/observe.py',source+'/tools/compiled.py',source+'/faults/SIGNS.jsonl').decode().splitlines():
 b=git('show',commit+':'+name);rel=name.removeprefix(source+'/');p=S/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);checked.append({'commit':commit,'path':name,'sha256':SHA(b),'bytes':len(b)})
print('suite',len(list((S/'set').glob('*.json'))))
# Only exact public source tree blobs required for the existing compiler stage; bind the full authorized subtree.
for name in git('ls-tree','-r','--name-only',base,'reference/ocaml').decode().splitlines():
 b=git('show',base+':'+name);checked.append({'commit':base,'path':name,'sha256':SHA(b),'bytes':len(b)})
# Deduplicate identical descriptors by full source identity. Source binaries are derived workshop artifacts, not repo blobs.
checked=list({(r['commit'],r['path']):r for r in checked}.values())
name=source+'/more/EXPECTED.jsonl'; b=git('show',commit+':'+name); assert SHA(b)=='841c08a43fab35818003c5bfadd202e2b76f6fc14a86d7be16402a5eddc5d5dd'; checked.append({'path':name,'commit':commit,'bytes':len(b),'sha256':SHA(b)})
(D/'INPUT_BINDINGS.json').write_text(json.dumps({'number':326,'base':base,'files':checked},separators=(',',':'))+'\n')
print('total unique',len(checked),'input seal bytes',(D/'INPUT_BINDINGS.json').stat().st_size)
