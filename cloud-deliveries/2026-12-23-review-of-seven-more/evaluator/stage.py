import sys,re,pathlib
sys.path.insert(0,sys.argv[1]+'/reference/ocaml'); sys.dont_write_bytecode=True
import run,hashlib
src=pathlib.Path(sys.argv[1]+'/reference/ocaml/src'); out=pathlib.Path('.')
for m in run.MODULES:
    for ext in('.ml','.mli'):
        n=m+ext; p=src/n
        if n=='probe_switch.ml': p=src/'probe_switch_regular.ml'
        if not p.exists(): continue
        d=p.read_bytes()
        if n in run.READ_REGIONS or n=='program.ml':
            d=run.program_profile(d,False,{'bytes':len(d),'sha256':run.sha256(d)},n)
        (out/n).write_bytes(d)
