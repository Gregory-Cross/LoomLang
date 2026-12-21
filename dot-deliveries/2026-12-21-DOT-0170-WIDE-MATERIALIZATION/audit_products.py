"""Independent export-only replay of numeric witnesses and single-request arithmetic."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

D=10**9
B=1<<30
R='entry literal variable call return add sub mul wrong_kind tuple'.split()
C='a r t w'.split()
F=('exact','one-less')
M=('fixed','joint','reader_only')
CHANGE={0:-131074,1:-131074,2:1,3:-4295098369}
A=(131074,131074,0,4295098369)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def artifact(ex):
    assert ex < 262144
    v=2**ex
    q=v
    parts=[]
    while q:
        q,r=divmod(q,D)
        parts.append(str(r).rjust(9,'0'))
        assert len(parts)*9<=80000
    groups=[parts[-1].lstrip('0'),*reversed(parts[:-1])]
    dec=''.join(groups).encode('ascii')
    hdr=b'N'+dec+b'\n'
    poly,k=0,1
    for c in reversed(hdr):
        poly=(poly+k*(c+1))%1_000_000_007
        k=(257*k)%1_000_000_007
    n=ex//30
    digit=2**(ex-30*n)
    lbytes=b'\0'*(4*n)+digit.to_bytes(4,'little')
    ans={"exponent":ex,"bit_width":v.bit_length(),"limb_count":n+1,"first_limbs":[0,0],
         "last_limbs":[0,digit],"nonzero_limbs":[[n,digit]],"limbs_le_u32_sha256":digest(lbytes),
         "decimal_digits":len(dec),"decimal_groups":len(groups),"decimal_sha256":digest(dec),
         "decimal_first_groups":groups[:3],"decimal_last_groups":groups[-3:],
         "header_bytes":len(hdr),"header_sha256":digest(hdr),"header_fingerprint":poly}
    return ans,dec

def predicted_invoice(bill):
    return [*bill,sum(bill)]

def check_result(t,bill,paid,budget,expect_hdr):
    paid = bool(paid)
    q=predicted_invoice(bill); debit=q[-1] if paid else 0; spare=budget-debit
    assert t==dict(quote=q,effective_invoice=q,budget=budget,
       status="paid" if paid else "fuel.insufficient",effective_step=0,callbacks=int(paid),
       failed_debit=None if paid else 0,used=debit,remaining=spare,
       during=[debit,spare] if paid else None,argument_lookups=[[1,1,True],[2,1,False]],
       nodes_before=2,nodes_after=2+int(paid),insertion_delta=int(paid),
       result=["PRODUCT",131073,expect_hdr,[2,2,True]] if paid else None)
    text='mul('+','.join(map(str,q))+')'
    bal=f'{debit},{spare}'
    return ("budget="+str(budget)+";"+'|'.join([text,t['status'],text,'0',
          '-' if paid else '0',bal,str(int(paid)),bal if paid else '-',str(int(paid))]))

def audit(p):
    data=json.loads(p.read_bytes())
    assert data['schema']=='loom-desk-actual-meter-materialization/1'
    assert data['commit']=='0f6015e48b41d4b4fd397a8b2576f6c147934bb1'
    art, ad=artifact(65536); prd, pd=artifact(131072)
    assert all(data['operand'][k]==v for k,v in art.items())
    assert all(data['product'][k]==v for k,v in prd.items())
    assert data['caps']==dict(integer_bits=262144,decimal_digits=80000,product_limb_pairs=6000000)
    assert len(ad)<=80000 and len(pd)<=80000 and prd['bit_width']<=262144
    assert data['limb_pairs']==art['limb_count']**2==4774225<=6000000
    assert data['column_max_raw_coefficient']==2**32
    drop=digest(b'N'+pd[:-18]+pd[-9:]+b'\n')
    assert data['product']['dropped_group_header_control_sha256']==drop
    assert data['square_and_double']==[[2**k,0 if k==0 else 2**(k-1),int(k==0),2**k+1] for k in range(17)]
    hdr=prd['header_sha256']
    assert sorted(q['line'] for q in data['cases'].values())==[71,72]
    assert len(data['controls'])==2
    for c in data['controls']:
        f=c['funding']; k=sum(A)-(f==F[1])
        assert c['agreement'] and c['expected']==c['subject']
        assert c['probe_projection']==check_result(c['subject'],A,f==F[0],k,hdr)

    seen=set()
    stats=Counter()
    for row in data['cells']:
        r, col, f, mode=(row[k] for k in ('row','component','funding','path'))
        key=(r,col,f,mode)
        assert key not in seen and f in F and r in R and mode in M
        seen.add(key); i=C.index(col)
        v=r=='mul'
        modified=list(A)
        if v:
            modified[i]+=CHANGE[i]
        old=data['reference_rows'][r][i]
        assert (row['old'],row['new'])==(old,'One' if old=='Zero' else 'Zero')
        n=sum(A if mode==M[0] else modified)-(f==F[1])
        ex,sub=(A,modified) if mode==M[0] else (modified,modified if mode==M[1] else A)
        is_paid = n>=sum(sub)
        e=check_result(row['expected'],ex,n>=sum(ex),n,hdr)
        s=check_result(row['subject'],sub,is_paid,n,hdr)
        eq=e==s
        assert row['expected_probe_projection']==e and row['subject_probe_projection']==s
        assert row['same_observation'] is eq and row['active'] is v
        delta=[k for k in row['expected'] if row['expected'][k]!=row['subject'][k]]
        assert row['changed_fields']==delta
        assert row['false_shared_agreement_vs_documented_rule'] is (v and mode=='joint')
        stats[(mode,eq,is_paid)]+=1
    assert len(seen)==len(data['cells'])==240
    assert [sum(v for (path,eq,p),v in stats.items() if path==mode and not eq) for mode in M]==[8,0,8]
    assert sum(v for (_,_,paid),v in stats.items() if paid)==120
    muts={r['tag']:r for r in data['mutants']}
    assert len(muts)==6
    for tag in ('truncate_32bit','drop_decimal_group'):
        m=muts[tag]
        assert m['changed_fields']==['result'] and m['probe_projection_diff'] is False
    assert muts['truncate_32bit']['altered']['result']==['ZERO',0,digest(b'N0\n'),[2,2,True]]
    assert muts['drop_decimal_group']['altered']['result'][2]==drop
    assert muts['exponent_is_width']['altered']['quote'][:4]==[131072,131072,0,2**32]
    assert muts['quote_without_product']['altered']['result'] is None
    assert muts['duplicate_argument_node']['altered']['nodes_before']==3
    m=muts['build_on_shortfall']['altered']
    assert m['callbacks']==1 and m['status']=='fuel.insufficient' and m['used']==0
    print('PASS: two materialized integer/decimal artifacts; every matrix cell and both controls; six rejecting controls, two invisible in probe projection.')

if __name__=='__main__':
    audit(Path(sys.argv[1]))
