import panel,legacy,legacy2,legacy3,twin,os,sys,json,hashlib,subprocess,shutil,time,tempfile,pathlib
q=panel.q
faults=[
 ('short','program','| B8.Short -> ignore (Bits.grown ~site ~visit (Nat.of_int x))','| B8.Short -> ()','div-short-9-ample'),
 ('quotient','program','ignore (Bits.grown ~site ~visit (Nat.of_int qw));','();','div-quotient-9-ample'),
 ('remainder','program','ignore (Bits.grown ~site ~visit (Nat.of_int rw))','()','div-remainder-9-ample'),
 ('generic-grow','program','let width = if e4 s.profile then Bits.grown ~site ~visit construction else Bits.small construction in','let width = Bits.small construction in','mul-9-ample'),
 ('digit-at','program','Nat.compare n (Nat.of_int digits_bound) <= 0','Nat.compare n (Nat.of_int digits_bound) < 0','mul-8-ample'),
 ('input-at','driver','(((size) > (input_bound)))','(((size) >= (input_bound)))','input-4096'),
 ('input-above','driver','(((size) > (input_bound)))','false','input-4097'),
 ('depth-above','json_in','if depth >= depth_bound then','if depth > depth_bound then','depth-13'),
 ('depth-removed','json_in','if depth >= depth_bound then','if false then','depth-13'),
 ('occurrence-weak','program','Hashtbl.length checked >= walk_bound','Hashtbl.length checked > walk_bound','legacy-occurrence-25'),
 ('root-strict','program','if !steps > walk_bound then begin','if !steps >= walk_bound then begin','root-walk-24'),
 ('reserved-strict','program','if !reserved_total > walk_bound then excess r','if !reserved_total >= walk_bound then excess r','reserved-grounds-24'),
 ('root-removed','program','if !steps > walk_bound then begin','if false then begin','root-walk-25'),
 ('form-strict','program','(_loom_ord4_143290_0) > (_loom_ord4_143290_1)) then','(_loom_ord4_143290_0) >= (_loom_ord4_143290_1)) then','B4-forms-8'),
 ('completion-strict','program','(((count) > (event_bound)))','(((count) >= (event_bound)))','B13-completion-8'),
]
def run(ed,lo,hi):
 cases={n:b for n,b,_,_ in list(panel.full(ed))+list(legacy.cases(ed))+list(legacy3.cases(ed))}
 src=q/('twin-'+ed);base=src/'evaluator';all_detected=True
 for name,module,a,b,c in faults[lo:hi]:
  if c not in cases:continue
  t=time.monotonic();raw=cases[c];want=panel.capture(base,raw)
  with tempfile.TemporaryDirectory(dir=q) as td:
   dst=pathlib.Path(td)
   for p in src.iterdir():
    if p.suffix in ('.ml','.mli','.cmo','.cmi'):shutil.copy2(p,dst/p.name)
   f=dst/(module+'.ml');txt=f.read_text();assert txt.count(a)==1,(name,txt.count(a));f.write_text(txt.replace(a,b,1))
   srcsha=twin.digest(f)
   try:twin.build(dst,module);got=panel.capture(dst/'evaluator',raw)
   except Exception as e:
    print(json.dumps(dict(fault=name,case=c,status='INCOMPLETE',error=type(e).__name__,detail=str(e)[:180])),flush=True);all_detected=False;continue
   # stderr fatal text may mention program name only; exact record and intended diagnostics checked.
   matched=want[:3]==got[:3];all_detected &= not matched
   print(json.dumps(dict(fault=name,case=c,source_sha256=srcsha,expected_exit=want[0],mutant_exit=got[0],expected_bytes=len(want[1]),mutant_bytes=len(got[1]),expected_diag=want[2][:200],mutant_diag=got[2][:200],expected_sha=hashlib.sha256(want[1]).hexdigest(),mutant_sha=hashlib.sha256(got[1]).hexdigest(),detected=not matched,seconds=time.monotonic()-t)),flush=True)
 return all_detected
if __name__=='__main__':
 ed=sys.argv[1];lo,hi=map(int,sys.argv[2:]);run(ed,lo,hi)
