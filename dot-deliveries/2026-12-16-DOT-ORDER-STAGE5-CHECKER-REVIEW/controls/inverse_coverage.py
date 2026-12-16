"""Independent OCaml-text check for the fixed Stage 5 snapshot. Run with the fresh.py output directory. No scanner or author imports."""
from collections import Counter
import argparse, hashlib, re, pathlib, json, resource
Path=pathlib.Path
def sha(x):return hashlib.sha256(x).hexdigest()
def require(v,*why):
    if not v: raise ValueError(why)
def inverse(src):
    # Track all code parentheses, skipping strings, character literals and nested comments.
    pair={}; stack=[]; comment=0
    for m in re.finditer(rb'''"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])'|\(\*|\*\)|[()]''',src,re.S):
        if m[0]==b"(*":comment+=1
        elif m[0]==b"*)":comment-=1
        elif not comment:
            if m[0]==b"(":stack.append(m.start())
            elif m[0]==b")":pair[stack.pop()]=m.start()
    require(not stack and comment==0,'unbalanced or unsupported',stack,comment)
    chain=re.compile(rb'\(let _loom_ord5_(\d+)_0 = \(')
    binding=re.compile(rb'let _loom_ord5_(\d+)_(\d+) = \(')
    use=re.compile(rb'\(_loom_ord5_(\d+)_(\d+)\)')
    separator=re.compile(rb' in\n +')
    groups=[]
    # Invert one code interval. Return original bytes. Track reconstructed indices.
    def walk(a,b,base):
        chunks=[]; z=a; off=base
        while hit:=chain.search(src,z,b):
            op=hit.start()
            chunks.append(src[z:op]); off+=op-z
            close=pair[op]; require(close<b)
            i=op+1; bindings=[]
            while h:=binding.match(src,i):
                require(h[1]==hit[1] and int(h[2])==len(bindings),'out-of-order binding',i,h[0])
                end=pair[h.end()-1]
                bindings.append((h.end(),end))
                i=separator.match(src,end+1).end()
            require(len(bindings)>=2,op)
            at=off; spans=[]
            for j,(l,h) in enumerate(bindings):
                u=use.search(src,i,close)
                # A different chain in inert body before the next use cannot consume its variables.
                while u is not None and u[1]!=hit[1]:
                    u=use.search(src,u.end(),close)
                require(u is not None and int(u[2])==j,op,j,'missing or swapped use')
                left=walk(i,u.start(),off); off+=len(left); chunks.append(left)
                rhs=walk(l,h,off); spans.append([off,off+len(rhs)]); chunks.append(rhs); off+=len(rhs)
                i=u.end()
            suffix=walk(i,close,off);chunks.append(suffix);off+=len(suffix)
            groups.append(dict(old=[at,off],key=int(hit[1]),args=spans,new=[op,close+1],body_end=close))
            z=close+1
        chunks.append(src[z:b]);return b''.join(chunks)
    out=walk(0,len(src),0)
    require(b'_loom_ord5_' not in out and len(groups)==len(chain.findall(src)),len(groups),len(chain.findall(src)))
    return out,sorted(groups,key=lambda g:(g['old'][0],-g['old'][1]))

def adjust(old,new,groups,raw_before,raw_after):
    def blanks(raw):
        return [b'()'+re.sub(rb'[^\n\r]',b' ',m[0][2:]) for m in re.finditer(rb'\(\* B15 probe \*\).*?\(\* end probe \*\)',raw,re.S)]
    i=0; n=0; stretch=0
    for s,t in zip(blanks(raw_before),blanks(raw_after),strict=True):
        if s==t:continue
        n+=1; stretch+=len(t)-len(s)
        j=new.index(t,i)
        require(old[j:j+len(s)]==s)
        for g in groups:
            for interval in [g['old']]+g['args']:
                for k,x in enumerate(interval):
                    require(not(j<x<j+len(t)))
                    if x>=j+len(t):interval[k]+=len(s)-len(t)
        new=new[:j]+s+new[j+len(t):]; i=j+len(s)
    require(old==new)
    return {'changed_B15_masks':n,'excess_padding_bytes':stretch}

def flags_for(tsv):
    flags=[]; cells={};positions=0
    for q in tsv.read_bytes().decode().splitlines():
        if not q.startswith('P\t'):continue
        positions+=1
        _,nm,a,b,l,c,k,g,*vs=q.split('\t')
        a,b,l,c=map(int,(a,b,l,c))
        ops=[list(map(int,v.split(',')[:3])) for v in vs]
        mut=any(v[2]&4 for v in ops)
        fx=[v for v in ops if v[2]&(31 if mut else 15)]
        if k=='cons' and nm=='program.ml':
            require((a,b) not in cells)
            cells[a,b]=(g=='true',ops[0],ops[1][:2])
        if len(fx)<2:continue
        bits={b for b in (1,2,4,8,16,32) if any(v[2]&b for v in fx)}
        cat=next(t for b,t in [(8,'probe-stream write'),(2,'emit with raise'),(4,'state write'),(1,'raise only')] if b in bits)
        flags.append(dict(file=nm,start=a,end=b,line=l,column=c,kind=k,ghost=g=='true',operands=ops,effects=fx,category=cat,unknown=32 in bits))
    return flags,cells,positions

