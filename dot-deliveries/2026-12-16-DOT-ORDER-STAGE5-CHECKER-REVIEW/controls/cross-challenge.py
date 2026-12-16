"""Independent small controls of the isolated gate (CLI only)."""
import argparse, hashlib, json, pathlib, shutil, subprocess, sys, tempfile
Path=pathlib.Path
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('fresh',type=Path,help='directory from fresh.py')
    root=ap.parse_args().fresh.resolve()
    gate=root/'tools'; norm=root/'check'; edition=(gate/'edition5.json').read_bytes()
    output={}
    with tempfile.TemporaryDirectory(dir='.') as td:
        d=Path(td)
        for name in ['scan2.ml','controls2.ml','stage5.py']:shutil.copyfile(gate/name,d/name)
        for p in ['regular','probe']:
            target=d/'typed'/p; target.mkdir(parents=True)
            for item in (norm/'typed'/p).iterdir():
                if item.suffix in ['.ml','.mli']:shutil.copyfile(item,target/item.name)
        for case in ['no-annotations','equal-value-unequal-type','bool-to-int','different-value','equal-count-permuted-scan','disabled-assertions']:
            pre=json.loads(edition)
            row=next((x for x in pre['check']['flags']['regular'] if x['file']=='program.ml' and x['line']==3788),None)
            key='ghost' if case=='bool-to-int' else 'column'
            desc='no changes, staged sources and TSVs only'
            scans=norm/'scans'
            (d/'edition5.json').write_bytes(edition)
            if case in ['equal-value-unequal-type','bool-to-int','different-value']:
                old=row[key]
                row[key]=float(old) if case.startswith('equal') else (0 if case=='bool-to-int' else old+1)
                (d/'edition5.json').write_text(json.dumps(pre,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
                check=(d/'edition5.json').read_bytes()
                if case.startswith('equal'):
                    # Require that these two characters are the only change.
                    assert len(check)==len(edition)+2
                    i=next(i for i,(u,v) in enumerate(zip(check,edition)) if u!=v)
                    assert check[i:i+2]==b'.0' and check[:i]+check[i+2:]==edition
                if case=='bool-to-int':
                    assert old is False and len(check)+4==len(edition)
                    i=next(i for i,(u,v) in enumerate(zip(check,edition)) if u!=v)
                    assert check[i:i+1]==b'0' and check[:i]+b'false'+check[i+1:]==edition
                desc=f"regular program.ml:3788 {key} {old} -> {row[key]!r}"
            if case=='equal-count-permuted-scan':
                scans=d/'scans';shutil.copytree(norm/'scans',scans)
                path=scans/'regular.tsv';lines=path.read_bytes().splitlines(keepends=True)
                target=next(i for i,l in enumerate(lines) if l.startswith(b'P\tprogram.ml\t208778\t') and b'\t3788\t' in l)
                prev=next(i for i,l in enumerate(lines) if l.startswith(b'P\tprogram.ml\t') and b'\t822\t' in l and b'\trecord\t' in l)
                lines[prev],lines[target]=lines[target],lines[prev]
                path.write_bytes(b''.join(lines))
                desc='transpose Program 822 and 3788 flag records in regular.tsv'
            flags=['-O'] if case=='disabled-assertions' else []
            if flags:desc='run with -O'
            result=subprocess.run([sys.executable,'-B',*flags,str(d/'stage5.py'),'check',str(norm/'root'),str(d/'typed'),str(scans)],capture_output=True,timeout=30)
            output[case]=dict(change=desc,exit=result.returncode,stdout=result.stdout.decode().strip(),last_line=result.stderr.decode().strip().split('\n')[-1])
    print(json.dumps(output,indent=2))
if __name__=='__main__':main()
