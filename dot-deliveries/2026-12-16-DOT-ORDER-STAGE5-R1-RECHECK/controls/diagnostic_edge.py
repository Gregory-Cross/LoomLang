"""Malformed inserted flag without a usable file name. Run: python -B diagnostic_edge.py FRESH_DIR"""
from pathlib import Path
import json, sys, tempfile, subprocess, shutil, resource
resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
root=Path(sys.argv[1]).resolve()
base=root/'check'
out=[]
with tempfile.TemporaryDirectory(dir='.') as tmp:
    d=Path(tmp)
    shutil.copytree(base/'scans',d/'scans')
    shutil.copytree(root/'tools',d/'tools')
    tsv=d/'scans/regular.tsv'
    original=tsv.read_bytes()
    ed=d/'tools/edition5.json'
    raw=ed.read_bytes()
    # Exact current Nat flag row with only the file label cleared; insert before it.
    line=next(s for s in original.splitlines(keepends=True) if s.startswith(b'P\tnat.ml\t1214\t'))
    for mode in ('tsv','edition','edition_missing_name_control'):
        tsv.write_bytes(original)
        ed.write_bytes(raw)
        if mode=='tsv':
            tsv.write_bytes(original.replace(line,line.replace(b'nat.ml',b'')+line,1))
        else:
            x=json.loads(raw)
            flags=x['check']['flags']['regular']
            new=dict(flags[0])
            if mode=='edition':new['file']=''
            else:new.pop('file')
            flags.insert(0,new)
            ed.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        c=subprocess.run([sys.executable,'-B',str(d/'tools/stage5.py'),'check',str(base/'root'),str(base/'typed'),str(d/'scans')],capture_output=True,timeout=60)
        assert c.returncode==1 and not c.stdout and len(c.stderr.splitlines())==1
        diag=json.loads(c.stderr)
        out.append({'case':mode,'exit':c.returncode,'diagnostic':diag})
print(json.dumps(out,indent=2))