def inspect(D,prof,edition,raw_before,raw_after,raw_groups,ledger):
    OLD,NEW=[D/f/'typed'/prof/'program.ml' for f in ['rewrite','check']]
    old,new=OLD.read_bytes(),NEW.read_bytes()
    src,gs=inverse(new)
    result={'chains':len(gs),'bindings':sum(len(g['args']) for g in gs)}
    if prof=='regular':result.update(adjust(old,src,gs,raw_before,raw_after))
    else:require(src==old,prof,'probe inverse')
    require(old.count(b'(* ---- the run ')==1 and new.count(b'(* ---- the run ')==1)
    pre=[]; outside=None
    for phase,ml in [('rewrite',old),('check',new)]:
        z=D/phase/'scans'/f'{prof}.tsv'
        require(sha(z.read_bytes())==edition[phase]['tsv'][prof],prof,phase,'scan digest')
        require(sha(ml)==edition[phase]['staged'][prof]['program.ml'],prof,phase,'stage digest')
        flags,all_cells,positions=flags_for(z)
        require(flags==edition[phase]['flags'][prof],prof,phase,'flag mismatch')
        cut=ml.index(b'(* ---- the run ')
        run=[r for r in flags if r['file']=='program.ml' and r['start']>=cut]
        other=[r for r in flags if r not in run]
        result[phase]={'positions':positions,'all_flags':len(flags),'unknown_flags':sum(r['unknown'] for r in flags),'runtime':len(run)}
        if phase=='rewrite':
            pre=run;cells=all_cells;outside=other
        else:
            require(outside==other and len(run)==1,prof,'out-of-scope drift or bad remaining count')
            r=run[0]; survivor=ml[r['start']:r['end']]
            require(b'digits_of left' in survivor and b'digits_of right' in survivor)
            result['post_retained_line']=r['line']
    # Independently map every ghost cons cell back to its non-ghost parent.
    parents={}
    for span,(_,head,tail) in cells.items():
        target=tuple(tail)
        if target in cells and cells[target][0]:
            require(target not in parents,target)
            parents[target]=span
    gs_map={tuple(g['old']):g for g in gs}
    keyed=Counter(); adjusted=0; omitted=[]
    candidate={}
    for row in pre:
        k=row['kind']; a=row['start']; b=row['end']
        if k=='cons':
            while cells[a,b][0]:a,b=parents[a,b]
        span=(a,b)
        if span not in gs_map and old[a:a+1]==b'(' and old[b-1:b]==b')' and (a+1,b-1) in gs_map:
            adjusted+=1;span=a+1,b-1
        if span not in gs_map:
            omitted.append((row,old[a:b]))
            continue
        g=gs_map[span]
        keyed[span]+=1
        if k=='cons' and old[a:b].lstrip(b' (').startswith(b'['):
            ef=[]
            while (a,b) in cells:
                _,head,tail=cells[a,b]
                ef.append(head)
                a,b=tail
                if (a,b) in cells and not cells[a,b][0]:break
            m=31 if any(e[2]&4 for e in ef) else 15
            args=[e[:2] for e in ef if e[2]&m]
        else:
            args=[e[:2] for e in row['effects']]
        # Extra probe effects can require additional bindings in the regular projection.
        require(all(u in g['args'] for u in args),prof,g['key'],'unbound operand')
        if prof=='probe':require(args==g['args'],prof,g['key'],'probe operand mismatch')
        candidate.setdefault(span,[]).append([row['start'],row['line'],row['column']])
    require(len(omitted)==1 and omitted[0][1]==survivor,prof,'wrong retained group')
    r=omitted[0][0]
    require(ledger['retained'][0]['profiles'][prof]==[[r['start'],r['line'],r['column']]])
    result.update(pre_retained_line=r['line'],lifted_groups_with_profile_flag=len(keyed),
                  one_pair_parenthesis_adjustments=adjusted)
    # Join on the raw start plus the nesting occurrence, not on the name stem alone.
    seen=Counter(); record={}
    for idx,g in enumerate(raw_groups):
        key=g['key']
        record[key,seen[key]]=ledger['plans'][idx]
        seen[key]+=1
    used=Counter()
    for g in gs:
        key=g['key']
        row=record[key,used[key]]; used[key]+=1
        require(len(g['args'])==len(row['args']),prof,key,'arity')
        require(row['profiles'].get(prof,[])==candidate.get(tuple(g['old']),[]),prof,key,'profile join')
    require(sum(len(r['profiles'].get(prof,[])) for r in ledger['plans'])==len(pre)-1)
    if prof=='probe':require(len(keyed)==len(gs)==len(raw_groups))
    return result
def main():
    resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('fresh',type=Path)
    D=ap.parse_args().fresh
    edition=json.loads((D/'tools'/'edition5.json').read_bytes())
    ledger=json.loads((D/'replay'/'offsets.json').read_bytes())
    before,after=[(D/m/'root'/'src'/'program.ml').read_bytes() for m in ['rewrite','check']]
    for p,v in [('rewrite',before),('check',after)]:require(sha(v)==edition[p]['sources']['src/program.ml'])
    restored,groups=inverse(after)
    require(restored==before,'raw inverse')
    cut=before.index(b'(* ---- the run ')
    starts=Counter(g['key'] for g in groups)
    require(before[:cut]==after[:cut])
    for g,r in zip(groups,ledger['plans'],strict=True):
        require(g['key']==g['old'][0]>=cut and g['old']==[r['start'],r['end']] and g['args']==r['args'])
    require(sorted((g['old'],g['new']) for g in groups)==sorted(([r['start'],r['end']],[r['new_start'],r['new_end']]) for r in ledger['ranges']))
    out={'raw':{'preimage_recovered_sha256':sha(restored),'chains':len(groups),
         'bindings':sum(len(g['args']) for g in groups),'distinct_starts':len(starts),
         'shared_start_preimage_lines':[before.count(bytes([10]),0,s)+1 for s,n in starts.items() if n>1]}}
    for p in ['regular','probe']:out[p]=inspect(D,p,edition,before,after,groups,ledger)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
