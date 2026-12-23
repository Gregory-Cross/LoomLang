import pathlib,shutil,difflib,hashlib,json,importlib.util
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';old=q/'peer/reference/ocaml/src/program.ml'
# Derive exact width-postimage using the published patch, then apply only secondary refinement.
import subprocess
tmp=q/'source-width.ml';tmp.write_bytes(old.read_bytes());subprocess.run(['patch','--batch','--fuzz=0',str(tmp),str(d/'width.patch')],check=True,capture_output=True)
a=tmp.read_text()
a0='  let scheduled_division ~quotient_width ~a ~b read ='
b0='  let scheduled_division ~quotient_width ~remainder_width ~a ~b read ='
a1='''    let rwidth = ref 0 in
    for place=b-1 downto 0 do
      if !rwidth=0 && (buffer.(place)=1 || place=0) then rwidth := place+1
    done;
    {qwidth= !qwidth; rwidth= !rwidth;
     digits=Option.map (fun bits -> bits, Array.init !rwidth (fun place -> buffer.(place)=1)) quotient}'''
b1='''    let remainder = Option.map (fun width -> Array.make width false) remainder_width in
    let rwidth = ref 0 in
    for place=b-1 downto 0 do
      let bit = buffer.(place)=1 in
      if !rwidth=0 && (bit || place=0) then rwidth := place+1;
      Option.iter (fun bits -> if place < Array.length bits then bits.(place) <- bit) remainder
    done;
    {qwidth= !qwidth; rwidth= !rwidth;
     digits=Option.map (fun bits -> bits, Option.get remainder) quotient}'''
a2='''        let divide = if e4 s.profile then B8.scheduled_division else B8.division in
        let measured = divide ~quotient_width:None ~a:x ~b:y (digit "SizePass") in'''
b2='''        let measured = if e4 s.profile
          then B8.scheduled_division ~quotient_width:None ~remainder_width:None ~a:x ~b:y (digit "SizePass")
          else B8.division ~quotient_width:None ~a:x ~b:y (digit "SizePass") in'''
a3='''            let divide = if e4 s.profile then B8.scheduled_division else B8.division in
            let pass = divide ~quotient_width:(Some qw) ~a:x ~b:y (digit "Stage") in'''
b3='''            let pass = if e4 s.profile
              then B8.scheduled_division ~quotient_width:(Some qw) ~remainder_width:(Some rw) ~a:x ~b:y (digit "Stage")
              else B8.division ~quotient_width:(Some qw) ~a:x ~b:y (digit "Stage") in'''
b=a
for old,new in [(a0,b0),(a1,b1),(a2,b2),(a3,b3)]:assert b.count(old)==1,old;b=b.replace(old,new)
(d/'division.patch').write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml')))
rpath=q/'peer/reference/ocaml/run.py';sp=importlib.util.spec_from_file_location('stager',rpath);r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r)
H=lambda x:hashlib.sha256(x).hexdigest()
output=r.guard_profile(r.program_profile(b.encode(),False,dict(bytes=len(b.encode()),sha256=H(b.encode())),'program.ml'),False)
p=q/'division-prepared/staged';shutil.copytree(q/'new-prepared/staged',p,dirs_exist_ok=True);(p/'program.ml').write_bytes(output)
(d/'DIVISION-BINDINGS.json').write_text(json.dumps(dict(old_source=H(a.encode()),new_source=H(b.encode()),new_regular=H(output)),indent=2)+'\n')
