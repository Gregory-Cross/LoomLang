#!/usr/bin/env python3
"""Read fresh.py outputs; independently check ordered flags, grouping, and byte recovery.
Usage: python -B account.py FRESH_DIRECTORY NEW_OUTPUT_JSON
"""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib, json, sys, re, resource

def strict(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'))

def read_scan(path):
    flags=[];positions=[]
    for l in path.read_text().splitlines():
        if not l.startswith('P\t'): continue
        _,file,a,b,line,col,kind,ghost,*args=l.split('\t')
        operands=[list(map(int,s.split(',')[:3])) for s in args]
        bits=31 if any(m&4 for u,v,m in operands) else 15
        es=[o for o in operands if o[-1]&bits]
        m=0
        for _,_,v in es:m|=v
        row=dict(file=file,start=int(a),end=int(b),line=int(line),column=int(col),kind=kind,ghost=ghost=='true',operands=operands,
                 effects=es,category=('probe-stream write' if m&8 else 'emit with raise' if m&2 else 'state write' if m&4 else 'raise only'),
                 unknown=bool(m&32))
        positions.append(row)
        if len(es)>1:flags.append(row)
    return flags,positions

def position(r):return r['start'],r['end'],r['kind']
def anchor(r):return r['start'],r['line'],r['column'],r['kind']
def group_anchors(plan,profile):
    return tuple(sorted((*x,plan['kind']) for x in plan['profiles'][profile]))

def group_by_cons(positions,flags):
    # Walk from a selected implicit list-tail back to the explicit source list.
    previous={}
    for row in positions:
        if row['kind']=='cons' and row['file']=='program.ml':
            a,b,_=row['operands'][-1]
            assert (a,b) not in previous
            previous[a,b]=row
    groups=defaultdict(list)
    for row in flags:
        head=row
        while head['kind']=='cons' and head['ghost']:
            head=previous[head['start'],head['end']]
        groups[position(head)].append(anchor(row))
    return {k:tuple(sorted(v)) for k,v in groups.items()}

def check_source(fresh,A):
    raw=(fresh/'rewrite/root/src/program.ml').read_bytes()
    post=(fresh/'check/root/src/program.ml').read_bytes()
    offset=raw.index(b'(* ---- the run ')
    assert raw.count(b'(* ---- the run ')==post.count(b'(* ---- the run ')==1 and raw[:offset]==post[:offset]
    assert b'_loom_ord5_' not in raw
    plans=A['plans'];retained=A['retained']
    assert len(retained)==1 and retained[0]['line']==3915
    retained_bytes=b'[Hashtbl.find naturals.digits_of left; Hashtbl.find naturals.digits_of right]'
    assert raw[retained[0]['start']:retained[0]['end']]==retained_bytes
    assert raw.count(retained_bytes)==post.count(retained_bytes)==1
    assert raw.count(b'\n',0,raw.index(retained_bytes))+1==3915
    assert post.count(b'\n',0,post.index(retained_bytes))+1==4087
    original=[]; earlier=0
    for lo,hi,origin in A['origin']:
        assert earlier==lo<hi<=len(raw)
        original.extend(range(origin,origin+hi-lo)); earlier=hi
    assert len(original)==len(set(original))==len(raw) and bytes(post[i] for i in original)==raw
    assert original[:offset]==list(range(offset))
    assert original[retained[0]['start']:retained[0]['end']]==list(range(post.index(retained_bytes),post.index(retained_bytes)+len(retained_bytes)))
    ranges={(x['start'],x['end']):x for x in A['ranges']}
    assert len(ranges)==len(plans)==141
    consumed=bytearray(len(post))
    for i in original:consumed[i]=1
    def mark(a,b,bs):
        assert not any(consumed[a:b]) and post[a:b]==bs,(a,b,post[a:b],bs)
        consumed[a:b]=b'\x01'*(b-a)
    # Check each addition as a local wrapper: raw bytes are carried separately, never reused.
    def extent(a,b,omit):
        # Include all descendants' wrappers, even when an expression begins at its parent's start.
        ints=original[a:b]
        for (u,v),e in ranges.items():
            if a<=u<v<=b and (u,v)!=omit:
                ints.extend([e['new_start'],e['new_end']-1])
        return min(ints),max(ints)+1
    for p in plans:
        a,b=p['start'],p['end'];g=ranges[a,b]
        assert offset<=a<b<=len(raw) and p['line']==raw.count(b'\n',0,a)+1
        left,right=g['new_start'],g['new_end']
        assert (left,right)==extent(a,b,None)
        mark(left,left+1,b'(');mark(right-1,right,b')')
        start=left+1
        assert len(g['uses'])==len(p['args'])>=2
        cursor=a
        for index,((c,d),(u,v)) in enumerate(zip(p['args'],g['uses'],strict=True)):
            assert cursor<=c<d<=b
            cursor=d
            name=f'_loom_ord5_{a}_{index}'.encode()
            x,y=extent(c,d,(a,b))
            mark(start,x,b'let '+name+b' = (')
            pad=1+min(60,a-raw.rfind(b'\n',0,a)-1)
            trailer=b') in\n'+b' '*pad
            mark(y,y+len(trailer),trailer)
            start=y+len(trailer)
            assert g['body']<=u<v<=right
            mark(u,v,b'('+name+b')')
        assert start==g['body']
    assert all(consumed)
    return dict(raw_start=offset,raw_end=len(raw),post_end=len(post),raw_run_line=raw.count(b'\n',0,offset)+1,
                post_retained_line=post.count(b'\n',0,post.index(retained_bytes))+1,raw_bytes_recovered=len(original),
                all_generated_bytes_accounted=len(post)-len(original),kinds=dict(Counter(p['kind'] for p in plans)),
                bindings=sum(len(p['args']) for p in plans),duplicate_starts=[p['line'] for i,p in enumerate(plans) if p['start'] in [x['start'] for x in plans[:i]]])

def main():
    if not __debug__:raise ValueError('Requires assertions')
    resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
    fresh=Path(sys.argv[1]);out=Path(sys.argv[2])
    A=json.loads((fresh/'replay/offsets.json').read_bytes())
    E=json.loads((fresh/'tools/edition5.json').read_bytes())
    D=json.loads((fresh/'tools/edition4.json').read_bytes())
    assert strict(D['check'])==strict(E['rewrite'])
    report={'source':check_source(fresh,A),'profiles':{}}
    for profile in ('regular','probe'):
        p=report['profiles'][profile]={}
        unchanged=None;prefix=None
        for mode in ('rewrite','check'):
            flags,positions=read_scan(fresh/mode/'scans'/(profile+'.tsv'))
            assert strict(flags)==strict(E[mode]['flags'][profile])
            source=(fresh/mode/'typed'/profile/'program.ml').read_bytes()
            divider=source.index(b'(* ---- the run ')
            suffix=[r for r in flags if r['file']=='program.ml' and r['start']>=divider]
            outside=[r for r in flags if not (r['file']=='program.ml' and r['start']>=divider)]
            if mode=='rewrite':
                unchanged=outside;prefix=source[:divider]
                groups=group_by_cons(positions,suffix)
                expected=[group_anchors(item,profile) for item in A['plans']+A['retained'] if profile in item['profiles']]
                assert sorted(groups.values())==sorted(expected)
                p['groups_from_typed_cons_chains']=len(groups)
                p['largest_flag_group']=max(len(v) for v in groups.values())
                p['disambiguated_shared_starts']=[k[0] for k in groups if sum(key[0]==k[0] for key in groups)>1][::2]
            else:
                assert strict(unchanged)==strict(outside) and prefix==source[:divider]
                assert len(suffix)==1
                r=suffix[0]
                assert source[r['start']:r['end']]==b'[Hashtbl.find naturals.digits_of left; Hashtbl.find naturals.digits_of right]'
                p['remaining']=[[r['file'],r['line'],r['column'],r['kind']] for r in flags]
            p[mode]=dict(staged_run_start=divider,staged_run_end=len(source),staged_run_line=source.count(b'\n',0,divider)+1,
                        positions=len(positions),flags=len(flags),runtime_flags=len(suffix),unknown=sum(r['unknown'] for r in flags),
                        flag_breakdown=dict(Counter(r['file'] for r in flags)))
    with out.open('x',encoding='utf-8',newline='\n') as fp:
        json.dump(report,fp,indent=2)
        fp.write('\n')
if __name__=='__main__':main()
