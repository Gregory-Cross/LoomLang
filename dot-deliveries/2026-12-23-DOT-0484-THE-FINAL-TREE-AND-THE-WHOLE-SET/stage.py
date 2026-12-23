import pathlib,hashlib,json,shutil,subprocess,re
q=pathlib.Path(__file__).resolve().parent.parent;d=q/'delivery';sha=lambda b:hashlib.sha256(b).hexdigest()
data=json.loads((q/'public-inputs.json').read_text())
for x in data['files']:
 b=(q/'inputs'/x['path']).read_bytes();assert sha(b)==x['sha256'] and len(b)==x['bytes'],x['path']
print('verified',len(data['files']),flush=True)
dest=q/'source';dest.mkdir(exist_ok=False)
for x in data['files']:
 if x['commit']!=data['pin']:continue
 p=dest/x['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q/'inputs'/x['path'],p)
base={p.relative_to(dest).as_posix():sha(p.read_bytes()) for p in dest.rglob('*') if p.is_file()}
c=q/'inputs/cloud-deliveries';e=c/'2026-12-23-seven-in-todays-evaluator';m=c/'2026-12-23-seven-in-compiled-programs';r=c/'2026-12-23-review-of-compiled-seven';a=next((q/'inputs/dot-deliveries').glob('*0471*'));b=next((q/'inputs/dot-deliveries').glob('*0472*'));l=next((q/'inputs/dot-deliveries').glob('*0482*'));s=c/'2026-12-23-set-for-seven'
ps=[e/'patches'/n for n in ['1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch']]+[b/'combined-final.patch',r/'patches/1-bitwise.patch',m/'patches/2-mul-and-divmod.patch',m/'patches/3-development-tests.patch',a/'repair-a.patch',l/'limit.patch',s/'patches/reports-of-a4.patch']
rows=[]
for p in ps:
 row={'patch':p.relative_to(q/'inputs').as_posix(),'sha256':sha(p.read_bytes())}
 z=subprocess.run(['git','apply','--check','--verbose',str(p)],cwd=dest,capture_output=True,text=True)
 log=z.stdout+z.stderr
 row.update(check_exit=z.returncode,diagnostic=log)
 if z.returncode or re.search(r'offset|fuzz',log,re.I):
  row['status']='STOPPED';rows.append(row);break
 subprocess.run(['git','apply',str(p)],cwd=dest,check=True)
 row['status']='applied';rows.append(row)
for p in ps[len(rows):]:
 rows.append({'patch':p.relative_to(q/'inputs').as_posix(),'sha256':sha(p.read_bytes()),'status':'NOT RUN'})
new={p.relative_to(dest).as_posix():sha(p.read_bytes()) for p in dest.rglob('*') if p.is_file()}
(d/'PATCH-RESULTS.json').write_text(json.dumps(rows,indent=2)+'\n')
(d/'TREE-SHA256.tsv').write_text('path\tbefore\tafter\n'+''.join(f'{k}\t{base.get(k,"-")}\t{new.get(k,"-")}\n' for k in sorted(base.keys()|new.keys())))
for row in rows: print(row['status'],row['patch'],row.get('diagnostic',''),flush=True)
