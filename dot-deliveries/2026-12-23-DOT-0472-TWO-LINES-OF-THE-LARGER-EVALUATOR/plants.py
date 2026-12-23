import pathlib,shutil,json,hashlib
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';p=q/'probe-new-prepared/staged';a=(p/'program.ml').read_text()
needle='    let width = if e4 s.profile then Bits.grown ~site ~visit construction else Bits.small construction in\n'
assert a.count(needle)==1
mutants={
 'reject-equal':a.replace('if Nat.compare n (Nat.of_int digits_bound) <= 0 then small n else begin','if Nat.compare n (Nat.of_int digits_bound) < 0 then small n else begin'),
 'early':a.replace(needle,'').replace('    if ((Nat.compare (construction) (available_construction) > 0)) then begin','    '+needle.strip()+'\n    if ((Nat.compare (construction) (available_construction) > 0)) then begin'),
 'e3-leak':a.replace(needle,'    let width = Bits.grown ~site ~visit construction in\n')
}
# exact stage spelling of construction compare, inspect if not matched rather than guess
if needle not in mutants['early'] and 'let width = if e4 s.profile then Bits.grown ~site ~visit construction else Bits.small construction in' not in mutants['early']:
 import re
 m=re.search(r'^    if .*construction.*>.*available_construction.* then begin$',a,re.M);assert m, 'construction compare'
 mutants['early']=a.replace(needle,'').replace(m.group(0),needle+m.group(0),1)
rows=[]
for n,b in mutants.items():
 assert b!=a
 t=q/(n+'-prepared')/'staged';shutil.copytree(p,t,dirs_exist_ok=True);(t/'program.ml').write_text(b)
 rows.append(dict(name=n,sha256=hashlib.sha256(b.encode()).hexdigest()))
(d/'PLANT-BINDINGS.json').write_text(json.dumps(rows,indent=2)+'\n')
