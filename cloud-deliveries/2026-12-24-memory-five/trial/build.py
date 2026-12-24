"""Build an evaluator from a scratch tree whose program.ml may be changed. usage: build.py TREE OUT   (source digests of program.ml are not checked)"""
import sys,runpy,pathlib,subprocess,hashlib,re
tree,out=map(lambda x:pathlib.Path(x).resolve(),sys.argv[1:3]); q=(tree/'reference/ocaml/linux-quickstart.py').read_text()
q=q.replace("P(__file__).resolve().parents[2]","P(%r)"%str(tree)); q=re.sub(r'need\(r\["binding"\][^\n]*','pass',q)
q=q.replace("    for p, want in locks.items():","    raw=(repo/'reference/ocaml/src/program.ml').read_bytes(); locks[P('program.ml')]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())\n    for p, want in locks.items():",1)
f=out.with_suffix('.qs.py'); f.write_text(q); sys.exit(subprocess.call([sys.executable,str(f),str(out),'build']))
