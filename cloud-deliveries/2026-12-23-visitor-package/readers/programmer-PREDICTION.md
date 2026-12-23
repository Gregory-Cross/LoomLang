Program gcd.json: greatest common divisor of a pair by repeated subtraction. Input <6,4>.
Answer: 2. Price: 185 work, 10 construction.

main: entry 1; get(p,0) = 1+1+(2+bits 0=1) = 5; get(p,1) = 1+1+(2+1) = 5; call 1.  Sum 12 / 0
gcd(6,4): reads 2; compare a=b=m=3, p=bits(16)=5: 3+3+4+20+6=36 / 2 -> greater;
  sub 6-4: reads 2; 2*3+3+2*4+4*5=37 / bits(2)=2; read b 1; call 1.              Sum 79 / 4
gcd(2,4): reads 2; compare a=2 b=3, p=bits(14)=4: 2+3+4+16=25 / 2 -> less;
  read a 1; sub 4-2: reads 2; 2*3+2+2*4+4*4=32 / 2; call 1.                      Sum 63 / 4
gcd(2,2): reads 2; compare a=b=m=2, p=bits(12)=4: 2+2+4+16+4=28 / 2 -> equal; read a 1. Sum 31 / 2
Total 12+79+63+31 = 185 / 0+4+4+2 = 10

Shelf 07-exact-difference with data [9,4]: ending "Result: 5" (not a failure, since 9 > 4).
Shelf 07 with data [4,9]: "No rule fits:", definition minus, arguments order.0, 4, 9.
