import json
def bits(n):return max(1,n.bit_length())
def Q(t):return 4*t+4+4*bits(4*t+4)
for r in map(json.loads,open('LOWER-MODEL.jsonl')):
    if not r['expected']:
        n,k,l,M=r['n'],r['r'],r['l'],r['pattern_count']
        B,K=bits(n),bits(k)
        exp=(n*n)//4 if r['kind']=='schur' else sum(n-(l-1)*d for d in range(1,(n-1)//(l-1)+1))
        assert M==exp
        W=12+B+Q(B)+n*(8+B+Q(K))+M*(l+3+(l-1)*(10+2*B+Q(K)))
        C=B+2+2*n+2*(l-1)*M
        assert r['model']['W']<=W and r['model']['C']<=C
        print(r['key'],W,C)
