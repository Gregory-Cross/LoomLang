import sys; sys.path.insert(0, sys.argv[1]); import networks
sys.setrecursionlimit(10000)
def count(n, net):
    st=[0,0,0,0]  # comparators seen, writes, leaves, splits
    def go(s,k):
        while k<len(net):
            i,j=net[k]; st[0]+=1; a,b=s[i],s[j]; k+=1
            if a==2 and b==2:
                st[3]+=1; st[1]+=2; t=list(s); t[i]=0; go(t,k); s=list(s); s[i]=s[j]=1
            elif a==1 and b!=1 or b==0 and a!=0: s=list(s); s[i],s[j]=b,a; st[1]+=1
        st[2]+=1
        t=''.join(map(str,s)).lstrip('0').rstrip('1'); assert t in('','2'),s
    go([2]*n,0); return st
def best_order(n,net):
    return net
for n in range(4,19): 
    net=networks.network(n); print(n,len(net),count(n,net), 2**n)
