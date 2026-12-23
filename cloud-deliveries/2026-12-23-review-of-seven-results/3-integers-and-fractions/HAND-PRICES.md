# Six prices by hand

Written before any of these calls was run. Only the tariffs of EDITION.md (E3-b) and the printed graph were used; the author's HAND-PRICES.md had not been read beyond its first general lines. Pairs are (work, construction). Every read of a local or a literal is (1,0), a call (1,0), entry (1,0).

Used rows, with p,q the widths, P=bits(2(p+q+2)):
- compare: p+q+4+4P, plus 2p if p=q; construction 2. So K(1,1)=24, K(2,1)=23, K(2,2)=28, K(3,1)=24, K(4,1)=25, K(3,3)=36 (P=5).
- compare with something that is not a natural: h+h+1, construction 0.
- add: p+q+4P+3(max+1); sub: 2p+q+4P+2(max+1); construction = width of the result.
- case: h+2, 2. Tuple of j fields: sum of h, +j+1; j+1. get inside: 2+bits(i), 0. length: 1+bits(j), bits(j).

Pieces:
- Refusal option.0(<>) or qout.k(<>): literal 1, case 3 = (4,2).
- Test "guard answer = 1": literal 1, K(1,1) = (25,2).
- Right envelope of 2: 1+(3,2)+1+(28,2)+call 1+literal 1+(25,2) = (60,6). Of 4: 1+(4,3)+1+(36,2)+1+1+(25,2) = (69,7).
- Guard of a signed row with payload x: read, call, read, call, read, literal, K(x,0), call, literal, then the test: 8+K(x,0)+25 = (33+K(x,0), 4). For x of width 1 or 3: (57,4); width 4: (58,4).
- Entry and reading the command: (2,0). Two gets and the call: 5+5+1 = (11,0).

## A. size(truth.1(<>)), a refusal
2; read and call 2; guard: read, call, literal of the last rule 3; test (25,2), refusal (4,2).
W = 2+2+3+25+4 = 36, C = 4.

## B. mul with one factor only, zcmd.5(<zrow.0(1)>), a refusal of the envelope
2; read 1; length of one field (2,1); literal 1; K(1,2) = (23,2); call 1; literal 1; test (25,2); refusal (4,2).
W = 2+1+2+1+23+1+1+25+4 = 60, C = 1+2+2+2 = 7.

## C. mul(-1, 5) = -5, that is zcmd.5(<zrow.1(0),zrow.0(5)>)
2; envelope (60,6); 11; guards (57,4) and (57,4); two case reads, two reads, call 5.
mulmix(5,0): test x against 0: 2+24 = (26,2). Arguments of nmul: read 1, add(0,1) = 2+(24,1), call 1 = (28,1).
nmul(5,1): three tests, each (26,2) = (78,6); reads, literal and call 4; ladder(1,1,5):
- K(1,1) with reads (26,2). Next level: read 1, add(1,1) = 2+(24,2), add(5,5) = 2+(38,4), call 1 = (68,6).
- ladder(1,2,10): 2+K(2,1) = (25,2), then <0,1>: 2+(5,3): together (32,5).
- get of the remainder 5; K(1,1) with reads (26,2); add(get,5): 5+1+(32,3) = (38,3); sub(1,1): 2+(23,1) = (25,1); pair <5,0>: (7,3).
- ladder total 26+68+32+5+26+38+25+7 = 227, C = 2+6+5+0+2+3+1+3 = 22.
get of the product: 1+3 = 4. nmul total (78+4+227+4, 6+22) = (313,28).
sub(5,1): literal 1 + (31,3) = (32,3). zrow.1(4): (5,2).
mulmix total (26+28+313+32+5, 2+1+28+3+2) = (404,36).
W = 2+60+11+57+57+5+404 = 596, C = 6+4+4+36 = 50.

## D. sum with a zero denominator, qcmd.3(<<zrow.0(1),0>,<zrow.0(1),1>>), refusal qout.1
2; envelope (60,6); 11.
q_rawstatus: length test 1+(3,2)+1+1+[2+(28,2)+1+1]+(25,2) = (63,6); two gets 10; numerator: 4+3+[2+(24,2)+1+1]+(25,2) = (60,4); denominator: 2+3+28+25 = (58,4); denominator against 0: (26,2) and literal 1. Total (218,16).
q_status: 2+(218,16)+(26,2)+1 = (247,18).
q_add: 2+(247,18)+(26,2)+ q_err: 2+(26,2)+(4,2) = (307,24).
W = 2+60+11+307 = 380, C = 6+24 = 30.

## E. mul(9,0) and mul(0,9)
2; (60,6); 11; guards (58,4)+(57,4); 5; then for 9·0: (2+25,2)+(26,2)+literal 1; zrow.0(0) (3,2).
mul(9,0): W = 2+60+11+58+57+5+54+3 = 250, C = 6+4+4+4+2 = 20.
mul(0,9): only one test, (26,2)+1. W = 2+60+11+57+58+5+27+3 = 223, C = 18.

## F. check(-1,0,0,-1) = 1 (division by zero convention)
2; envelope (69,7); gets 5+5+6+6 and call 1 = 23; four guards (228,16); four reads and call 5; three tests (26,2) = (78,6); literal 1.
W = 2+69+23+228+5+78+1 = 406, C = 7+16+6 = 29.
