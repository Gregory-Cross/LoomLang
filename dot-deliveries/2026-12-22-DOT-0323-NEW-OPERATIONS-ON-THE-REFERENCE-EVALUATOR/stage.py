"""Read only the explicitly authorized feefe95b reference/ocaml tree; verify Git blob identity."""
import hashlib,subprocess,pathlib,json,sys
D=pathlib.Path(__file__).resolve().parent
pin='feefe95b36d9004145eb0fa0bf2057ff9417573e'
repo=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]).resolve()
def git(*a):return subprocess.check_output(['git','--git-dir='+str(repo),*a])
assert git('rev-parse',pin).decode().strip()==pin
tree=git('ls-tree','-rz',pin,'--','reference/ocaml')
rows=[]
for line in tree.split(b'\0'):
 if not line:continue
 meta,p=line.split(b'\t',1);mode,typ,oid=meta.decode().split()
 p=p.decode();assert p.startswith('reference/ocaml/') and typ=='blob' and mode in ('100644','100755')
 b=git('cat-file','blob',oid);assert hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==oid
 q=out/p;assert not q.exists();q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 rows.append(dict(path=p,commit=pin,git_blob=oid,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
(D/'BASE-INPUTS.json').write_text(json.dumps(dict(pin=pin,files=rows),indent=2)+'\n')
print('pinned base path count',len(rows),'Git tree',git('rev-parse',pin+':reference/ocaml').decode().strip(),'src tree',git('rev-parse',pin+':reference/ocaml/src').decode().strip())
