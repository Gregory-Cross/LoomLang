#!/usr/bin/env python3
"""Card 0004. Reanchored review-authored 0002/0003 controls plus R2 attacks. Run python -B challenges_r2.py OUT_FROM_FRESH_R2_PY NEW_DIR [--bin OCAML_BIN].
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
    records=[]; row_sites={}; blanks=set()
    pristine=(base/'tools/edition5.json').read_bytes()
    reference=json.loads(pristine)
    def strict(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,allow_nan=False)
    def encode(x):return (json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode()
    def edit_field(b,profile,index,field,value):
        x=json.loads(b)
        row=x['check']['flags'][profile][index]
        assert type(row[field]) is not type(value) or row[field]!=value
        row[field]=value
        return encode(x)
    def byte_expected(subject,filename,old,new,reason):
        pos=different(old,new)
        line=old[:pos].count(b'\n')+1
        col=pos-old.rfind(b'\n',0,pos)
        def at(b):
            rows=b.splitlines(keepends=True)
            return None if line>len(rows) else rows[line-1].decode()
        return dict(profile=subject,file=filename,line=line,column=col,expected=at(old),found=at(new),reason=reason)
    def row_expected(profile,a,b):
        x=a if a is not None else b
        return dict(profile=profile,file=x['file'],line=x['line'],column=x['column'],expected=a,found=b,reason='unreviewed position')
    def forecast(label,edits):
        flag_edits={'edit_flag_line':('probe',7),'edit_active_boolean_type':('probe',7),
                    'edit_float_column':('regular',7),'edit_flag_column':('regular',7),
                    'change_unknown_type':('regular',8),'change_regular_ghost':('regular',7)}
        if label in row_sites:return row_sites[label]
        if label in flag_edits:
            pr,i=flag_edits[label]
            old,new=edits['tools/edition5.json']
            return row_expected(pr,reference['check']['flags'][pr][i],json.loads(new)['check']['flags'][pr][i])
        if label=='wrong_root':
            old=(base/'check/root/run.py').read_bytes();new=(base/'rewrite/root/run.py').read_bytes()
            return byte_expected('runner','run.py',old,new,'unreviewed source')
        if label=='optimised':
            return dict(profile='tools',file='stage5.py',line=1,column=1,expected='assertions enabled',found='optimized',reason='assertions required')
        if label in ('inventory_drop','inventory_insert','inventory_swap','inventory_replace'):
            a,b=reference['check']['flags']['probe'][:2]
            # A duplicate insertion before the first row is first observable at index 1.
            if label=='inventory_insert':return row_expected('probe',None,a)
            return row_expected('probe',a,None if label=='inventory_drop' else b)
        if label.startswith('new_position_only_'):
            pr=label.split('_')[-1]
            _,file,x,y,line,col,kind,ghost,*args=new_flags[pr].split('\t')
            operands=[list(map(int,t.split(',')[:3])) for t in args]
            assert kind=='apply' and ghost=='false' and [m for _,_,m in operands]==[0,1,1]
            return row_expected(pr,None,dict(file=file,start=int(x),end=int(y),line=int(line),column=int(col),kind=kind,
                                ghost=False,operands=operands,effects=operands[1:],category='raise only',unknown=False))
        name=next(iter(edits));old,new=edits[name];group,f=name.split('/',1)
        if group=='root':
            return byte_expected('runner' if f=='run.py' else 'source',f,old,new,'unreviewed source')
        if group=='typed':
            pr,name=f.split('/',1)
            return byte_expected(pr,name,old,new,'staged mismatch')
        if group=='tools':
            if f=='edition5.json':
                reason='blank flag filename' if label in blanks else ('malformed edition' if label=='edition_missing_name_control' else 'edition drift')
                return byte_expected('edition',f,old,new,reason)
            return byte_expected('tools',f,old,new,'tool drift')
        if group=='scans':
            reason='invalid inventory: CAPPED tree inventory' if label in ('scan_limit','scan_limit_tail') else 'inventory drift'
            if label in blanks:reason='blank flag filename'
            if label=='capped':reason='invalid inventory: CAPPED tree inventory'
            return byte_expected(f.split('.')[0],f,old,new,reason)
        raise AssertionError(label)

    def trial(label,site,kind='check',changes=None,expected='refuse',switch='',options=(),blank=False):
        root=base/kind/'root';typed=base/kind/'typed';scans=base/kind/'scans';tools=base/'tools'
        case=out/label
        case.mkdir()
        metadata=[];edits={}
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
            edits[spec]=(old,new)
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
                   diagnostic=json.loads(err) if err else None)
        if expected=='refuse':
            assert not p.stdout and len(err.splitlines())==1,record
            wanted=forecast(label,edits)
            assert strict(wanted)==strict(record['diagnostic']), (label,wanted,record['diagnostic'])
            record['verified_by_reviewer']='exact typed diagnostic, reason, site and both rows'
        else:
            assert not p.stderr and p.stdout==b'Exact edition inventory, no additional flagged positions\n'
            record['verified_by_reviewer']='only exact staged sources and TSVs; no annotation files'
        del record['stderr']  # full parsed JSON diagnostic retained, avoid duplicate dump
        records.append(record)
        print(label,p.returncode,tuple((record['diagnostic'] or {}).get(k) for k in ['file','line','column','reason']),flush=True)
        assert p.returncode==(1 if expected=='refuse' else 0), record
    program='root/src/program.ml'; ed='tools/edition5.json'; runner='root/run.py'
    plus=lambda b:b+b'\n'
    def restore_alpha(b):
        before=(base/'rewrite/root/src/program.ml').read_bytes().splitlines(keepends=True)
        orig,=[l for l in before if b'let alpha = Nat.add (Nat.of_int a) (Nat.of_int b)' in l]
        old=b''.join(b.splitlines(keepends=True)[2910:2913])
        assert old.count(b'_loom_ord5_174754_')==4 and b'let alpha =' in old
        return once(b,old,orig)
    def swap_reads(b):
        lines=b.splitlines(keepends=True);x,y=lines[3609:3611]
        assert b'let _loom_ord5_210359_1' in x and b'let _loom_ord5_210359_2' in y and b'!commits' in x and b'!commits' in y
        return once(b,x+y,y+x)
    extra=b'let _review_0002 n = Nat.add (Nat.of_int n) (Nat.of_int n)\n'
    add=lambda b:b+extra
    def corrupt_line(b):return edit_field(b,'probe',7,'line',536)
    def corrupt_ghost_type(b):return edit_field(b,'probe',7,'ghost',0)
    def remove_runner(b):
        cut=b.index(b'"check": {')
        orig=b[cut:]; small=re.sub(rb'^      "run.py": "[a-f0-9]{64}",\n',b'',orig,count=1,flags=re.M)
        assert len(orig)>len(small)
        return b[:cut]+small
    def result_drift(b):
        last=b.index(b'"src/program.ml": "',b.index(b'"result": {'))
        loc=last+len(b'"src/program.ml": "')
        return b[:loc]+(b'1' if b[loc:loc+1]!=b'1' else b'2')+b[loc+1:]
    trial('restore_nested','Program:2911-2913 B8.price alpha',changes={program:restore_alpha})
    trial('swap_shared_reads','Program:3610-3611 before_quote, two snapshots of !commits',changes={program:swap_reads})
    trial('add_nested','Program:EOF, new function _review_0002',changes={program:add})
    trial('edit_flag_line','edition5.check.flags.probe retained Program 537:7 changed to 536:7',changes={ed:corrupt_line})
    trial('unreviewed_runner','run.py EOF extra LF',changes={runner:plus})
    trial('edit_active_boolean_type','edition5.check.flags.probe retained ghost false replaced by integer 0',changes={ed:corrupt_ghost_type})
    trial('edit_float_column','regular 445:7 column integer to real',changes={ed:lambda b:edit_field(b,'regular',7,'column',7.0)})
    trial('edit_flag_column','regular 445:7 column moved by one',changes={ed:lambda b:edit_field(b,'regular',7,'column',8)})
    trial('change_regular_ghost','regular 445:7 ghost false to integer zero',changes={ed:lambda b:edit_field(b,'regular',7,'ghost',0)})
    trial('change_unknown_type','regular Program 825:3 unknown true to integer 1',changes={ed:lambda b:edit_field(b,'regular',8,'unknown',1)})
    trial('change_nat','raw Nat 35, one-byte loop bound drift',changes={'root/src/nat.ml':lambda b:once(b,b'while !i >= 0 && x.(!i)',b'while !i >= 1 && x.(!i)')})
    trial('unused_result','edition5.result.src/program.ml digest first nibble',changes={ed:result_drift})
    trial('used_result','edition5.result.src/program.ml digest first nibble','rewrite',{ed:result_drift})
    trial('missing_runner_entry','edition5.check.sources.run.py key removed; exact runner',changes={ed:remove_runner})
    trial('missing_runner_entry_and_drift','previous omission plus extra LF in run.py',changes={ed:remove_runner,runner:plus})
    trial('staged_only','probe/program.ml extra LF',changes={'typed/probe/program.ml':plus})
    trial('inventory_non_flag','regular.tsv extra nonposition line',changes={'scans/regular.tsv':plus})
    trial('missing_cmt','Staged source files only; no annotations',expected='accept',blank=True)
    trial('wrong_root','Program Stage 4 base presented for Stage 5 check',switch='rewrite')
    trial('optimised','checker assertions disabled',options=('-O',))
    trial('scan_limit','250001 harmless records',changes={'scans/regular.tsv':lambda _:b'M\n'*250001})
    def extend(b,n):
        assert b.endswith(b'\n') and b.count(b'\n')<n
        return b+b'M\n'*(n-b.count(b'\n'))
    trial('scan_limit_exact','Exactly 250000 rows from authentic prefix, full-byte drift but no cap',changes={'scans/regular.tsv':lambda b:extend(b,250000)})
    trial('scan_limit_tail','250001 rows from authentic prefix; bound reached',changes={'scans/regular.tsv':lambda b:extend(b,250001)})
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
    assert len(records)==32 and sum(r['exit']==1 for r in records)==31
    # Independent reconstructions of the 0003 cross-review attacks, including the old blank-name bug.
    def rawtrial(label,site,filename,b):
        trial(label,site,changes={filename:lambda _:b})
    def xtest(label,mode,pr,index,how,edit):
        snapshot=json.loads(pristine)
        flags=snapshot[mode]['flags'][pr]
        target=flags[index]
        prev=reference[mode]['flags'][pr][index]
        if how=='insert':
            target=dict(target)
            edit(target)
            flags.insert(index,target)
            prev=None
        elif how=='delete':del flags[index];target=None
        else: edit(target)
        row_sites[label]=row_expected(pr,prev,target)
        rawtrial(label,f'{mode} {pr} flag index {index}, {how}',ed,encode(snapshot))
    xtest('check-unknown-numeric-equality','check','probe',-1,'replace',lambda x:x.update(unknown=1))
    xtest('rewrite-mask-numeric-equality','rewrite','regular',0,'replace',lambda x:x['operands'][1].__setitem__(2,False))
    xtest('check-effect-numeric-equality','check','regular',0,'replace',lambda x:x['effects'][0].__setitem__(2,17.0))
    xtest('middle-flag-deletion','check','probe',2,'delete',None)
    xtest('middle-flag-insertion','check','probe',2,'insert',lambda x:x.update(dict(reference['check']['flags']['probe'][1],line=42,column=3)))
    trial('changed-reader-bound','json_in:5 depth bound 64 to 65',changes={'root/src/json_in.ml':lambda b:once(b,b'let depth_bound = 64\n',b'let depth_bound = 65\n')})
    def filename_doc(label,src='check',pr='regular',name='',operation='insert'):
        candidate=json.loads(pristine)
        flags=candidate[src]['flags'][pr]
        if operation=='missing':
            item=dict(flags[0]);del item['file']
            flags.insert(0,item)
        else:
            blanks.add(label)
            if operation=='insert':flags.insert(0,dict(flags[0],file=name))
            if operation=='append':flags.append(dict(flags[-1],file=name))
            if operation=='replace':flags[0]['file']=name
        rawtrial(label,f'{src} {pr}: {operation} file={name!r}',ed,encode(candidate))
    def filename_tsv(label,pr,name,insert=True):
        file='scans/'+pr+'.tsv'
        b=(base/'check'/file).read_bytes()
        src=next(v for v in b.splitlines(keepends=True) if bits(v))
        assert src.startswith(b'P\tnat.ml\t1214\t')
        bad=src.replace(b'nat.ml',name.encode())
        blanks.add(label)
        rawtrial(label,f'{pr}: first Nat flag, insert={insert!r}, file={name!r}',file,once(b,src,bad+(src if insert else b'')))
    for tag,txt in [('empty',''),('spaces','   ')]:
        filename_tsv(tag+'_scan_filename','regular',txt)
        filename_doc(tag+'_edition_filename',name=txt)
    filename_doc('edition_missing_name_control',operation='missing')
    filename_doc('probe_unicode_blank',pr='probe',name='\u2003',operation='append')
    filename_doc('history_blank',src='historical_check',pr='probe',name=' ',operation='replace')
    filename_doc('probe_blank_replacement',pr='probe',name=' ',operation='replace')
    filename_tsv('probe_blank_replacement_tsv','probe','',False)
    filename_tsv('probe_unicode_blank_tsv','probe','\u2003',True)
    filename_doc('rewrite_tabs',src='rewrite',pr='regular',name='\t',operation='replace')
    xtest('probe_missing_key','check','probe',0,'replace',lambda x:x.pop('file'))
    candidate=json.loads(pristine)
    candidate['historical_check']['sources']['run.py']=reference['check']['sources']['run.py']
    rawtrial('historical_result_source','historical runner replaced with current digest',ed,encode(candidate))
    trial('capped','250001 regular TSV rows, original plus Z records',changes={'scans/regular.tsv':lambda b:b+b'Z\n'*(250001-b.count(b'\n'))})
    # New review controls: replace exactly an FC literal pair, swap the AG Add read order,
    # and restore the AG pre-sequencing view list without touching any pins or input tables.
    def literal(b):
        orig=b'            let value = slot_value v in\n            let target = resolve earlier sort in\n            literal value target\n'
        return once(b,orig,b'            literal (slot_value v) (resolve earlier sort)\n')
    def sum_scan(b):
        rows=b.splitlines(keepends=True)
        left,right=rows[3091:3093]
        assert b'a1-add-left' in left and b'a1-add-right' in right and b'read 1 index' in left and b'read 2 index' in right
        return once(b,left+right,right+left)
    def digits(b):
        rows=b.splitlines(keepends=True)
        lt,rt,view=rows[4144:4147]
        assert b'Hashtbl.find naturals.digits_of left' in lt and b'Hashtbl.find naturals.digits_of right' in rt
        return once(b,lt+rt+view,b'    let view = Core.view a site [Hashtbl.find naturals.digits_of left; Hashtbl.find naturals.digits_of right] in\n')
    trial('fc_literal_competition','Admission 604-606: undo explicit sort sequencing',changes={'root/src/admission.ml':literal})
    trial('ag_add_scan_swapped','Program 3092-3093: Add sum_scan reads right before left',changes={program:sum_scan})
    trial('ag_digits_competition','Program 4145-4147: reintroduce shared digits_of list',changes={program:digits})
    assert len(records)==55 and sum(r['exit']==1 for r in records)==54
    with (out/'challenges_r2.json').open('x',encoding='utf-8',newline='\n') as fp:
        json.dump(dict(description='SOURCE: Own card-0002/0003 controls adapted for R2, with new FC and AG cases. Diagnostic is the complete single stderr JSON object. Each refusal site, reason and both rows checked with type-strict comparison. The 0002 omissions and altered-value controls should now refuse. No X control script executed.',new_flags=new_flags,cases=records),fp,indent=2)
        fp.write('\n')

if __name__=='__main__':main()
