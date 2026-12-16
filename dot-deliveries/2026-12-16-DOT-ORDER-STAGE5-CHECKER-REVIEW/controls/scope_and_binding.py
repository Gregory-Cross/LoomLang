"""Review-only companion: inspect the pinned edition and exercise its trust boundary."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def git(repo, *args):
    return subprocess.check_output(['git','-C',str(repo),*args])

def main():
    p=argparse.ArgumentParser()
    for key in ('repo','inputs','typed','scans'):
        p.add_argument(key,type=Path)
    a=p.parse_args()
    repo,inputs,typed,scans=(getattr(a,k).resolve() for k in ('repo','inputs','typed','scans'))
    ref=repo/'reference/ocaml'
    tools=ref/'tools/written-order'
    edition=json.loads((inputs/'edition5.json').read_bytes())
    stage4=(tools/'stage4.py').read_bytes()
    stage5=(inputs/'stage5.py').read_bytes()
    suffix=lambda b:b[b.index(b'def verify('):].replace(b'edition4.json', b'edition5.json')
    assert suffix(stage4)==suffix(stage5)
    assert all(sha((inputs if filename=='stage5.py' else tools)/filename)==h for filename,h in edition['tools'].items())
    before=git(repo,'show','1c56c6e^:reference/ocaml/src/program.ml')
    after=(ref/'src/program.ml').read_bytes()
    rawlines=before.splitlines()
    key=b'Hashtbl.find naturals.digits_of left; Hashtbl.find naturals.digits_of right'
    assert key in rawlines[3914] and after.count(key)==1
    assert before.count(b'_loom_ord5_')==0
    ids={}
    for m in re.finditer(rb'\blet _loom_ord5_(\d+)_(\d+)\s*=',after):
        off,operand=map(int,m.groups())
        assert off>=before.index(b'(* ---- the run ')
        ids.setdefault(off,[]).append(operand)
    chains=sum(v.count(0) for v in ids.values())
    assert chains==141 and sum(map(len,ids.values()))==366
    assert not any(before[:k].count(b'\n')+1==3915 for k in ids)
    assert git(repo,'diff','1c56c6e','HEAD','--','reference/')==b''
    controls={}
    with tempfile.TemporaryDirectory(prefix='stage5-boundary-') as t:
        here=Path(t)
        for k in edition['tools']:
            shutil.copy2((inputs if k=='stage5.py' else tools)/k,here/k)
        casepath=here/'edition5.json'
        for case in ('exact','corrupt-consumed-row','corrupt-rewrite-result-in-check','empty-tool-map-in-check'):
            payload=json.loads((inputs/'edition5.json').read_bytes())
            if case=='exact':
                shutil.copy2(inputs/'edition5.json',casepath)
            else:
                if case=='corrupt-consumed-row':
                    row=next(r for r in payload['check']['flags']['regular'] if r['file']=='program.ml' and r['line']==3788)
                    row['column']+=1
                elif case=='corrupt-rewrite-result-in-check':
                    payload['result']['src/program.ml']='0'*64
                elif case=='empty-tool-map-in-check':
                    payload['tools']={}
                casepath.write_text(json.dumps(payload),encoding='utf-8',newline='\n')
            run=subprocess.run([sys.executable,'-B',str(here/'stage5.py'),'check',str(ref),str(typed),str(scans)],
                               text=True,capture_output=True,check=False)
            controls[case]={'exit':run.returncode,'stdout':run.stdout,
                'stderr':run.stderr.replace(str(here),'TEST_TOOLS').replace(str(repo),'REPO')}
    assert controls['exact']['exit']==0
    assert controls['corrupt-consumed-row']['exit']!=0
    assert "('unreviewed positions', 'regular', 12, 12)" in controls['corrupt-consumed-row']['stderr']
    assert all(controls[k]['exit']==0 for k in ('corrupt-rewrite-result-in-check','empty-tool-map-in-check'))
    print(json.dumps({'raw_run_divider_line':before[:before.index(b'(* ---- the run ')].count(b'\n')+1,
        'raw_retained_preimage_line':3915,'raw_retained_subject_line':after[:after.index(key)].count(b'\n')+1,
        'lift_chains':chains,'unique_lift_offsets':len(ids),'lift_bindings':sum(map(len,ids.values())),
        'identical_check_core_and_dispatch_except_edition_filename':True,'controls':controls},indent=2))
if __name__=='__main__':
    main()
