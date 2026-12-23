# Frozen manual predictions
Notation: peak = largest_alive; normal grants (10000,10000,10000). Entry costs 1W. For main with one parameter, room=2+r(root). Leaf has r=1, binary has r=2, let(init leaf/body leaf)=2. Document values cost zero. Each line gives predicted outcome / peak / paid W,C where specified, plus intended separating detail. The start names below are fixed before implementation.

01 literal 2: return 2 /3 /2,0.
02 parameter document 2: return 2 /3 /2,0.
03 empty tuple: return () /4 /2,1.
04 one tuple of 2: return (2) /5 /6,2.
05 two document 2 fields: return (2,2) /7 /10,3.
06 case truth.1(2): return /5 /6,2.
07 add 2+2: a=b=2,m=2,p=4; w=29; return 4 /7 /32,3.
08 sub 2-2: w=28; return 0 /5 /31,1.
09 sub 1-2: a=1,b=2,m=2,p=4; w=26; return 0 /5 /29,1.
10 compare 2=2: w=28; return order.1 /6 /31,2.
11 compare 1<2: w=23; return order.0 /6 /26,2.
12 length document tuple (2): w=2; return 1 /4 /4,1.
13 get document tuple (2), index 0: w=3; return 2 /4 /6,0.
14 get same tuple, index 2: w=4; return none /4 /7,0.
15 length natural 2: w=3; return none /3 /5,0.
16 add tuple (2) and 2: w=4; return none /4 /7,0.
17 let binds formed empty tuple and returns same pointer: room4, V1; return () /5 /3,1.
18 tuple of two independently formed empty tuples: room4; two children V2 plus outer3 /9 /8,5.
19 let binds formed empty tuple then forms tuple of two reads of binding: room5, V1+3 /9 /8,4.
20 ordinary call to identity with document argument: room main3+callee3 /6 /4,0.
21 call to identity with formed empty argument: room6,V1 /7 /4,1.
22 tuple with waiting first formed empty and second call identity(document): room main4+callee3+V1 /8 /9,4. Outer formation peak main4+V1+3=8.
23 self jump in analysis: input document option.1(empty), branch call self(payload), new subject empty tuple wrong kind -> none. main room4; peak4 /5,0; no second room, call growth zero.
24 L refusal at entry (L=2): live /0 /0,0.
25 L refusal at empty tuple (L=3): live /3 /1,0.
26 W refusal at entry (W=0,L=0): work /0 /0,0; no LiveCheck.
27 C refusal at empty tuple (C=0,L=3): construction /3 /1,0; no LiveCheck at refusal.
28 hold stop at empty tuple: hold /3 /1,0; passed LiveCheck but no committed peak.
29 commit stop at empty tuple: commit /4 /2,1.
30 before-quote stop at empty tuple (L=3): before-quote /3 /1,0.
