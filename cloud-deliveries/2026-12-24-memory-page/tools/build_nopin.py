import sys,runpy,pathlib,subprocess,shutil
repo,out=map(pathlib.Path,sys.argv[1:3])
t=(repo/'reference/ocaml/linux-quickstart.py').read_text()
t=t.replace('repo, out, mode = P(__file__).resolve().parents[2]','repo, out, mode = P(%r)'%str(repo))
import re
t=re.sub(r'need\(r\["binding"\][^\n]*','pass',t)
open(sys.argv[3],'w').write(t)
