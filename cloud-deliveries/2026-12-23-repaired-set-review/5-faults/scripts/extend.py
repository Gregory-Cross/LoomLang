"""extend.py E3 NEW-DOCUMENTS TODAY-EVALUATOR DECIDED-EVALUATOR OUT: a copy of the set with these documents and their answers, sealed anew."""
import gzip,json,shutil,subprocess,sys,hashlib
from pathlib import Path
src,new,today,decided,out=map(Path,sys.argv[1:])
if out.exists(): shutil.rmtree(out)
shutil.copytree(src,out,ignore=shutil.ignore_patterns('__pycache__')); T=out/'tests'
sys.path.insert(0,str(T)); sys.dont_write_bytecode=True
import run as R
rows=[]; rec={"decided":[],"today":[]}
for f in sorted(new.glob('*.json')):
    raw=f.read_bytes(); assert raw.endswith(b'}\n'); d=json.loads(raw); assert d["start"]==f.stem
    row=dict(name=f.stem,source="repaired-set-review, 5-faults",document=hashlib.sha256(raw).hexdigest())
    for rule,ref in (("decided",decided),("today",today)):
        row[rule]={}
        for o in R.OBSERVERS:
            code,o_,err=R.ask(str(ref.resolve()),raw[:-1],d["batch"]+"/"+d["start"],o) if hasattr(R,'ask') else (lambda p:(p.returncode,p.stdout,p.stderr.decode().strip()))(subprocess.run([str(ref.resolve()),d["batch"]+"/"+d["start"],o,"program-stdin",str(len(raw)-1)],input=raw[:-1],capture_output=True))
            if code==0:
                row[rule][o]=dict(ending=R.ending(0,o_,""),exit=0,sha256=hashlib.sha256(o_).hexdigest()); rec[rule].append([f.stem,o,o_.decode()])
            else: row[rule][o]=dict(ending=R.ending(2,b"",err),exit=code,words=err)
    rows.append(row); shutil.copy(f,T/'documents'/f.name)
lines=[json.dumps(r,ensure_ascii=False) for r in rows]
Path('expected-new.jsonl').write_text("\n".join(lines)+"\n",encoding='utf-8')
old=(T/'expected.jsonl').read_text(encoding='utf-8').splitlines()
(T/'expected.jsonl').write_text("\n".join(sorted(old+lines,key=lambda l:json.loads(l)["name"]))+"\n",encoding='utf-8')
for rule in rec:
    p=T/('records-%s.jsonl.gz'%rule); t=gzip.decompress(p.read_bytes())
    p.write_bytes(gzip.compress(t+"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rec[rule]).encode(),mtime=0))
c=json.loads((T/'compiled.json').read_text()); 
c["not_run"]["operand-in-the-else-of-an-analysis-in-a-rule-is-an-analysis"]=dict(kind="rules",reason="the compiler has no definitions by rules yet")
for o in R.OBSERVERS: c["words"].setdefault("two-grounds-a-choice-declared-twice-and-a-stored-number-out-of-range",{})[o]="m1 child: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined"
(T/'compiled.json').write_text(json.dumps(c,ensure_ascii=False,indent=1)+"\n")
