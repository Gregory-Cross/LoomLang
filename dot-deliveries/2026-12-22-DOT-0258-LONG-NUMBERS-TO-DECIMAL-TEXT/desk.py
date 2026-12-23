"""Bounded desk transcription, not C execution. Standard library only."""
from fractions import Fraction as F
from pathlib import Path
from random import Random
import hashlib, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
B = 1 << 32
M = B - 1
MAX64 = (1 << 64) - 1
D = 10**9
QWORDS = (1204071639, 2112355276, 1292913986)
Q = sum(w*B**i for i,w in enumerate(QWORDS))

def bind_inputs():
    binding = json.loads((ROOT/'public-inputs.json').read_text())
    assert len(binding['files']) == 4
    for row in binding['files']:
        assert hashlib.sha256((ROOT/'inputs'/row['path']).read_bytes()).hexdigest() == row['sha256']
    return len(binding['files'])

# Exact enclosure of ln(t) by a finite geometric-tail majorant.
def interval(t, N=200):
    z = F(t-1,t+1)
    s = F(0)
    powz = z
    for k in range(N):
        s += 2*powz/(2*k+1)
        powz *= z*z
    tail = 2*powz/((2*N+1)*(1-z*z))
    return s, s+tail

def certificate():
    al, ah = interval(2)
    bl, bh = interval(10)
    lo, hi = al/bh, ah/bl
    scale = 1 << 96
    assert F(Q-1,scale) < lo < hi < F(Q,scale)
    assert hi < F(1,2)
    assert hi+F(MAX64,scale)<1
    return {
        'terms': 200, 'Q': Q, 'Q_words': list(QWORDS),
        'enclosure': '(Q-1)/2^96 < ln(2)/ln(10) < Q/2^96',
        'lower_certificate_positive': lo > F(Q-1,scale),
        'upper_certificate_positive': F(Q,scale) > hi,
        'gap_less_than_one': hi+F(MAX64,scale) < 1,
    }

# C lines 15-29. Python shifts/masks explicitly match fixed word widths.
def decimal_size9(bits):
    assert 1 <= bits <= MAX64
    aa = [bits & M, bits >> 32]
    p = [0]*5
    for i in range(2):
        c = 0
        for j in range(3):
            v=aa[i]*QWORDS[j]+p[i+j]+c
            assert 0 <= v <= MAX64
            p[i+j]=v & M
            c=v >> 32
        assert 0 <= c <= M and p[i+3] == 0
        p[i+3]=c
    u=(p[4]<<32 | p[3])+1
    assert u == ((bits*Q) >> 96) + 1 <= MAX64
    return u

def limbs(n):
    a=[]
    while n:
        a.append(n & M)
        n >>= 32
    return tuple(a or [0])

def fresh_stats():
    return {'cases':0,'input_words':0,'digit_steps':0,'groups':0,
            'limb_steps':0,'trimmed_words':0,'exact_size':0,'slack_one':0,
            'copy_bytes':0,'move_bytes':0,'max_input_bits':0,
            'max_text_digits':0,'max_word_iterations_one_case':0}

# C lines 35-83: healthy successful allocation path only, no host faults.
def convert(x, n0, stats):
    n=len(x)
    assert n>=1 and (n==1 or x[-1]>0) and all(0<=v<=M for v in x)
    hi=x[-1]
    top=0
    t=hi
    while t: 
        top+=1
        t>>=1
    if not top:
        top=1
    assert n-1 <= (MAX64-top)//32
    bits=(n-1)*32+top
    assert bits==max(1,n0.bit_length())
    u=decimal_size9(bits)
    cap=u+1
    a=list(x)
    s=['?']*cap
    k=n
    pos=cap-1
    s[pos]='\0'
    groups=steps=trimmed=digits=0
    while True:
        r=0
        for i in range(k-1,-1,-1):
            v=(r<<32)|a[i]
            assert 0<=v< D*B <= (1<<64)
            a[i],r=divmod(v,D)
            assert 0<=a[i]<=M and 0<=r<D
            steps+=1
        while k and not a[k-1]:
            k-=1
            trimmed+=1
        groups+=1
        if k:
            for _ in range(9):
                pos-=1
                assert 0<=pos<cap-1
                s[pos]=chr(48+r%10)
                r//=10
                digits+=1
            assert r==0
        else:
            while True:
                pos-=1
                assert 0<=pos<cap-1
                s[pos]=chr(48+r%10)
                r//=10
                digits+=1
                if not r:
                    break
            break
    # memmove(s,s+pos,cap-pos); source copied first, including NUL
    moved=s[pos:cap]
    s[:cap-pos]=moved
    assert s[digits]=='\0' and all('0'<=c<='9' for c in s[:digits])
    out=''.join(s[:digits])
    want=str(n0)
    assert out==want
    assert digits==len(want) and u-digits in (0,1)
    assert groups == (digits+8)//9
    assert trimmed==n
    assert sum(w<<(32*i) for i,w in enumerate(x))==n0
    stats['cases']+=1
    stats['input_words']+=n
    stats['digit_steps']+=digits
    stats['groups']+=groups
    stats['limb_steps']+=steps
    stats['trimmed_words']+=trimmed
    stats['slack_one']+=u-digits
    stats['exact_size']+=1-(u-digits)
    stats['copy_bytes']+=4*n
    stats['move_bytes']+=digits+1
    stats['max_input_bits']=max(stats['max_input_bits'],bits)
    stats['max_text_digits']=max(stats['max_text_digits'],digits)
    stats['max_word_iterations_one_case']=max(stats['max_word_iterations_one_case'],steps)

