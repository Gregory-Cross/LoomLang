"""Parser-only control for M1 PREPARED. Run from a private empty directory.
python3 -B a6_grammar.py PATH_TO_CHECKOUT OCAMLC OCAMLRUN [LOCK_FILE]
Set 1024 MiB cap and hold compile/run slot per local policy. No packet, launch or release claim.
"""
from pathlib import Path
import subprocess,sys,shutil,hashlib,tempfile,fcntl
repo=Path(sys.argv[1]).resolve()
ocamlc,ocamlrun=(str(Path(x).resolve()) for x in sys.argv[2:4])
sys.path.insert(0,str(repo/'compiler/m1/integration'))
from reference_input import Reader,Refusal
src=repo/'reference/ocaml/b3-program-starts.json'
a=src.read_bytes().splitlines()[1].removesuffix(b",")
assert a.startswith(b'{"batch":"B3","start":"G01"')
b=a.replace(b'"batch":',br'"b\u0061tch":',1)
assert b!=a
driver=r'''
let () =
  let raw = In_channel.input_all stdin in
  let d = M1_data.parse raw in
  let baseline = In_channel.with_open_bin "control.json" In_channel.input_all in
  assert (M1_data.wire d = baseline);
  Printf.printf "m1 wire=control sha256=%s batch=%s " (Sha256.hex (M1_data.wire d)) (M1_data.str (M1_data.field "batch" d));
  match Json_in.scan ~observe:(fun _ _ -> ()) raw with
  | Ok _ -> Printf.printf "reference=ok\n"
  | Error e -> Printf.printf "reference=reject@%d %s\n" e.offset e.reason
'''
with open(sys.argv[4] if len(sys.argv)>4 else "native.lock","a") as lock, tempfile.TemporaryDirectory(dir=".") as tmp:
    fcntl.flock(lock,fcntl.LOCK_EX)
    srcs = ["compiler/src/sha256.ml","compiler/m1/m1_data.ml"] + ["reference/ocaml/src/"+s+".ml" for s in ("nat","json","json_in")]
    for p in srcs: shutil.copyfile(repo/p, Path(tmp)/Path(p).name)
    (Path(tmp)/"control.json").write_bytes(a)
    (Path(tmp)/'probe.ml').write_text(driver)
    print('OCaml bytecode',subprocess.check_output([ocamlc,"-version"],text=True).strip())
    subprocess.run([ocamlc,"-o","probe",*[Path(p).name for p in srcs],"probe.ml"],cwd=tmp,check=True)
    for name,raw in [('G01',a),('G01-escaped-key',b)]:
        print(name,'raw bytes=',len(raw),'sha256=',hashlib.sha256(raw).hexdigest())
        res=subprocess.check_output([ocamlrun,'probe'],input=raw,cwd=tmp).decode().strip()
        print(res)
        if raw==a:
            assert 'reference=ok' in res; main=res.split(' reference=')[0]
            assert Reader(raw).document()['batch']=='B3'
            print('integrated reader=ok')
        else:
            assert 'reference=reject@3' in res and main==res.split(' reference=')[0]
            try: Reader(raw).document()
            except Refusal as e:
                assert e.offset==3 and e.reason=='escape sequences are not accepted'
                print('integrated reader=reject@'+str(e.offset),e.reason)
            else: raise AssertionError('escaped key admitted')
