"""Read actual GCC writer objects only; count call targets/fixed-length evidence."""
import pathlib,sys,json,hashlib,re,subprocess
from pathlib import Path as P
from patches import transform
from study import RECIPES,ARMS
work,panel,inc,out=map(P,sys.argv[1:]);work=work.resolve();inc=inc.resolve()
raw=(panel/'chain-512.json').read_bytes();c=json.loads((work/'cases'/hashlib.sha256(raw).hexdigest()/'case.json').read_bytes())
u=work/'units'/c['unit'];units={k:(u/k).read_bytes() for k in c['hashes']}
headers=b''.join(units[k] for k in sorted(units) if k.endswith('.h'))
rows=[]
for recipe,base_flags in RECIPES.items():
 flags=base_flags+['-isystem',str(inc),'-I','.']
 for arm in ARMS:
  b=transform(arm)(units['m1_records.c'])
  key=hashlib.sha256(b+headers+(' '.join(flags)).encode()+bytes([0])).hexdigest()
  obj=work/'objects'/key/'unit.o';assert obj.exists()
  p=subprocess.run(['objdump','-dr',str(obj)],capture_output=True,check=True,timeout=3,text=True)
  text=p.stdout
  avail=re.search(r'^[0-9a-f]+ <available>:\n(.*?)(?=^[0-9a-f]+ <|\Z)',text,re.M|re.S)
  sample=[]
  if avail:
   for l in avail[1].splitlines():
    if re.search(r'call\s+.*<(put|append|remaining)>|mov\s+\$0x1,%edx',l):
     sample.append(l.strip().split('\t')[-1].strip())
  rows.append(dict(recipe=recipe,arm=arm,object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),object_bytes=obj.stat().st_size,
     calls_put=len(re.findall(r'\bcall\s+[^\n]*<put>',text)),calls_append=len(re.findall(r'\bcall\s+[^\n]*<append>',text)),
     strlen_relocations=len(re.findall(r'R_X86_64_(?:PLT32|PC32)\s+strlen(?:-|\+|\s)',text)),available_call_sample=sample))
out.write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:print(r['recipe'],r['arm'],r['calls_put'],r['calls_append'],r['strlen_relocations'],r['available_call_sample'][:3])
