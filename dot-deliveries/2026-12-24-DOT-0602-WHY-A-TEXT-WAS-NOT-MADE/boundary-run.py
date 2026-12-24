"""Static boundary checks only. No generated C executed."""
import sys,pathlib,json,hashlib
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);p=pathlib.Path(sys.argv[3]);sys.path.insert(0,str(T/'compiler/m2/machine'))
from judge import judge
import a1_emit
b=p.read_bytes();x=judge(b);r={'name':p.stem,'bytes':len(b),'sha':hashlib.sha256(b).hexdigest(),'judge':x['kind'],'count':x.get('count')}
try:
 c,_=a1_emit.emit(b,'production');r['compiler']='TEXT';r['text_sha']=hashlib.sha256(c).hexdigest();r['text_bytes']=len(c)
except Exception as e:r['compiler']='NO_TEXT';r['compiler_reason']=str(e)[:120]
print(json.dumps(r))
