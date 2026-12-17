#!/usr/bin/env python3
"""Card 0004, local typed counterfactuals, not production inputs.
python -B typed_rollbacks.py FRESH_DIR OUTPUT_JSON --bin OCAML_BIN
Test the scanner separately from the file pins: alter a single *staged* module per trial,
reannotate it and rescan all ten, then supply only the changed inventory to the frozen gate.
No evaluator linking or execution. No private author harnesses.
"""
import argparse, hashlib, json, os, resource, shutil, subprocess, sys, tempfile
from pathlib import Path

def strict(x):
    return json.dumps(x,ensure_ascii=True,allow_nan=False,sort_keys=True)
def digest(w):
    return hashlib.sha256(w).hexdigest()
def once(data,old,new):
    assert data.count(old)==1 and old!=new,old
    return data.replace(old,new)

def flags(data):
    found=[]
    for row in data.decode().splitlines():
        if not row.startswith('P\t'):continue
        _,file,a,b,l,c,kind,ghost,*operands=row.split('\t')
        args=[list(map(int,t.split(',')[:3])) for t in operands]
        effect_mask=31 if any(m&4 for _,_,m in args) else 15
        selected=[item for item in args if item[-1]&effect_mask]
        if len(selected)<2:continue
        full=0
        for _,_,m in selected:full|=m
        cat='probe-stream write' if full&8 else 'emit with raise' if full&2 else 'state write' if full&4 else 'raise only'
        found.append(dict(file=file,start=int(a),end=int(b),line=int(l),column=int(c),kind=kind,ghost=ghost=='true',
                          operands=args,effects=selected,category=cat,unknown=bool(full&32)))
    return found

def mutate(b,case,pr):
    probe=pr=='probe'
    if case=='fc-apply':
        inside=b'(* probe only *)(id.path,Some args.path)(* end probe only *)' if probe else b''
        old=(b'let name = slot_text id in\n                let arguments = elements args in\n'
             b'                let indices = List.map (expression earlier) arguments in\n'
             b'                family '+inside+b' name indices')
        new=b'family '+inside+b' (slot_text id) (List.map (expression earlier) (elements args))'
        return once(b,old,new),('apply',570 if probe else 502)
    if case=='fc-literal':
        old=b'let value = slot_value v in\n            let target = resolve earlier sort in\n            literal value target'
        new=b'literal (slot_value v) (resolve earlier sort)'
        return once(b,old,new),('apply',604 if probe else 530)
    if case=='ag-digits':
        old=(b'let left_digits = Hashtbl.find naturals.digits_of left in\n'
             b'    let right_digits = Hashtbl.find naturals.digits_of right in\n'
             b'    let view = Core.view a site [left_digits; right_digits] in')
        new=b'let view = Core.view a site [Hashtbl.find naturals.digits_of left; Hashtbl.find naturals.digits_of right] in'
        return once(b,old,new),('cons',4145 if probe else 3846)
    if case=='ag-add-parallel':
        # Preserve both bound expressions but take away the left-before-right guarantee.
        intro=b'  let sum_scan a b read keep =\n'
        assert b.count(intro)==1
        head,tail=b.split(intro)
        x,y=tail.splitlines(keepends=True)[3:5]
        assert b'let left' in x and b'read 1 index' in x and b'let right' in y and b'read 2 index' in y
        old=x+y
        new=x.replace(b' in\n',b'\n')+y.replace(b'let right',b'and right')
        return head+intro+once(tail,old,new),('let-and',3092 if probe else 2820)
    raise AssertionError(case)

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('fresh',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--bin',type=Path)
    a=ap.parse_args()
    if a.bin:os.environ['PATH']=str(a.bin.resolve())+os.pathsep+os.environ['PATH']
    fresh=a.fresh.resolve()
    out=a.output.resolve()
    base=fresh/'check';tools=fresh/'tools'
    ed=json.loads((tools/'edition5.json').read_bytes())
    runner=json.loads((fresh/'fresh_r2.json').read_bytes())
    assert subprocess.check_output(['ocamlc','-version']).strip()==b'5.5.2'
    results=[]
    for pr in ('regular','probe'):
        clean=(base/'scans'/(pr+'.tsv')).read_bytes()
        known=flags(clean)
        assert strict(known)==strict(ed['check']['flags'][pr]) and digest(clean)==ed['check']['tsv'][pr]
        stems=runner['profiles']['check-'+pr]['scan_stems']
        assert len(stems)==10
        for case in ('fc-apply','fc-literal','ag-digits','ag-add-parallel'):
            with tempfile.TemporaryDirectory(prefix='reannotations-',dir=out.parent) as work:
                tmp=Path(work)
                typed=tmp/'typed'
                shutil.copytree(base/'typed'/pr,typed)
                scans=tmp/'scans';scans.mkdir()
                other='regular' if pr=='probe' else 'probe'
                shutil.copyfile(base/'scans'/(other+'.tsv'),scans/(other+'.tsv'))
                module='admission.ml' if case.startswith('fc-') else 'program.ml'
                old=(typed/module).read_bytes()
                assert digest(old)==ed['check']['staged'][pr][module]
                changed,(kind,lineno)=mutate(old,case,pr)
                (typed/module).write_bytes(changed)
                subprocess.run(['ocamlc','-bin-annot','-c',module],cwd=typed,check=True,timeout=60)
                tsv=scans/(pr+'.tsv')
                subprocess.run(['ocaml','-noinit','-noprompt','-I','+compiler-libs','ocamlcommon.cma',
                                str(tools/'scan2.ml'),str(tsv),*stems],cwd=typed,check=True,timeout=60)
                new=flags(tsv.read_bytes())
                assert len(new)==len(known)+1 and strict(new[:-1])==strict(known),(case,pr,[(r['line'],r['kind']) for r in new])
                row=new[-1]
                assert (row['file'],row['kind'],row['line'])==(module,kind,lineno),row
                assert row['column']==row['start']-changed.rfind(b'\n',0,row['start'])
                expected=dict(profile=pr,file=module,line=lineno,column=row['column'],expected=None,found=row,reason='unreviewed position')
                # Deliberately use the *unaltered* source root and staged tree to isolate the inventory test.
                result=subprocess.run([sys.executable,'-B',str(tools/'stage5.py'),'check',str(base/'root'),str(base/'typed'),str(scans)],
                                      capture_output=True,timeout=60)
                assert result.returncode==1 and not result.stdout and len(result.stderr.splitlines())==1
                got=json.loads(result.stderr)
                assert strict(expected)==strict(got),(expected,got)
                results.append(dict(case=case,profile=pr,recompiled=module,staged_before=digest(old),staged_after=digest(changed),
                                    inventory_before=digest(clean),inventory_after=digest(tsv.read_bytes()),unchanged_prefix=len(known),
                                    mutated_span=changed[row['start']:row['end']].decode(),exit=result.returncode,stdout='',diagnostic=got))
                print(case,pr,lineno,row['column'],kind,[e[2] for e in row['operands']],flush=True)
    assert len(results)==8
    with out.open('x',encoding='utf-8',newline='\n') as fp:
        json.dump(dict(scope='Staged rollback in isolated copy, one reannotation and ten-module rescan per trial. Gate received pristine source and staged bytes with only a changed TSV. Each added exactly one selected row; strict comparison includes both rows, coordinates and type.',trials=results),fp,indent=2)
        fp.write('\n')

if __name__=='__main__':main()
