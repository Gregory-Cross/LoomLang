"""Card 0210 independent arithmetic on benign count vectors; NOT a runtime."""
import json
from fractions import Fraction

def bits(n):
    return max(1, n.bit_length())

def limbs(width):
    return (width+31)//32

def natural(add,a,b,c):
    assert 1<=a<=128 and 1<=b<=128 and 1<=c<=128
    m,p=max(a,b),bits(2*(a+b+2))
    w=a+b+(m+1 if add else a)+4*p+2*(m+1)
    L=limbs(c)
    fill=2*L if add else min(limbs(a),limbs(b))+limbs(a)+L
    return dict(w=w,c=c,quote_shift=p,size_iterations=m,bit_visits=a+b,
                stage_limb_visit_upper=fill,limb_storage_bytes=4*L,
                quote_scan_ratio=str(Fraction(p+m,w)),
                bit_visit_ratio=str(Fraction(a+b,w)),
                stage_limb_ratio_upper=str(Fraction(fill,w)))

def tup(widths):
    assert len(widths)<=4 and all(1<=a<=128 for a in widths)
    j=len(widths)
    return dict(w=sum(widths)+j+1,c=j+1,slot_pass_upper_if_new=6*j,
                slot_pass_per_work=str(Fraction(6*j,sum(widths)+j+1)))

def model(label,events):
    assert len(events)<=20
    out=dict(program=label,events=len(events),w=0,c=0,quote_shift=0,size_iterations=0,
             bit_visits=0,stage_limb_visit_upper=0,tuple_slot_passes=0,
             nat_blocks=0,limb_storage_bytes=0,new_keys=0,
             key_digit_bytes_if_exact_clone=0,tuple_blocks=0,tuple_slots=0,
             content_keys=0,content_name_slots=0)
    for e in events:
        op=e[0]
        if op in ('entry','literal','local','call'):
            out['w']+=1
        elif op=='tuple':
            widths,miss=e[1:]
            t=tup(widths);j=len(widths)
            out['w']+=t['w'];out['c']+=t['c']
            out['tuple_slot_passes']+=5*j+(j if miss else 0)
            out['tuple_blocks']+=1;out['tuple_slots']+=j
            if miss:
                out['content_keys']+=1;out['content_name_slots']+=j
        elif op in ('add','sub'):
            a,b,c,miss=e[1:];r=natural(op=='add',a,b,c)
            for k in ('w','c','quote_shift','size_iterations','bit_visits','stage_limb_visit_upper','limb_storage_bytes'):
                out[k]+=r[k]
            out['nat_blocks']+=1
            if miss:
                out['new_keys']+=1;out['key_digit_bytes_if_exact_clone']+=r['limb_storage_bytes']
        else:
            raise ValueError(op)
    return out

def main():
    cases=[model('top(p)=p, p=1',[('entry',),('local',)]),
           model('top(p)=tuple(p,p), p=1, fresh key',[('entry',),('local',),('local',),('tuple',[1,1],True)]),
           model('top(p)=add(p,p), p=1, 2 fresh',[('entry',),('local',),('local',),('add',1,1,2,True)])]
    assert [(c['w'],c['c']) for c in cases]==[(2,0),(8,3),(27,2)]
    regimes=[]
    for n in (1,2,4):
        a=1+(n-1)*32
        for op in ('add','sub'):
            c=a+1 if op=='add' else 1
            r=natural(op=='add',a,a,c)
            assert r['limb_storage_bytes']==4*limbs(c)
            assert Fraction(r['quote_scan_ratio'])<=1
            assert Fraction(r['bit_visit_ratio'])<=1
            regimes.append(dict(limbs=n,width=a,operation=op,**r))
    print(json.dumps(dict(cases=cases,arithmetic=regimes,tuple_slots=[tup([1]*j) for j in (1,2,4)],
                          scope='Selected core loops and cumulative byte requests only; illustrative 4-byte limbs, sizeof headers symbolic; no runtime measurements',
                          controls=dict(case_totals=3,regime_rows=6,regime_assertions=18,tuple_rows=3)),indent=2))

if __name__=='__main__':
    main()
