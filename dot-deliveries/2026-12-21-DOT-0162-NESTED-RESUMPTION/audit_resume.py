#!/usr/bin/env python3
"""Independent exported-packet audit: affine prepends and sorted interval starts.

Does not import the main checker or touch compiler/repository files.
"""
from bisect import bisect_left
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

PANEL=(0,1,2,7,31,128,129,512)


def build(n,s):
    # Relative to body; annotate 1 (application) or 0 (atom).
    # Incrementally transport old marks under the new prefix, as opposed to
    # computing child starts by an outer interval walk.
    text=b'x'
    marks=[(0,False)]
    seed=(0,[])
    heads=[]
    for level in range(n):
        i=(s+level)%3
        if i==0:
            left,right=b'tuple[',b',add[x,1],tuple[]]'
            a=7+len(text)
            e=a+9
            add_index=1
        elif i==1:
            left,right=b'tuple[add[x,1],',b',tuple[]]'
            a=6
            e=len(left)+len(text)+1
            add_index=0
        else:
            left,right=b'tuple[add[x,1],tuple[],',b']'
            a=6
            e=15
            add_index=0
        shift=len(left)
        seed=(seed[0]+shift,[i]+seed[1])
        heads=[(b+shift,[i]+p) for b,p in heads]+[(a,[add_index])]
        marks=[(b+shift,is_app) for b,is_app in marks]
        marks.extend(((0,True),(a,True),(a+4,False),(a+6,False),(e,True)))
        text=left+text+right
    return (b'def main[x]='+text+b'\n',
            [12+b for b,_ in sorted(marks)],
            [12+b for b,is_app in sorted(marks) if is_app],
            [(seed[0]+12,seed[1])]+[(b+12,p) for b,p in heads])


def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':')).encode('ascii')+b'\n'


def audit(p):
    data=json.loads(Path(p).read_bytes())
    block=data['census']
    assert data['depths']==list(PANEL) and data['shifts']==[0,1,2]
    assert data['limits']=={'labels':3000,'nodes_per_input':4096,
                            'transitions_per_input_per_model':50000}
    cumulative=sha256()
    grand=Counter()
    peak=Counter()
    nb=0
    for d in PANEL:
        counts=Counter()
        h=sha256()
        for s in range(3):
            raw,starts,applies,anchors=build(d,s)
            assert len(starts)==len(set(starts))==5*d+1
            n=len(starts)
            assert len(applies)==3*d and len(raw)==14+24*d
            expected=block['baseline_metrics'][nb]
            nb+=1
            assert (expected['d'],expected['s'],expected['bytes'],expected['nodes'])==(d,s,len(raw),n)
            # Derive the outstanding total directly along each side branch,
            # not by the recurrence used in the main program.
            pos=[(j+s)%3 for j in range(d)]
            slow_peak=max([sum(2-i for i in pos)]+
                          [sum(2-i for i in pos[j+1:])+3-int(pos[j]==0) for j in range(d)])
            assert expected['metrics']=={'expression':n,'finish':n,'push':2*d,'resume':5*d,
                'next':3*d,'pop':2*d,'empty':d,'peak_pending':0 if not d else d+1,
                'peak_outstanding_siblings':slow_peak}
            assert expected['checker_assemble']==3*d

            for k in range(-2,d):
                if k==-2:
                    lab='baseline'
                    cat='admitted'
                    entry=0
                    case=raw
                    refusal=None
                    visit,finish,assembled,resumes=n,n,3*d,n-1
                else:
                    lab='seed' if k==-1 else k
                    name='missing' if k==-1 else 'lost'
                    old=b'x' if k==-1 else b'add'
                    off,path=anchors[k+1]
                    assert raw[off:off+len(old)]==old
                    case=raw[:off]+name.encode('ascii')+raw[off+len(old):]
                    cat='resolve.unbound_variable' if k==-1 else 'resolve.unknown_call'
                    refusal={'code':cat,'byte':off,'line':1,'column':off+1,
                             'path':path,'definition_index':0,'facts':{'name':name}}
                    entry=None
                    i=bisect_left(starts,off)
                    visit=i+1
                    finish=i-len(path)
                    assembled=bisect_left(applies,off)-len(path)
                    resumes=finish
                    assert visit>0 and finish>=0 and assembled>=0
                counts[cat]+=1
                grand[cat]+=1
                counts['reader_syntax_ok']+=1
                counts['reader_nodes']+=n
                counts['checker_visited']+=visit
                counts['checker_finished']+=finish
                counts['checker_assembled']+=assembled
                counts['reader_resumes']+=n-1
                counts['checker_resumes']+=resumes
                payload=encode({'d':d,'s':s,'edit':lab,'entry':entry,
                                'first_refusal':refusal,'source_sha256':sha256(case).hexdigest()})
                h.update(payload)
                cumulative.update(payload)
                scale={'bytes':len(case),'nodes':n,'reader_steps':38*d+22,
                       'checker_steps':visit+finish+assembled+5}
                for key,value in scale.items():
                    peak[key]=max(peak[key],value)
        assert counts==Counter(block['by_depth'][str(d)]), (d,counts,block['by_depth'][str(d)])
        assert h.hexdigest()==block['stream']['by_depth_sha256'][str(d)],d
    assert nb==24
    assert grand==Counter(block['by_outcome'])
    assert sum(grand.values())==block['count']==2478
    assert peak==Counter(block['maxima'])
    assert cumulative.hexdigest()==block['stream']['sha256']
    assert block['on_first_difference']=='none'
    assert len(data['mutations'])==9
    for name,w in data['mutations'].items():
        assert w['detail']['phase'] in ('Reader','Checker'),name
    print('PASS: 24 metric rows, 2478 ordered labels, 8 independent depth hashes,',
          'both phase event counts, exact maxima and 9 distinct saved mutant witnesses')


if __name__=='__main__':
    audit(sys.argv[1])
