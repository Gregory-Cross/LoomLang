import pathlib,json,collections,math,hashlib
q=pathlib.Path(__file__).resolve().parents[1];inp=q/'inputs/dot-deliveries';pr=lambda *a:print(*a)
# Compare count of forbidden sum pairs and prefix equality comparisons direct.
for n in range(1,501):
 s=sum(1 for a in range(1,n+1) for b in range(a,n+1) if a+b<=n)
 assert s==n*n//4
pr("Schur M(n)=floor(n^2/4) checked 1..500; n=13 ->",13*13//4)
for m in (0,1,2,5,13):pr("prefixeq",m,"index checks",m+1,"field compares",m,"total",2*m+1)
# Counterexample to unbound chunk joining: deterministic shelves of squares sides 21..1.
squares=[];x=y=k=0
for s in range(21,0,-1):
 if x+s>112:y+=k;x=k=0
 if k==0:k=s
 squares.append([x,y,s]);x+=s
assert all(0<=x and 0<=y and x+s<=112 and y+s<=112 for x,y,s in squares)
assert all(x+s<=X or X+S<=x or y+s<=Y or Y+S<=y for i,(x,y,s) in enumerate(squares) for X,Y,S in squares[i+1:])
pr("partial-only shelf",squares,"sum area",sum(s*s for x,y,s in squares),"required",112**2)
# Matrix carry: N=65 and all 255 factors, digit 4,226,625 -> low 32,321 and carry1.
value=65*255*255;B=2**22
assert value==4226625 and value%B==32321
pr("matrix carry",value,"base",B,"quotient/remainder",divmod(value,B));pr("64 safe?",64*255*255<B)
# Natural sub quote disagreement, no sub in emitted structure programs.
bits=lambda n:max(1,n.bit_length())
for x,y in ((0,0),(1,4),(8,1),(7,7)):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2));old=a+b+m+4*p+2*m;new=a+b+a+4*p+2*(m+1)
 pr("sub",x,y,old,new)
d=next(inp.glob('*0427*'));n=0
for f in sorted((d/'PROGRAMS').glob('*.json')):
 data=json.loads(f.read_text());s=json.dumps(data,separators=(',',':'))
 assert '"prim","sub"'not in s
 n+=1
pr("emitted programs no sub",n)
# Check cited count table closed-form consistency, not general proof.
for n in (32,64):
 pr("Hadamard fitted E(n)",n,(20*n**3+63*n*n+53*n+24)//2)
