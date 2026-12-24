from pathlib import Path
import json, subprocess,tempfile,shutil
q=Path(__file__).resolve().parent; sh=Path('reference/lean/E3-shelf')
cases=[
("wrong fourth read branch","TableMath","else if i=2 then c else e","else if i=2 then c else c"),
("wrong fourth replacement","TableMath","else .fork a b c v","else .fork a b v e"),
("empty key accepts any payload","Raw","if isEmpty payload then\n          match t with\n          | .case c' 0 v","if true then\n          match t with\n          | .case c' 0 v"),
("always replace first position","Raw","if i=j-1 then t' else get t i","if i=0 then t' else get t i"),
("changed generated get literal","Program",'(.lit ⟨"read", "branch0_at"⟩ (.nat 0))','(.lit ⟨"read", "branch0_at"⟩ (.nat 1))'),
("store price off by one","TablePrice","34*k.length+v.h+3,5*k.length+2","34*k.length+v.h+4,5*k.length+2"),
("weaken actual whole theorem","WholeRaw2","rawMain x=some v := by\n  rw [← main_raw]","True := by\n  rw [← main_raw]"),
("source changes depth subtraction","SRC",None,None)
]
def main():
 base=q/'patched';pins=json.loads((base/sh/'checks/table_pins.json').read_text())
 with tempfile.TemporaryDirectory(dir=q) as tmp:
  temp=Path(tmp)
  for f in list(pins)+[str(sh/'checks/table_pins.json'),str(sh/'checks/table_verify.py')]:
   to=temp/f;to.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(base/f,to)
  for n,(title,mod,old,new) in enumerate(cases,1):
   f=sh/f'Shelf/Table/{mod}.lean' if mod!='SRC' else Path('examples/14-changing-table/program.json')
   p=temp/f;b=p.read_text()
   if mod=='SRC':
    doc=json.loads(b);doc['program']['definitions']['zeros']['sites']['fewer'][2].reverse();m=json.dumps(doc)
   else:
    assert b.count(old)==1,(title,b.count(old))
    m=b.replace(old,new)
   p.write_text(m)
   r=subprocess.run(['python',str(temp/sh/'checks/table_verify.py')],capture_output=True,text=True)
   assert r.returncode!=0,title
   print(title,'REFUSED',r.stderr.strip(),flush=True)
   if n<=4:
    d=q/'fault-lean';d.mkdir(exist_ok=True);(d/f'{n}.lean').write_text(m)
   p.write_text(b)
if __name__=='__main__':main()
