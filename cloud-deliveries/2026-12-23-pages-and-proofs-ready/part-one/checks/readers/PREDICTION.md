# Predictions (by hand, before any run)

## larger.json, x = 7: result 10, 35 work, 2 construction
- enter main 1/0; read x 1/0; read ten 1/0
- compare 7 with 10: a=3, b=4, m=4, p=bits(2*(3+4+2))=bits(18)=5; 3+4+4+20 = 31, bit lengths differ so no 2m: 31/2
- order.0 -> branch "ten": read literal 1/0; case_of 0/0
- work 1+1+1+31+1 = 35; construction 2

## pair.json, x = 11: result ⟨3,2⟩, 337 work, 25 construction
divide(n,q): if n < 3 then ⟨q,n⟩ else divide(n-3, q+1); states (11,0) (8,1) (5,2) (2,3)
- enter 1, read x 1, read zero 1, call 1: 4/0
- four compares with 3, two reads each: reads 8/0; 11: 4+2+4+20=30; 8: 30; 5: 3+2+4+16=25; 2: 2+2+4+16+4=28; sum 113/8
- three steps: four reads and a call each: 15/0
- sub: 11-3: 8+2+10+20=40/4; 8-3: 40/3; 5-3: 6+2+8+16=32/2; sum 112/9
- add: 0+1: 2+6+16=24/1; 1+1: 24/2; 2+1: 3+9+16=28/2; sum 76/5
- end: two reads 2/0; tuple s=2+2, j=2: 7/3; sum 9/3
- work 4+8+113+15+112+76+9 = 337; construction 8+9+5+3 = 25
