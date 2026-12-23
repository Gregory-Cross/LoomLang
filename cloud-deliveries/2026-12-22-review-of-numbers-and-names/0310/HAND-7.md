Wed Dec 23 05:41:17 UTC 2026

# HAND-7 — seven prices worked by hand from E3-b and the program text, before any run of them
No meter or evaluator was used. None of the seven arguments occurs in my random run or in the author's predictions (looked up by argument only). The working was checked against two prices already seen (read of 0/0 = 282, neg of 0/1 = 455).
fromint of a wrong shape was NOT chosen: only two prices are possible there (36 and 47) and both were already seen.
Each block is W, C, events (ev). R = read, literal or call = 1,0.

## Rows by operand widths
K (compare; C 2): (1,1)24 (2,1)=(1,2)23 (2,2)28 (3,1)24 (3,2)=(2,3)25 (3,3)36.
A (add; C bits of result): (1,1)24 (2,1)28 (2,2)29 (3,1)32. S (sub; C bits of result): (1,1)23 (2,2)28 (3,1)31 (3,2)32.
get: field 0 or 1 = 3, field 2 or 3 = 4, field 4 = 5. "G5" = read, literal, get of field 0/1 = 5,0,3ev. "Z" = compare(x,'zero) with x=0: 2R+24 = 26,2,3ev.

## Blocks
RS = q_rawstatus body on a well-kinded pair <zrow.k(u),d>:
 length 1+3 C2; 'two 1; call 1; nat_eq 2R+28+call+'one = 32 C2 -> 38,4,9ev. 'one, K(1,1) 25,2,2ev. two G5 10,0,6ev.
 q_isint: 2R + 2R + isnat(7R+K(u,u)); then 'one,K(1,1): 36+K(u,u),4,14ev. q_isnat(d): 34+K(d,d),4,12ev. compare(d,0) 2+K(d,0),2,3ev; answer literal 1.
 RS = 146+K(u,u)+K(d,d)+K(d,0), C16, 47ev.
GCD(a,0) = 2+K(0,0)+1 = 27,2,4ev. GCD(a,b) = 7+K(b,0)+REM(a,b)+GCD(b,a mod b); own C 2, own ev 8.
REM(n,d), d>n: 3+K(d,n),2,4ev. Otherwise [2+K(d,n),2,3ev] + [4+A(d,d),bits(2d),5ev] + REM(n,2d) + [2+K(d,r),2,3ev] + ([1,0,1ev] or [2+S(r,d),bits(r-d),3ev]).
 REM(2,2) = 30+33+[REM(2,4) 28]+30+30 = 151; C 2+3+2+2+1=10; 18ev.
 REM(3,2) = 30+33+[REM(3,4) 28]+30+30 = 151; C10; 18ev. rest 1.
 REM(5,3) = 27+33+[REM(5,6) 39]+27+34 = 160; C 2+3+2+2+2=11; 18ev. rest 2.
 REM(2,1) = 25+28+REM(2,2)151+26+1 = 231; C 2+2+10+2=16; 30ev. rest 0.
 REM(3,1) = 25+28+REM(3,2)151+26+25 = 255; C 2+2+10+2+1=17; 32ev. rest 0.
ST = q_status body, valid pair, numerator zrow.0: 44+RS+GCD+K(gcd,1); C 20+C(GCD); ev 65+ev(GCD).
 numerator zrow.1(u): 45+A(u,1)+RS+GCD+K(gcd,1); C 20+bits(u+1)+C(GCD); ev 67+ev(GCD).
 made of: read, call, RS, Z, G5, call size, size body (2R, or 3R+A), G5, call gcd, GCD, 'one, K(gcd,1), answer literal.

## H1 neg <zrow.1(4),3> (-5/3 -> 5/3)
RS = 146+36+28+23 = 233. GCD(5,3): 7+23+160=190,13,26; (3,2): 7+23+151=181,12,26; (2,1): 7+24+231=262,18,38; (1,0): 27,2,4. Sum 660,45,94.
ST = 45+32+233+660+24 = 994; C 20+3+45=68; ev 161.
negcore: G5 5 + call 1 + neg body (2R, 'one, A(4,1)32 C3, case over 5: 3+2=5 C2 = 40,5,5ev) + G5 5 + tuple (1+2)+3=6 C3 = 57,8,13ev.
main 4 (4ev); read+call 2; ST 994; Z 26; read+call 2; negcore 57; case 3 C2.
**W 1088, C 80, events 186, value qout.0(⟨zrow.0(5),3⟩)**

## H2 inv <zrow.1(2),5> (-3/5 -> -5/3)
RS = 146+28+36+24 = 234. GCD(3,5): 7+24+[REM(3,5)=3+25=28] = 59,4,12; then GCD(5,3) 660,45,94 -> 719,49,106.
ST = 45+28+234+719+24 = 1050; C 20+2+49=71; ev 173.
invcore: G5 5, call 1, size body 3+28=31 (C2,4ev), 'zero 1, K(2,1)23 (C2) = 61,4,10ev; read+call 2; recipval; case 3 C2.
 recipval: two G5 10; case zrow.1[sub(5,1)]: 1+2+31(C3)+5(C2)=39,5,5ev; size: 2+31=33,2,6ev; tuple 6,3 -> 88,10,18ev. invcore 154,16,31ev.
main 4; 2; 1050; Z 26; 2; 154.
**W 1238, C 89, events 215, value qout.0(⟨zrow.1(4),3⟩)**

## H3 read <zrow.0(0),2> (0/2 -> 0/1)
RS = 146+24+28+23 = 221,16,47ev. main 4; 2; RS; Z 26; read+call normal 2; two G5 10; call red 1; read+call size+2R body 4; Z 26; <n,'one> 2R+5(C3)=7; case 3 C2.
**W 306, C 25, events 76, value qout.0(⟨zrow.0(0),1⟩)**

## H4 read <zrow.1(3),0> (denominator 0)
RS = 146+28+24+24 = 222,16,47ev. main 4; 2; RS; read,'zero,K(1,0)24 = 26 C2; read+call err 2; read,'one,K(1,1)24 = 26 C2; 'empty 1; case 3 C2.
**W 286, C 22, events 63, value qout.1(⟨⟩)**

## H5 cmp <3/1, <zrow.0(1)>> (second operand is a one-field tuple)
main: 2R, two G5, call = 13,0,9ev. ST(3/1): RS 146+28+24+24=222; GCD(3,1) 7+24+255=286,19,40; (1,0) 27,2,4 -> 313,21,44; ST 44+222+313+24=603, C41, 109ev. 2R before it, Z 26 after it.
ST(b): read+call 2; [read, length j=1: 2 C1, 'two, call, nat_eq 2R+K(1,2)23+call+'zero=27 C2] 32,3,9ev; 'one,K(0,1)24 = 25 C2; 'two 1; compare(2,0) 2+23=25 C2; read 1 -> 86,7,18ev. 2R before it.
compare(2,'zero) 25 C2 3ev; read+call err 2; read,'one,K(2,1)23 = 25 C2; 'empty 1; case 3 C2 (err body 29,4,5ev).
**W 788, C 56, events 153, value qout.2(⟨⟩)**

## H6 mul <3/1, 0/1>
main 13 (9ev); 2R+ST(3/1) 603+Z 26. ST(0/1): RS 146+72=218; GCD(0,1) 7+24+[REM(0,1) 3+24=27]=58,4,12; (1,0) 27,2,4; ST 44+218+85+24=371, C26, 81ev; 2R before, Z 26 after.
mulcore call 3 (3ev), body: 2R, call; rawmul; call normal 1; normal.
 mul(P3,P0): 2R; nmul call 3R; compare(3,0) 2+23; compare(0,0) 26; 'zero 1; case 3 C2 -> 60,6,13ev. Arguments two G5 10, call 1.
 nmul(1,1): two compares 26+26; read,'one,read,call 4; ladder(1,1,1); 'zero 1; get 3.
  ladder(1,1,1): K 26 C2; read n, 2R+24 C2, 2R+24 C2, call = 54,4,8ev; inner ladder(1,2,2) 2+23 C2, <'zero,n> 2R+5 C3 = 32,5,6ev; G5 5; K 26 C2; <add(G5,w) 5+1+24 C1, sub 2R+23 C1, tuple 5 C3> = 60,5,9ev -> 203,18,32ev.
  nmul = 263,22,44ev. Arguments two G5 10, call 1. rawmul tuple 5 C3. rawmul = 350,31,72ev.
 normal: 11 (7ev); size 4; Z 26; <n,'one> 7 C3 -> 48,5,17ev. mulcore body 402,36,93ev. final case 3 C2.
**W 1451, C 109, events 306, value qout.0(⟨zrow.0(0),1⟩)**

## H7 checkmul <2/2, 1/3, 1/3, 0, 0> (first operand unreduced, refused at once)
main: 2R; five gets 5+5+6+6+7=29 (15ev); call -> 32,0,18ev. read+call 2.
RS = 146+28+28+23 = 225. GCD(2,2) 7+23+151=181,12,26; (2,0) 27,2,4 -> 208,14,30. ST 44+225+208+K(2,1)23 = 500, C34, 95ev.
'zero 1; K(2,0)23 C2; answer 'zero 1.
**W 559, C 36, events 118, value 0**
