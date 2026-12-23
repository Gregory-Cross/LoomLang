"""python3 -B check_new.py BASE FAULTS_DIR... : the answers of BASE/ref on new-documents/, and which new documents answer otherwise under each faulted ref."""
import json,subprocess,sys
from pathlib import Path
D=sorted((Path(__file__).resolve().parent/"new-documents").glob("*.json"))
def ask(ref,p,o):
    raw=p.read_bytes()[:-1]; q=json.loads(raw)
    r=subprocess.run([ref,q["batch"]+"/"+q["start"],o,"program-stdin",str(len(raw))],input=raw,capture_output=True,timeout=20); return r.returncode,r.stdout,r.stderr
O=("ordinary","linked-exact"); base={(p.stem,o):ask(Path(sys.argv[1])/"ref",p,o) for p in D for o in O}
for d in sys.argv[2:]:
    bad=sorted({p.stem for p in D for o in O if ask(Path(d)/"ref",p,o)!=base[p.stem,o]})
    print(Path(d).name,len(bad),*bad[:6])
