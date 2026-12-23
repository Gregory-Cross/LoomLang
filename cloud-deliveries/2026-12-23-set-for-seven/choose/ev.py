"""ev.run(evaluator, [(doc, observer)]) -> [(exit, stdout, err)] in parallel through batch"""
import subprocess,json,os,tempfile
B=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'batch')
def run(ev,jobs,sec=10,n=3,hash=False):
    lines=[]
    for d,o in jobs:
        j=json.loads(d); lines.append(f"{o}\t{j['batch']}/{j['start']}\t{d}\n")
    data=''.join(lines).encode(); env=dict(os.environ,**({'HASH':'1'} if hash else {})); ps=[]; fs=[]
    for i in range(n):
        fi=tempfile.TemporaryFile(); fi.write(data); fi.seek(0); fo=tempfile.TemporaryFile(); fs.append(fo)
        ps.append(subprocess.Popen([B,ev,str(i),str(n),str(sec)],stdin=fi,stdout=fo,env=env))
    out=[None]*len(jobs)
    for p,fo in zip(ps,fs):
        assert p.wait()==0; fo.seek(0)
        for l in fo.read().split(b'\n'):
            if l: i,x,o,e=l.split(b'\t',3); out[int(i)]=(x.decode(),(o if hash else o.replace(b'\x1e',b'\n')).decode(),e.decode())
    assert None not in out; return out
