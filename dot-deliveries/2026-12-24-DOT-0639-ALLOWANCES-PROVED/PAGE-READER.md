# Independent page-only allowance exercise (0639)
Read only delivery/READER-PAGE.md, SHA-256 3e232b7306717f36bdd578822b8c06162dd2a63c7f924d375e4bc005478f68ff. The following arithmetic uses exactly the printed coefficients, with separate axes. No author proof, source, input documents or evaluator consulted; no evaluator or model execution.

## 09: one edge cost 1, n=2
Take m=p=1, M=2 including vertex-count value 2 (the page's advertised result is consistent with that value). D=bits(max(6,3,2,2,4×2))=4, b=bits20=5.
- Count vector U,G,L,X,A,S,K,T = (1338,105,15,104,29,30,1,2).
- Work terms (1338,1050,75,4160,1247,1260,6,32) sum to 9168.
- Construction (0,0,60,208,116,120,2,8) sums to 514.
- Proposed grant **(9168,514)**. The one-edge finite shortest walk is cost 1 if s,t are its endpoints and the data supplies a valid finite shortest-walk certificate. The exact shape/meaning of S,T,P and encoding of signed values is not given here. If M were measured over a different representation, recompute D before using the result.

## 11: planar triangle, n=m=3, h=2, R=F=6, z=1, M=6
D=bits(8×6+8)=bits56=6; b=bits28=5.
- Multiplicities: (1,n,m,h,R,F,z,zn,zm,zh)=(1,3,3,2,6,6,1,3,3,2).
- Count vector (4079,401,62,311,121,0,1,0).
- W terms (4079,5614,434,14928,6413,0,8,0) sum to 31476.
- C terms (0,0,372,622,726,0,2,0) sum to 1722.
- Proposed grant **(31476,1722)**. A triangle with two oppositely oriented face traversals and a spanning rooted tree is mathematically planar; the page does not give exact dart/rotation/forest row columns and raw encoding.

## 13: plain binary code, n=3,m=1,d=3
P=2^1−1=1; vt=3+1+6=10; B=bits(max(6,3,1,2,3))=3; p=bits16=5.
Multipliers in printed row order are (1,1,2,4,14,1,4,6,1,2,4,2,2,1,4,6,54). The final eq/le/lt multiplier is 9+1+4+1+3+3+3+6+2+1+2+4+10+2+3=54.
- Count sum U,X,A,G,L,K = (1239,94,58,70,15,3).
- Work terms (1239,3384,2204,350,60,9) plus entry1 => 7247.
- Construction (0,188,174,0,45,6) => 413.
- Proposed grant **(7247,413)**. Single binary generator 111 has generated codewords 000 and 111, so the only nonzero generated word has weight 3 and the claimed distance is 3. The supplied coefficient1 is its witness. The page supplies the shape but not the concrete lower-table/tuple encoding or output tag.

## 20: bounded packed colouring of the triangle
n=k=3; A=B=3; r=3; l=bits5=3; p=bits16=5. Use the published row bitsets (6,5,3), colours (0,1,2) and clique (0,1,2). The proper colouring and joined set show the exact chromatic number is 3, so this is in the narrower correct-canonical domain if encoded as stated.

| Row | Count | W unit | C unit | W contribution | C contribution |
|---|---:|---:|---:|---:|---:|
| unit | 853 | 1 | 0 | 853 | 0 |
| get | 47 | 5 | 0 | 235 | 0 |
| length | 4 | 4 | 3 | 16 | 12 |
| compare | 163 | 36 | 2 | 5868 | 326 |
| row compare | 3 | 36 | 2 | 108 | 6 |
| subtract | 27 | 37 | 3 | 999 | 81 |
| shift-right | 18 | 31 | 3 | 558 | 54 |
| AND | 15 | 23 | 1 | 345 | 15 |
| TOTAL | | | | 8982 | 494 |

Proposed grant **(8982,494)**. In particular, bits(2(r+2))=bits10=4, and bits(2(r+3))=bits12=4. No extra entry unit added here, because the printed 20 formula specifies just summing its rows; 13 separately explicitly adds one. The page doesn't say whether unit rows here include entry, which the underlying full source accounting must establish.

## Trust, schema and proof standing
I would offer exactly those four proposed numerical pairs for these mathematical inputs under the assumed input fields, explicitly labelled draft upper bounds, not measured exact prices or proved sufficient commands. A correct certificate's mathematical meaning can be checked as above but doesn't verify that the resolved input schema, admission and actual reference program accept it. For 09/11, verify exact M of the bound encoded certificate before replay. In 20, distinguish the narrower proper canonical certificate guarantee from the wider bounded-shaped invalid-certificate domain expressly open. The count vector is not a measured event sequence. A grant one below such a bound need not refuse if the bound is loose. Neither failure to finish under a proposed allowance nor physical machine failure is a mathematical no. The exact final source-to-quote/count-width argument and universal Runs sufficiency join must cover all input forms of the claimed domain, plus entry and the actual ordered branches. This has not been proven to me by the page.

Disposition: arithmetic reproducible from frozen text (the two included example totals reproduced; the other two calculated); source proof, raw schema replay, command integration, measured spend, and host constraints NOT RUN.