def panel():
    stats={}
    def start(tag): 
        stats[tag]=fresh_stats()
        return stats[tag]
    def check(n,s): convert(limbs(n),n,s)
    s=start('small_0_through_199999')
    for n in range(200000): check(n,s)
    print('small complete',s,flush=True)
    s=start('powers_of_2_and_neighbours')
    for k in range(4000):
        p=1<<k
        for n in (p-1,p,p+1):check(n,s)
    print('powers 2 complete',s,flush=True)
    s=start('powers_of_10_and_neighbours')
    p=1;k=0
    while p.bit_length()<=4000:
        for n in (p-1,p,p+1):check(n,s)
        p*=10;k+=1
    print('powers 10 complete',k,s,flush=True)
    s=start('random_1_through_200_words')
    rng=Random(25820261222)
    for _ in range(10000):
        n=rng.randrange(1,201)
        a=tuple([rng.getrandbits(32) for _ in range(n-1)]+[rng.randrange(1,B)])
        x=sum(w<<(32*i) for i,w in enumerate(a))
        convert(a,x,s)
    print('random complete',s,flush=True)
    tot=fresh_stats()
    for tag,s in stats.items():
        for k,v in s.items():
            if k.startswith('max_'):
                tot[k]=max(tot[k],v)
            else:
                tot[k]+=v
    return stats,tot,k

def illustrative_steps(x,radix):
    # Mathematical quotient formula only, not implementation of today's runtime.
    s=0
    while True:
        s += max(1,(x.bit_length()+31)//32)
        x//=radix
        if not x:
            return s

def crossover():
    # Conditional symbolic count units, no measured cost. Leaf n0=32.
    g=F(107,200)
    rows=[]
    for coeff in (1,2,4,8):
        n=32
        cost=g*n*n
        k=5
        while k<20:
            k+=1;n*=2
            cost=2*cost+coeff*3**k
            if cost<g*n*n:
                rows.append({'split_coefficient':coeff,'first_power2_words':n,
                             'grouped_model':str(g*n*n),'split_model':str(cost)})
                break
    return rows

if __name__=='__main__':
    print(sys.version,flush=True)
    count=bind_inputs()
    cert=certificate()
    sizes=(1,2,31,32,33,2**32-1,2**32,2**63-1,2**63,MAX64)
    for b in sizes:decimal_size9(b)
    cert['width_only_controls']=len(sizes)
    print('input hashes',count,'exact certificate',cert,flush=True)
    stats,tot,_=panel()
    compare=[{'decimal_digits':len(str(x)),'single_digit_word_steps':illustrative_steps(x,10),
              'nine_digit_word_steps':illustrative_steps(x,D)}
             for x in (0,1,2**32-1,2**64-1,10**100-1,10**300-1)]
    result={'inputs_verified':count,'certificate':cert,'panel':stats,'total':tot,
              'conditional_comparison':compare,'conditional_crossover':crossover(),
              'limits':'Finite healthy successful-allocation arithmetic only; no native/installed C, no body of current m1_nat_decimal; no performance measurement.'}
    (HERE/'DESK.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)
