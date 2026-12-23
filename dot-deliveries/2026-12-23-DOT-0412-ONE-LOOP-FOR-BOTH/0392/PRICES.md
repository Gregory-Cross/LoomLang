# E3 model tariff and proposed alternatives

bits(0)=1; h(natural)=bits(n), h(tuple/case)=1; a,b operand bits, m=max, p=bits(2(a+b+2)).
E3: entry/read/literal/ordinary call each (1,0); let/choice structural. Natural add (a+b+3(m+1)+4p,bits(result)); sub (2a+b+2(m+1)+4p,bits(truncated result)); compare (a+b+4+4p+(2m if a=b else0),2). Wrong-kind binary (h(x)+h(y)+1,0) returns none. Tuple j fields (sum h+j+1,j+1). Length tuple (1+bits(j),bits(j)); wrong kind (h+1,0). Get inside (2+bits(i),0); otherwise (h(t)+h(i)+1,0). Case formation (h(v)+2,2). E3 has no actual multiply; examples use explicit recursive repeated add and sub. Calls pay once after arguments. No E3 loop form; proposed table index fee from MEANING.md.

Second best append(t,v): evaluate t then v. If t is a tuple, append at last position, build new immutable tuple with all old references and v; quote same as E3 tuple of j+1 fields (sum h of all positions+j+2,j+2), whole commitment. Read each contribution; no per-position dynamic program read other than operand evaluation. No reuse credit even if interned. Wrong kind (h(t)+h(v)+1,0) returns none. Append has no mutation or hidden growth capacity. Program uses tail recursion carrying flat tuple; every test, argument and call paid. Persistent copies expensive but this is a reusable primitive beyond table, incl unknown final length.

Pair-chain builder ordinary E3: row(n,args)=chain(0,n,args); chain(i,n,args)=case compare(i,n) of less: tuple(cell(i,args),chain(add(i,1),n,args)), otherwise empty literal. No tuple pattern, head via get. Every cons costs h(cell)+1+3, C3; recursion has pending tail, ascending cell evaluation, reverse cons construction. Distinct representation, normalize only in outside oracle, no free Loom flatten operation.

Append builder: row(n,args)=go(0,n,empty,args); go(i,n,acc,args)=case compare(i,n) of less: go(add(i,1),n,append(acc,cell(i,args)),args); otherwise acc. All repeated reads explicit. Cell order same ascending as table/chain, extra advancement arithmetic before cell differs.
Table builder: row(n,args)=table i<n of cell(i,args); row call and its bound read paid; cell call arguments/read ordinary.
