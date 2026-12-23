"""judge.py EVALUATOR FOLDER : runs FOLDER/1..4.loom on the hidden inputs. Expected answers come from Python, frozen before any reader wrote."""
import sys,random;from loomrun import *
R=random.Random(2212)
G={1:(200000,40000),2:(160000,13000),3:(100000,9000),4:(60000,6000)}
def maj(t):
    for v in set(t):
        if 2*t.count(v)>len(t): return ('case','option',2,1,v)
    return ('case','option',2,0,[])
def best(t):
    return max([0]+[sum(p-q for p,q in t[i:j]) for i in range(len(t)) for j in range(i,len(t)+1)])
def deep(v): return v if type(v) is int else sum(map(deep,v))
def nest(d): return R.randrange(30) if d==0 or R.random()<.35 else [nest(d-1) for _ in range(R.randrange(4))]
chain=0
for i in range(25): chain=[chain,i]
sh=lambda t:R.sample(t,len(t))
T={1:(lambda x:x[0]*x[1],[[0,0],[0,9],[9,0],[1,1],[7,6],[2**64,2**64],[2**64-1,2**64-1],[3,2**64-1],[2**64-1,3],[123456789,987654321]]),
2:(maj,[[],[5],[1,2],[3,3],[1,2,3],[0,0,1],sh([7]*76+[1]*74),sh([7]*75+[1]*75),[1,2]*74+[2,2],sh([4]*60+list(range(10,100))),[9]*150]),
3:(best,[[],[[0,3]],[[3,0]],[[2,5],[1,9]],[[1,0],[0,5],[4,0],[0,1],[3,0]],[[5,5]]*4,[[R.randrange(9),R.randrange(9)] for _ in range(120)],[[0,7]]*119+[[2,1]],[[R.randrange(40),R.randrange(30)] for _ in range(120)]]),
4:(deep,[5,0,[],[[]],[1,[2,[]],[[3]]],[[[[[4]]]],4],chain,list(range(20)),[nest(4) for _ in range(3)],[[],[[],[]],0]])}
if __name__=='__main__':
    ev,folder=sys.argv[1:3]
    for n,(f,xs) in T.items():
        try: src=open(f'{folder}/{n}.loom',encoding='utf-8').read();pr,c=parse(src)
        except (OSError,Bad) as e: print(n,'UNREADABLE',e);continue
        ok=0;top=[0,0];notes=[]
        for x in xs:
            r,paid=run(ev,doc(pr,c,x,*G[n]));w=f(x)
            if paid: top=[max(a,b) for a,b in zip(top,paid)]
            if 'result' in r and same(r['result'],w): ok+=1
            else: notes.append(f'{text(x)[:50]} want {text(w)[:30]} got {str(r)[:230]} paid {paid}')
        print(f'task {n}: {ok}/{len(xs)} right, largest paid {top}')
        for z in notes[:4]: print('   ',z)
