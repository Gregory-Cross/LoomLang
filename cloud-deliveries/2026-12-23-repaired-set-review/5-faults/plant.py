"""Plant one fault of faults.jsonl. evaluator: plant.py ID SOURCES OUTDIR -> OUTDIR/ref ; compiled: plant.py ID TREE OUTDIR (a copy of TREE)."""
import json,os,shutil,subprocess,sys
from pathlib import Path
ORDER="nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
def plant(x,source,out):
    source,out=Path(source),Path(out)
    if out.exists(): shutil.rmtree(out)
    shutil.copytree(source,out)
    file=out/x["file"]; t=file.read_bytes().decode()
    assert t.count(x["old"])==1,(x["id"],t.count(x["old"]))
    file.write_bytes(t.replace(x["old"],x["new"]).encode())
    if x["side"]=="evaluator":
        (out/"ref").unlink()
        first=ORDER.index(file.stem)
        for m in ORDER[first:]:
            p=subprocess.run(["ocamlopt","-linscan","-open","Compat","-w","-a","-c",m+".ml"],cwd=out,capture_output=True,text=True)
            assert p.returncode==0,(x["id"],m,p.stderr)
        p=subprocess.run(["ocamlopt","-linscan","-o","ref","compat.cmx",*[m+".cmx" for m in ORDER]],cwd=out,capture_output=True,text=True)
        assert p.returncode==0,(x["id"],p.stderr)
        return out/"ref"
    return out
if __name__=="__main__":
    here=Path(__file__).parent
    x,=[y for y in map(json.loads,open(here/"faults.jsonl")) if y["id"]==sys.argv[1]]
    print(plant(x,sys.argv[2],sys.argv[3]))
