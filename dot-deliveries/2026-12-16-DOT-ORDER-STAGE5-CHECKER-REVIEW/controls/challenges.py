#!/usr/bin/env python3
"""Stage 5 black-box negative controls. Run python -B challenges.py OUT_FROM_FRESH_PY NEW_DIR [--bin OCAML_BIN].
Never modify the reviewed clone or the baseline evidence. No product evaluator executions.
"""
from pathlib import Path
import argparse, os, sys, shutil, subprocess, hashlib, json, resource, re

def sha(b):
    return hashlib.sha256(b).hexdigest()

def different(a,b):
    return next((j for j,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def once(b,old,new):
    assert old!=new and b.count(old)==1, old
    return b.replace(old,new)

def main():
    if not __debug__:raise ValueError('Requires assertions')
    resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('fresh',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('--bin',type=Path)
    a=ap.parse_args()
    if a.bin: os.environ['PATH']=str(a.bin.resolve())+os.pathsep+os.environ['PATH']
    base=a.fresh.resolve()
    out=a.out.resolve()
    out.mkdir()
    records=[]
    def trial(label,site,kind='check',changes=None,expected='refuse',switch='',options=(),blank=False):
        root=base/kind/'root';typed=base/kind/'typed';scans=base/kind/'scans';tools=base/'tools'
        case=out/label
        case.mkdir()
        metadata=[]
        if blank:
            d=case/'typed'
            for profile in ('regular','probe'):
                (d/profile).mkdir(parents=True)
                for ext in ('*.mli','*.ml'):
                    for f in (typed/profile).glob(ext):
                        shutil.copyfile(f,d/profile/f.name)
            typed=d
        local={}; origins={'root':root,'typed':typed,'scans':scans,'tools':tools}
        for spec,mutate in (changes or {}).items():
            where,path=spec.split('/',1)
            if where not in local:
                local[where]=case/where
                shutil.copytree(origins[where],local[where])
            f=local[where]/path
            old=f.read_bytes()
            new=mutate(old)
            assert old!=new, label
            f.write_bytes(new)
            pos=different(old,new)
            metadata.append(dict(path=spec,sha256_before=sha(old),sha256_after=sha(new),changed_first_byte=pos,
                                 line=old.count(b'\n',0,pos)+1,column=pos-old.rfind(b'\n',0,pos)))
        if switch: origins['root']=base/switch/'root'
        cl=[sys.executable,'-B',*options,str(local.get('tools',tools)/'stage5.py'),kind,
            *(str(local.get(w,origins[w])) for w in ('root','typed','scans'))]
        if kind=='rewrite':cl.append(str(case/'generated'))
        p=subprocess.run(cl,capture_output=True,timeout=60)
        def format_stream(stream):
            return stream.decode().replace(str(case),'$CASE').replace(str(base),'$FRESH').replace(str(out),'$OUT')
        err=format_stream(p.stderr)
        record=dict(case=label,site_given_by_reviewer=site,mode=kind,options=options,mutations=metadata,
                   expected=expected,exit=p.returncode,stdout=format_stream(p.stdout),stderr=err,
                   diagnostic=err.strip().splitlines()[-1] if err else '')
        records.append(record)
        print(label,p.returncode,record['diagnostic'],flush=True)
        assert p.returncode==(1 if expected=='refuse' else 0), record
    program='root/src/program.ml'; ed='tools/edition5.json'; runner='root/run.py'
    plus=lambda b:b+b'\n'
    def restore_alpha(b):
        before=(base/'rewrite/root/src/program.ml').read_bytes().splitlines(keepends=True)
        orig,=[l for l in before if b'let alpha = Nat.add (Nat.of_int a) (Nat.of_int b)' in l]
        old=b''.join(b.splitlines(keepends=True)[2882:2885])
        assert old.count(b'_loom_ord5_174754_')==4 and b'let alpha =' in old
        return once(b,old,orig)
    def swap_reads(b):
        lines=b.splitlines(keepends=True);x,y=lines[3559:3561]
        assert b'let _loom_ord5_210359_1' in x and b'let _loom_ord5_210359_2' in y and b'!commits' in x and b'!commits' in y
        return once(b,x+y,y+x)
    extra=b'let _review_0002 n = Nat.add (Nat.of_int n) (Nat.of_int n)\n'
    add=lambda b:b+extra
    def corrupt_line(b):
        return once(b,b'"line": 4087,\n          "column": 33,',b'"line": 4086,\n          "column": 33,')
    def corrupt_ghost_type(b):
        pre=b'"line": 4087,\n          "column": 33,\n          "kind": "cons",\n          "ghost": '
        return once(b,pre+b'false,',pre+b'0,')
    def remove_runner(b):
        cut=b.index(b'"check": {')
        orig=b[cut:]; small=re.sub(rb'^      "run.py": "[a-f0-9]{64}",\n',b'',orig,count=1,flags=re.M)
        assert len(orig)>len(small)
        return b[:cut]+small
    def result_drift(b):
        last=b.rindex(b'"src/program.ml": "')
        loc=last+len(b'"src/program.ml": "')
        return b[:loc]+(b'1' if b[loc:loc+1]!=b'1' else b'2')+b[loc+1:]
    trial('restore_nested','Program:2883-2885 B8.price alpha',changes={program:restore_alpha})
    trial('swap_shared_reads','Program:3560-3561 before_quote, two snapshots of !commits',changes={program:swap_reads})
    trial('add_nested','Program:EOF, new function _review_0002',changes={program:add})
    trial('edit_flag_line','edition5.check.flags.probe retained Program 4087:33 changed to 4086:33',changes={ed:corrupt_line})
    trial('unreviewed_runner','run.py EOF extra LF',changes={runner:plus})
    trial('edit_active_boolean_type','edition5.check.flags.probe retained ghost false replaced by integer 0',changes={ed:corrupt_ghost_type},expected='accept')
    trial('unused_result','edition5.result.src/program.ml digest first nibble',changes={ed:result_drift},expected='accept')
    trial('used_result','edition5.result.src/program.ml digest first nibble','rewrite',{ed:result_drift})
    trial('missing_runner_entry','edition5.check.sources.run.py key removed; exact runner',changes={ed:remove_runner},expected='accept')
    trial('missing_runner_entry_and_drift','previous omission plus extra LF in run.py',changes={ed:remove_runner,runner:plus},expected='accept')
    trial('staged_only','probe/program.ml extra LF',changes={'typed/probe/program.ml':plus})
    trial('inventory_non_flag','regular.tsv extra nonposition line',changes={'scans/regular.tsv':plus})
    trial('missing_cmt','Staged source files only; no annotations',expected='accept',blank=True)
    trial('wrong_root','Program Stage 4 base presented for Stage 5 check',switch='rewrite')
    trial('optimised','checker assertions disabled',options=('-O',))
    trial('scan_limit','250001 harmless records',changes={'scans/regular.tsv':lambda _:b'M\n'*250001})
    trial('public_scanner_change','scan2.ml extra LF',changes={'tools/scan2.ml':plus})
    trial('control_change','controls2.ml extra LF',changes={'tools/controls2.ml':plus})
    trial('checker_change','stage5.py extra LF',changes={'tools/stage5.py':plus})
    def bits(l):
        if not l.startswith(b'P\t'):return False
        masks=[int(v.split(b',')[2]) for v in l.split(b'\t')[8:]]
        active=31 if any(m&4 for m in masks) else 15
        return sum(bool(m&active) for m in masks)>=2
    def scan_mut(f):
        def mod(b):
            lines=b.splitlines(keepends=True)
            i,j=[n for n,l in enumerate(lines) if bits(l)][:2]
            assert lines[i]!=lines[j]
            if f=='drop':del lines[i]
            if f=='insert':lines.insert(i,lines[i])
            if f=='swap':lines[i],lines[j]=lines[j],lines[i]
            if f=='replace':lines[i]=lines[j]
            return b''.join(lines)
        return mod
    for op in ('drop','insert','swap','replace'):
        trial('inventory_'+op,'probe TSV first two selected Nat rows',changes={'scans/probe.tsv':scan_mut(op)})
    # Isolate actual new typed flags from source drift. Compile changed Program in a private copy
    # of the clean profile, preserving all unchanged, freshly produced annotations.
    new_flags={}
    for profile in ('regular','probe'):
        dest=out/('new_'+profile);shutil.copytree(base/'check/typed'/profile,dest)
        program_path=dest/'program.ml';old=program_path.read_bytes()
        program_path.write_bytes(add(old))
        subprocess.run(['ocamlc','-bin-annot','-c','program.ml'],cwd=dest,check=True,timeout=60)
        stems='nat json json_in probe_switch core resolved_graph arithmetic program admission driver'.split()
        output=dest/(profile+'.tsv')
        subprocess.run(['ocaml','-noinit','-noprompt','-I','+compiler-libs','ocamlcommon.cma',
                        str(base/'tools/scan2.ml'),str(output),*stems],cwd=dest,check=True,timeout=60)
        baseline=[x for x in (base/'check/scans'/output.name).read_bytes().splitlines() if bits(x)]
        additions=[x for x in output.read_bytes().splitlines() if bits(x) and x not in baseline]
        assert len(additions)==1 and additions[0].startswith(b'P\tprogram.ml\t')
        assert int(additions[0].split(b'\t')[4])==old.count(b'\n')+1
        new_flags[profile]=additions[0].decode()
        trial('new_position_only_'+profile,new_flags[profile],changes={'scans/'+output.name:lambda _:output.read_bytes()})
    with (out/'challenges.json').open('x',encoding='utf-8',newline='\n') as fp:
        json.dump(dict(description='SOURCE: actual process results. Reviewer sites are not checker diagnostics. Trace file paths normalized.',new_flags=new_flags,cases=records),fp,indent=2)
        fp.write('\n')

if __name__=='__main__':main()
