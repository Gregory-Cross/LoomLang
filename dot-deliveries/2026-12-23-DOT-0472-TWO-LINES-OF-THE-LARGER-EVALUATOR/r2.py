import pathlib,shutil,difflib,hashlib,json,importlib.util,subprocess
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';H=lambda b:hashlib.sha256(b).hexdigest()
a=(q/'source-width.ml').read_text()
needle='''    let result_source label ref_ = obj ["kind",str label;"reference",reference_json ref_] in
    begin_stage view hold;
    let fresh = fresh_name in'''
guard='''    (* A decimal admission can exceed the binary formation ceiling.
       Charge both division widths individually, not the tuple or total price.
       The zero-divisor case shares the admitted dividend, forming no large natural. *)
    (if e4 s.profile then match plan.route with
     | B8.Short -> ignore (Bits.grown ~site ~visit (Nat.of_int x))
     | B8.Funded -> let qw,rw = Option.get measured_widths in
         ignore (Bits.grown ~site ~visit (Nat.of_int qw));
         ignore (Bits.grown ~site ~visit (Nat.of_int rw))
     | _ -> ());
'''
assert a.count(needle)==1;b=a.replace(needle,guard+needle)
(d/'width-r2.patch').write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml')))
base=(q/'peer/reference/ocaml/src/program.ml').read_text()
(d/'width-final.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),b.splitlines(True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml')))
# existing division patch applies to same amended source, exact hunk context validated
tmp=q/'source-final-width.ml';tmp.write_text(b)
j=q/'source-final-combined.ml';j.write_text(b)
r=subprocess.run(['patch','--batch','--fuzz=0',str(j),str(d/'division.patch')],check=True,capture_output=True,text=True);print(r.stdout)
# Patch offsets here reflect inserted 11 lines; no fuzzy application. Verify actual diff equals the four intended textual replacements, with original guard intact.
assert 'fuzz' not in r.stdout.lower();c=j.read_text();assert guard in c
(d/'combined-final.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),c.splitlines(True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml')))
rpath=q/'peer/reference/ocaml/run.py';sp=importlib.util.spec_from_file_location('stager',rpath);r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r)
rows=[]
for n,s in [('r2',b),('combined',c),('probe-r2',b.replace('let digits_bound = 8_000_000','let digits_bound = 8'))]:
 bb=s.encode();out=r.guard_profile(r.program_profile(bb,False,dict(bytes=len(bb),sha256=H(bb)),'program.ml'),False)
 p=q/(n+'-prepared')/'staged';shutil.copytree(q/'old-prepared/staged',p,dirs_exist_ok=True);(p/'program.ml').write_bytes(out)
 rows.append(dict(name=n,source_sha256=H(bb),regular_sha256=H(out)))
(d/'R2-BINDINGS.json').write_text(json.dumps(rows,indent=2)+'\n')
