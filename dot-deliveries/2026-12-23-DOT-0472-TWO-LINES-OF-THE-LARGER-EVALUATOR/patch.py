import pathlib,shutil,difflib,hashlib,json
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';old=q/'peer/reference/ocaml/src/program.ml'
# Work/Construction checks, Core.reserve and take_hold are unchanged; hold schedule beats digit limit.
a=old.read_text();needle='''    begin_stage view hold;
    (* probe only *)Core.phase "Stage";(* end probe only *)
    let width = match row with `Mul | `Bits Shl -> Bits.grown ~site ~visit construction | _ -> Bits.small construction in'''
new='''    (* E4-e: an allowance refusal or a planned hold stop has priority.
       Check the actual result width, before any Stage allocation or publication.
       E3 keeps its established unbounded-by-this-policy behavior. *)
    let width = if e4 s.profile then Bits.grown ~site ~visit construction else Bits.small construction in
    begin_stage view hold;
    (* probe only *)Core.phase "Stage";(* end probe only *)'''
assert a.count(needle)==1;b=a.replace(needle,new)
# source patch only; other source guard/tag pins not regenerated (review integration step).
(d/'width.patch').write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/reference/ocaml/src/program.ml',tofile='b/reference/ocaml/src/program.ml')))
# stage by same regular stripping rules with explicitly recorded author source hash
import importlib.util
rpath=q/'peer/reference/ocaml/run.py';sp=importlib.util.spec_from_file_location('stager',rpath);r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r)
H=lambda x:hashlib.sha256(x).hexdigest()
src=b.encode();output=r.guard_profile(r.program_profile(src,False,dict(bytes=len(src),sha256=H(src)),'program.ml'),False)
before=(q/'old-prepared/staged/program.ml').read_bytes()
for kind,raw in [('new',output),('probe-old',before.replace(b'let digits_bound = 8_000_000',b'let digits_bound = 8')),('probe-new',output.replace(b'let digits_bound = 8_000_000',b'let digits_bound = 8'))]:
 pp=q/(kind+'-prepared')/'staged';shutil.copytree(q/'old-prepared/staged',pp,dirs_exist_ok=True);(pp/'program.ml').write_bytes(raw)
(d/'PATCH-BINDINGS.json').write_text(json.dumps(dict(old_source=H(a.encode()),new_source=H(src),old_stage=H(before),new_stage=H(output),probe_source='threshold 8 only, not actual build'),indent=2)+'\n')
