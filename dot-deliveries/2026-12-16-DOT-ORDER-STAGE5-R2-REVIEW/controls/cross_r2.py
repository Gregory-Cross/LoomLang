"""Second review, Linux: python -B cross_r2.py FRESH_R2_DIR [--prior FRESH_R1_DIR]
Use the first reviewer's immutable check, rewrite, replay and tools directories.
--prior anchors the historical evidence directly to the independent 0003 review.
If omitted, the same bytes are available in the authenticated historical section.
Authenticate the R2 package before running. The only candidate executed is stage5.py.
"""
import argparse, base64, bisect, collections, copy, difflib, hashlib, json, resource
import shutil, subprocess, sys, tempfile, zlib
from pathlib import Path

def h(d): return hashlib.sha256(d).hexdigest()
def wire(x): return (json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode()
def must(ok,where):
    if not ok: raise AssertionError(where)

def scan(subject,pr,source,inventory):
    flags=[]; pos=collections.Counter(); other=collections.Counter(); rest=[]
    divider=source['program.ml'].index(b'(* ---- the run ')
    starts={n:[0]+[i+1 for i,b in enumerate(data) if b==10] for n,data in source.items()}
    after=[]; ghosts=[]
    lines=inventory.decode().splitlines()
    for text in lines:
        ty,*tail=text.split('\t')
        if ty!='P':
            other[ty]+=1
            continue
        name,x,y,line,col,shape,ghost,*values=tail
        pos[name]+=1
        a,b,l,c=map(int,(x,y,line,col))
        first=bisect.bisect_right(starts[name],a)
        last=bisect.bisect_right(starts[name],b-1)
        must(0<=a<=b<=len(source[name]) and (first,a-starts[name][first-1]+1)==(l,c),(name,l,c))
        params=[v.split(',') for v in values]
        operands=[list(map(int,v[:3])) for v in params]
        mask=15
        if any(m&4 for _,_,m in operands):mask|=16
        active=[o for o in operands if o[2]&mask]
        selected=len(active)>=2
        if name=='program.ml' and a>=divider: after.append(selected)
        discount=not selected and sum(bool(m&(mask|64)) for _,_,m in operands)>1
        rest.append((name,first,last,c,shape,[m for _,_,m in operands],selected,discount))
        if not selected:continue
        union=0
        for _,_,m in active: union|=m
        category=next((s for bit,s in [(8,'probe-stream write'),(2,'emit with raise'),(4,'state write')] if bit&union),'raise only')
        row=dict(file=name,start=a,end=b,line=l,column=c,kind=shape,ghost=ghost=='true',
                 operands=operands,effects=active,category=category,unknown=bool(union&32))
        flags.append(row)
        ghosts.append([v[3] for v in params])
    must(wire(flags)==wire(subject['flags'][pr]),('ordered flag mismatch',pr))
    return flags,ghosts,rest,dict(inventory_sha256=h(inventory),header=lines[0],rows=len(lines),
        positions=pos,total_positions=sum(pos.values()),other=other,selected=len(flags),
        run_divider=source['program.ml'][:divider].count(b'\n')+1,
        run_positions=len(after),run_selected=sum(after))

def compare(pr,raw,stages):
    info={}; evidence={}
    for label,s in stages.items():
        src={k:raw[v] for k,v in s['staged'][pr].items()}
        flags,ghosts,rest,report=scan(s,pr,src,raw[s['tsv'][pr]])
        info[label]=(src,flags,ghosts,rest)
        evidence[label]=report
    old,pre,pre_g,_=info['historical_check']
    new,post,post_g,positions=info['check']
    altered={}; maps={}
    for n,b in new.items():
        if old[n]==b:continue
        v=old[n].splitlines(keepends=True); w=b.splitlines(keepends=True)
        matcher=difflib.SequenceMatcher(None,v,w,autojunk=False)
        diff={i+1 for t,a,b,c,d in matcher.get_opcodes() if t!='equal' for i in range(c,d)}
        maps[n]={i+1:c+(i-a)+1 for t,a,b,c,d in matcher.get_opcodes() if t=='equal' for i in range(a,b)}
        altered[n]=diff
    must(set(altered)=={'admission.ml','program.ml'},'stage delta')
    overlaps=collections.Counter(); excluded=[]
    for name,first,last,col,shape,masks,sel,discount in positions:
        if name not in altered or altered[name].isdisjoint(range(first,last+1)): continue
        must(not sel,(pr,name,first))
        overlaps[name]+=1
        if discount:excluded.append(dict(file=name,line=first,column=col,kind=shape,masks=masks))
    must([r['masks'] for r in excluded]==[[64,64],[81,0,80],[64,80]],'discount set')
    evidence.update(changed_lines={k:len(v) for k,v in altered.items()},positions_touching_changed_lines=overlaps,
                    selected_touching_changed_lines=0,discounts_touching_changed_lines=excluded)
    # Compare by ordered position and unchanged source line, not a dictionary keyed on text.
    survivors=[]; removed=[]
    must(len(pre)==len(post)+3,'count')
    for i,(a,b) in enumerate(zip(pre,post)):
        name=a['file']; k=b['start']-a['start']
        expr=old[name][a['start']:a['end']]
        moved=copy.deepcopy(a)
        moved.update(start=a['start']+k,end=a['end']+k,line=maps[name][a['line']] if name in maps else a['line'])
        for field in ('operands','effects'):
            moved[field]=[[s+k,t+k,m] for s,t,m in a[field]]
            for s,t,_ in a[field]:must(old[name][s:t]==new[name][s+k:t+k],(name,i,'bytes'))
        must(expr==new[name][b['start']:b['end']] and wire(moved)==wire(b) and pre_g[i]==post_g[i],(name,i,'relative fields'))
        if name=='nat.ml':must(k==0,'Nat shifted')
        survivors.append(dict(file=name,old=a['line'],now=b['line'],column=b['column'],byte_shift=k,
                              expression_sha256=h(expr),operand_count=len(a['operands'])))
    lifts=[
        ('program.ml',['let left_digits = Hashtbl.find naturals.digits_of left in','let right_digits = Hashtbl.find naturals.digits_of right in','let view = Core.view a site [left_digits; right_digits] in']),
        ('admission.ml',['let name = slot_text id in','let arguments = elements args in','let indices = List.map (expression earlier) arguments in',' name indices']),
        ('admission.ml',['let value = slot_value v in','let target = resolve earlier sort in','literal value target'])]
    for a,(name,terms) in zip(pre[-3:],lifts):
        must(name==a['file'],'name')
        src=new[name].decode().splitlines()
        which=[i+1 for i in range(len(src)-len(terms)+1) if all(term in src[i+j] for j,term in enumerate(terms))]
        must(len(which)==1,(name,terms))
        start=which[0]
        raw_old=old[name][a['start']:a['end']].decode()
        removed.append(dict(file=name,old=[a['line'],a['column']],old_source=raw_old,
                            now=[start,start+len(terms)-1],now_source=src[start-1:start-1+len(terms)]))
    evidence.update(survivors=survivors,removed=removed)
    must([evidence[s]['run_selected'] for s in ('rewrite','historical_check','check')]==
         [132 if pr=='regular' else 222,1,0],'run flags')
    return evidence

def main():
    resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('fresh',type=Path);ap.add_argument('--prior',type=Path)
    arg=ap.parse_args(); fresh=arg.fresh.resolve(); prior=arg.prior.resolve() if arg.prior else None
    tools=fresh/'tools'; table=(tools/'baseline5.txt').read_bytes()
    raw={k:zlib.decompress(base64.b64decode(v,validate=True)) for k,v in json.loads(table).items()}
    checker=(tools/'stage5.py').read_bytes(); ed=(tools/'edition5.json').read_bytes()
    pin=("BASELINE = '"+h(table)+"'\nROWS = "+repr([h(line) for line in table.split(b'\n')])).encode()
    must(checker.count(pin)==1 and checker.replace(pin,b"BASELINE = '@BASELINE@'\nROWS = None")==raw.pop('checker'),'checker bytes')
    E=json.loads(raw.pop('edition')); E['tools']['stage5.py']=h(checker)
    must(wire(E)==ed and all(h(v)==k for k,v in raw.items()),'edition and objects')
    used=set()
    def bind(key,p):
        used.add(key)
        if p is not None:must(raw[key]==p.read_bytes(),p.name)
    for n,key in E['tools'].items():
        if n!='stage5.py':bind(key,tools/n)
    if prior:
        r1=json.loads((prior/'tools/edition5.json').read_bytes())
        for k in ['rewrite','pins','result']:must(wire(E[k])==wire(r1[k]),k)
        must(wire(E['historical_check'])==wire(r1['check']),'historical_check')
        must((prior/'replay/offsets.json').read_bytes()==(fresh/'replay/offsets.json').read_bytes(),'offsets')
    contracts={k:E[k] for k in ('rewrite','historical_check','check')}
    for label,s in contracts.items():
        wd=fresh/label if label!='historical_check' else prior/'check' if prior else None
        for n,key in s['sources'].items():bind(key,wd/'root'/n if wd else None)
        for pr in ('regular','probe'):
            for n,key in s['staged'][pr].items():bind(key,wd/'typed'/pr/n if wd else None)
            bind(s['tsv'][pr],wd/'scans'/(pr+'.tsv') if wd else None)
    for n,key in E['result'].items():
        bind(key,fresh/'replay'/n)
        must(key==E['historical_check']['sources'][n]!=E['check']['sources'][n],n)
    must(set(raw)==used,'unreferenced blobs')
    report=dict(edition_sha256=h(ed),checker_sha256=h(checker),baseline_sha256=h(table),
                bound_blobs=len(used),against_prior_review=bool(prior),
                historical_results_matching_old_only=list(E['result']),
                raw_changed=[n for n,k in E['check']['sources'].items() if k!=E['historical_check']['sources'][n]],
                profiles={pr:compare(pr,raw,contracts) for pr in ('regular','probe')},trials=[])
    challenges(fresh,E,raw,report)
    print(json.dumps(report,indent=2))

def challenges(fresh,E,raw,report):
    subject=fresh/'check'
    with tempfile.TemporaryDirectory(dir='.') as t:
        d=Path(t).resolve()
        for p in ('scans','root'):shutil.copytree(subject/p,d/p)
        shutil.copytree(fresh/'tools',d/'tools')
        def case(label,target,new,profile,name,reason,mode='check',flag=None):
            path=d/target
            original=path.read_bytes();must(new!=original,label)
            i=next((i for i,(x,y) in enumerate(zip(original,new)) if x!=y),min(len(original),len(new)))
            j=original.rfind(b'\n',0,i)+1
            def line(b):
                if j==len(b):return None
                k=b.find(b'\n',i)
                return b[j:(k+1 if k>=0 else None)].decode()
            pred=dict(profile=profile,file=name,line=original[:i].count(b'\n')+1,column=i-j+1,
                      expected=line(original),found=line(new),reason=reason)
            if flag:pred.update(profile=profile,file=flag[0]['file'],line=flag[0]['line'],
                                column=flag[0]['column'],expected=flag[0],found=flag[1])
            path.write_bytes(new)
            paths=[d/'root',subject/'typed',d/'scans'] if mode=='check' else [
                fresh/'rewrite/root',fresh/'rewrite/typed',fresh/'rewrite/scans',d/'out']
            p=subprocess.run([sys.executable,'-B',d/'tools/stage5.py',mode,*paths],cwd=d,capture_output=True,timeout=60)
            path.write_bytes(original)
            must(p.returncode==1 and not p.stdout and len(p.stderr.splitlines())==1 and not (d/'out').exists(),(label,p.stderr[:80]))
            diag=json.loads(p.stderr)
            must(json.dumps(diag,sort_keys=True)==json.dumps(pred,sort_keys=True),(label,diag,pred))
            report['trials'].append(dict(case=label,mode=mode,file=target,after_sha256=h(new),exit=1,stdout='',diagnostic=diag))
        for n,line,old,new in [
            ('admission.ml',570,b'let name = slot_text id in',b'let name = slot_text args in'),
            ('program.ml',3095,b'carry := cell lsr 1;',b'carry := cell lsr 2;')]:
            target='root/src/'+n; parts=(d/target).read_bytes().splitlines(keepends=True)
            parts[line-1]=parts[line-1].replace(old,new)
            case('FC-apply-name' if line==570 else 'AG-add-carry',target,b''.join(parts),'source','src/'+n,'unreviewed source')
        for pr in ('regular','probe'):
            t='scans/'+pr+'.tsv'; original=(d/t).read_bytes()
            key=E['check']['flags'][pr][-1]
            prefix=f'P\tprogram.ml\t{key["start"]}\t'.encode()
            row=next(r for r in original.splitlines(keepends=True) if r.startswith(prefix))
            for label,whitespace in [('empty',''),('three-spaces','   '),('thin-plus-nbsp','\u2009\u00a0')]:
                blank=row.replace(b'program.ml',whitespace.encode(),1)
                case(pr+'-end-scan-'+label,t,original+blank,pr,pr+'.tsv','blank flag filename')
                candidate=copy.deepcopy(E)
                candidate['check']['flags'][pr].append(dict(key,file=whitespace))
                case(pr+'-end-edition-'+label,'tools/edition5.json',wire(candidate),'edition','edition5.json','blank flag filename')
            old=raw[E['historical_check']['tsv'][pr]]
            # Old scans with otherwise current sources should also fail on moved surviving positions.
            first=E['check']['flags'][pr][7]; alternate=E['historical_check']['flags'][pr][7]
            case(pr+'-stale-inventory',t,old,pr,'program.ml','unreviewed position',flag=(first,alternate))
        for mode in ('check','rewrite'):
            candidate=copy.deepcopy(E)
            candidate['historical_check']['flags']['probe'][-1]['file']='\u2002\u2003'
            case(mode+'-historical-blank-last','tools/edition5.json',wire(candidate),'edition','edition5.json','blank flag filename',mode)
            candidate=copy.deepcopy(E)
            candidate['result']=dict((k,E['check']['sources'][k]) for k in E['result'])
            case(mode+'-rebind-results-to-current','tools/edition5.json',wire(candidate),'edition','edition5.json','edition drift',mode)
            candidate=copy.deepcopy(E)
            candidate['historical_check']['flags']['regular'][-1]['column']=25.0
            case(mode+'-historical-typed-column','tools/edition5.json',wire(candidate),'regular','admission.ml',
                 'unreviewed position',mode,(E['historical_check']['flags']['regular'][-1],candidate['historical_check']['flags']['regular'][-1]))

if __name__=='__main__':main()
