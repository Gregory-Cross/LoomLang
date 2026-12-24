"""Own count for the words of README, all operands up to 6 digits (x and y): is R the greatest construction? are the shown bounds reached?"""
import collections
b=lambda n: max(1,n.bit_length())
C=collections.defaultdict(set)
for x in range(64):
    for y in range(64):
        k=(b(x),b(y))
        r=dict(add=b(x+y),sub=b(max(0,x-y)),mul=b(x*y))
        r["and"]=b(x&y); r["or"]=b(x|y); r["xor"]=b(x^y); r["shl"]=b(x<<y); r["shr"]=b(x>>y)
        if y: r["divmod"]=3+b(x//y)+b(x%y)
        for o,c in r.items(): C[o,*k].add(c)
def R(o,a,B):
    m=max(a,B); L=0 if B==1 else 2**(B-1)
    return {"and":min(a,B),"or":m,"xor":m,"mul":a+B,"shl":a+2**B-1,"shr":max(1,a-L),"divmod":a+4,"add":m+1,"sub":m}[o]
for o in ("and","or","xor","mul","shl","shr","divmod","add","sub"):
    off=[(a,B,R(o,a,B),max(C[o,a,B])) for a in range(1,7) for B in range(1,7) if R(o,a,B)!=max(C[o,a,B])]
    print(o,"R is the greatest that occurs" if not off else "R larger than what occurs in %d of 36 pairs of widths, first (a,b,R,greatest)"%len(off),off[:4])
print("sub sets",{k[1:]:sorted(v) for k,v in C.items() if k[0]=="sub" and k[1]<4 and k[2]<4})
print("add sets",{k[1:]:sorted(v) for k,v in C.items() if k[0]=="add" and k[1]<4 and k[2]<4})
