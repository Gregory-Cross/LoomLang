"""Reissue the secondary 0002 controls, independent of author harnesses.
python -B companions.py FRESH_DIR OUR_CHALLENGES_JSON SEALED_PERMANENT_JSON NEW_OUTPUT_JSON (extra.json adjacent to permanent.json)
For compact-edition controls, preserve digests and byte lengths in place of very long row content.
"""
from pathlib import Path
import json,sys,shutil,hashlib,subprocess,resource,tempfile

def strict(o):
    return json.dumps(o,sort_keys=True,ensure_ascii=True,allow_nan=False)
def digest(b):
    return hashlib.sha256(b).hexdigest()
def line_of(b,at):
    return b.splitlines(keepends=True)[at-1].decode('utf8')
def main():
    resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
    if not __debug__:raise ValueError('Need assertions')
    fresh,ours,permanent,out=map(lambda s: Path(s).resolve(),sys.argv[1:])
    gt=fresh/'tools';source=fresh/'check/root';scans=fresh/'check/scans'
    baseline=(gt/'edition5.json').read_bytes()
    expected=json.loads(baseline)
    slots=expected['check']['flags']['regular']
    entries={r['case']:r for r in json.loads(ours.read_bytes())['cases']}
    aliases={'edit_ghost_type':'edit_active_boolean_type','edit_result_digest':'unused_result'}
    recovered=[]
    for x in json.loads(permanent.read_bytes()):
        key=x['case'];r=entries[aliases.get(key,key)]
        assert r['exit']==x['exit']==1
        assert len(r['mutations'])==1
        m=r['mutations'][0]
        for field in ('path','changed_first_byte','sha256_after','sha256_before'):
            assert m[field]==x[field],(key,field)
        assert strict(r['diagnostic'])==strict(x['diagnostic']),key
        recovered.append(key)
    assert len(set(recovered))==13
    extra=[]
    for x in json.loads(permanent.with_name('extra.json').read_bytes()):
        key=x['case'];r=entries[key]
        assert r['exit']==1 and len(r['mutations'])==1
        assert strict(r['diagnostic'])==strict(x['diagnostic']),key
        extra.append({'case':key,'typed_diagnostic_matches':True,'same_mutation_digest':r['mutations'][0]['sha256_after']==x['sha256']})
    assert len(extra)==6
    results=[]
    with tempfile.TemporaryDirectory(dir=out.parent,prefix='r2-scope-') as tmp:
        scratch=Path(tmp)
        for case in ['exact','corrupt-consumed-row','corrupt-rewrite-result-in-check','empty-tool-map-in-check','no-annotations','equal-value-unequal-type','bool-to-int','different-value','equal-count-permuted-scan','disabled-assertions']:
            base=scratch/case
            tools=base/'tools';tools.mkdir(parents=True)
            for key in ('stage5.py','scan2.ml','controls2.ml','baseline5.txt'):shutil.copyfile(gt/key,tools/key)
            typed=fresh/'check/typed'
            if case not in ('exact','corrupt-consumed-row','corrupt-rewrite-result-in-check','empty-tool-map-in-check'):
                for pr in ('probe','regular'):
                    (base/'typed'/pr).mkdir(parents=True)
                    for f in (typed/pr).iterdir():
                        if f.suffix in ('.ml','.mli'):shutil.copyfile(f,base/'typed'/pr/f.name)
                typed=base/'typed'
            tsv=scans; options=[]; data=json.loads(baseline); found=baseline
            if case.startswith('corrupt-') or case=='empty-tool-map-in-check':
                if case=='empty-tool-map-in-check':data['tools']={}
                if case=='corrupt-rewrite-result-in-check':data['result']['src/program.ml']='0'*64
                if case=='corrupt-consumed-row':data['check']['flags']['regular'][7]['column']+=1
                found=json.dumps(data).encode()
            if case in ('equal-value-unequal-type','bool-to-int','different-value'):
                row=data['check']['flags']['regular'][7]
                assert row['line']==445 and row['column']==7 and row['ghost'] is False
                if case=='equal-value-unequal-type':row['column']=7.0
                if case=='bool-to-int':row['ghost']=0
                if case=='different-value':row['column']=8
                found=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()
            if case=='equal-count-permuted-scan':
                tsv=base/'scans';shutil.copytree(scans,tsv)
                t=tsv/'regular.tsv';lines=t.read_bytes().splitlines(keepends=True)
                ix=[next(i for i,line in enumerate(lines) if line.startswith(f"P\\tprogram.ml\\t{r['start']}\\t".replace('\\t','\t').encode()) and ('\t'+r['kind']+'\t').encode() in line) for r in slots[7:9]]
                i,j=ix;lines[i],lines[j]=lines[j],lines[i];t.write_bytes(b''.join(lines))
            if case=='disabled-assertions':options=['-O']
            (tools/'edition5.json').write_bytes(found)
            r=subprocess.run([sys.executable,'-B',*options,str(tools/'stage5.py'),'check',str(source),str(typed),str(tsv)],capture_output=True,timeout=60)
            expected_exit=int(case not in ('exact','no-annotations'))
            assert r.returncode==expected_exit,(case,r.returncode)
            result=dict(case=case,exit=r.returncode,stdout=r.stdout.decode(),edition_sha256=digest(found),stderr_sha256=digest(r.stderr))
            if expected_exit:
                assert not r.stdout and len(r.stderr.splitlines())==1
                diag=json.loads(r.stderr)
                if case in ('corrupt-rewrite-result-in-check','empty-tool-map-in-check'):
                    want=dict(profile='edition',file='edition5.json',line=1,column=2,expected=line_of(baseline,1),found=line_of(found,1),reason='edition drift')
                elif case=='disabled-assertions':
                    want=dict(profile='tools',file='stage5.py',line=1,column=1,expected='assertions enabled',found='optimized',reason='assertions required')
                else:
                    old,new=(slots[7],slots[8]) if case=='equal-count-permuted-scan' else (slots[7],data['check']['flags']['regular'][7])
                    want=dict(profile='regular',file=old['file'],line=old['line'],column=old['column'],expected=old,found=new,reason='unreviewed position')
                assert strict(want)==strict(diag),case
                for k in ('expected','found'):
                    if type(diag[k]) is str and len(diag[k])>500:
                        raw=diag[k].encode();diag[k]={'long_row_utf8_bytes':len(raw),'sha256':digest(raw)}
                result['verified_diagnostic']=diag
            else:
                assert not r.stderr and r.stdout==b'Exact edition inventory, no additional flagged positions\n'
            results.append(result)
    with out.open('x',encoding='utf-8',newline='\n') as fp:
        json.dump({'matched_author_permanent_by_mutated_digest_offset_and_typed_diagnostic':recovered,
                   'matched_extra':extra,'companion_trials':results},fp,indent=2)
        fp.write('\n')
if __name__=='__main__':main()
