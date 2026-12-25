# independent table E4-b, written from EDITION.md; compares with Grid.lean's output
import sys,collections
B=lambda n:max(1,n.bit_length())
def price(op,x,y):
    a,b=B(x),B(y);m=max(a,b);p=B(2*(a+b+2));u=2**b-1;l=0 if b==1 else 2**(b-1)
    if op=='mul':
        R=a+b;return 'mulNatural',a+b+R+(R+8*p)+a*b+2*R,B(x*y),sorted({1,m}) if min(a,b)==1 else [a+b-1,a+b],str(x*y),f'[1:0:{a-1}:column 2:0:{b-1}:column]','[]'
    if op=='divmod':
        if y==0:return 'divmodZero',a+b+3+0+1,3,[3],f'0/{x}','-','-'
        if a<b:R=a+4;return 'divmodShort',a+b+R+8*p+R,a+4,[a+4],f'0/{x}','-',f'[1:{a-1}:0:remainder]'
        Bf=b+1;K=max(1,a-b+1);R=a+4;q,r=divmod(x,y)
        g=Bf+K*(Bf+1)+b+R;assert g==K*Bf+2*K+3*Bf+1
        w=a+b+R+Bf+K+8*p+g;assert w==3*a+b+6+8*p+g
        return 'divmodFunded',w,3+B(q)+B(r),[a+4] if b==1 else [max(5,a-b+4),R],f'{q}/{r}',f'[1:{a-1}:0:dividend 2:0:{b-1}:divisor]','[]'
    if op=='shl':
        if x==0:return 'shlZero',a+b+1+4*B(2*3)+1,1,[1],'','-','[]'
        R=a+u;return 'shlNatural',a+b+R+4*B(2*(R+2))+b+R,a+y,[a+l,a+u],'',f'[2:{b-1}:0:amount]',f'[1:0:{a-1}:copy]'
    if op=='shr':
        p=B(2*(a+2))
        if b<=B(a):R=max(1,a-l);return 'shrNatural',a+b+R+4*p+b+R,max(1,a-y),[max(1,a-u),R],str(x>>y),f'[2:{b-1}:0:amount]','[]' if y>=a else f'[1:{y}:{a-1}:copy]'
        return 'shrNatural',a+b+1+4*p+1,1,[1],str(x>>y),'-','[]'
    R,v,S={'and':(min(a,b),x&y,[a] if a==b else [1,min(a,b)]),'or':(m,x|y,[m]),'xor':(m,x^y,[m] if a!=b else [1,max(1,a-1)])}[op]
    c=B(v);t=R
    size=' '.join(f'{i}:{min(t,w)-1}:{c-1}:column' for i,w in((1,a),(2,b)) if min(t,w)>=c)
    return op+'Natural',a+b+R+4*p+R+1,c,S,str(v),f'[{size}]',f'[1:0:{min(c,a)-1}:column 2:0:{min(c,b)-1}:column]'
n=0;bad=[];rows=collections.Counter();occ=collections.defaultdict(set);S={}
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t')
    if f[0]=='sched':
        a,b,L=map(int,f[1:]);k=a-b+1;n+=1
        if L!=(b+1)+k*(b+2)+b+a+4:bad.append(f)
        continue
    x,y=int(f[1]),int(f[2]);r,w,c,s,v,sz,st=price(f[0],x,y)
    want=[f[0],f[1],f[2],r,str(w),str(c),str(s[0]),str(s[-1]),v,sz,st];n+=1;rows[r]+=1
    if want!=f:bad.append((f,want))
print(n,'lines',dict(rows),len(bad),'differences');print(*bad[:5],sep='\n')
sys.exit(bool(bad) or n<30000)
