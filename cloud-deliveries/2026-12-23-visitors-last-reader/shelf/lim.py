import sys;sys.argv=[sys.argv[0],sys.argv[1]]
src=open(__file__.replace('lim','t0810')).read().split('# --- cases')[0];exec(src)
Q=[n for n in range(100,1100) if isprime(n)][::4]
with ThreadPoolExecutor(3) as ex:o=list(ex.map(go,((i,P(n,tree(n))) for i,n in enumerate(Q))))
print('no answer:',[n for n,r in zip(Q,o) if r[0]!='SHOWN']);print('shown:',[n for n,r in zip(Q,o) if r[0]=='SHOWN']);
