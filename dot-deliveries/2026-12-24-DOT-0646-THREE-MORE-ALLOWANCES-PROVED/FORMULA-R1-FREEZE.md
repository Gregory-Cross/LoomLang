PROPOSED R1 compositional size-only allowance (unchanged 0637 width B = bits(max(6,n,m,2^m,d))). Each checker component uses its full local source-site envelope plus its calls' budgets. Some terminal phases reserve a callback that is not reached; therefore this is a new conservative formula rather than grandfathered 0637 numbers. Frozen exact bill before calculating ratios:
grant = (1,0) + mainBill; mainBill = 104u+6g+5l+2(3,2)+16e+matrixBill(B,m,n)+wordProofBill(B,m,n)+plainBill(B,n,m).
u=(1,0), q=(4B+4+4bits(4B+4),2), a=(5B+3+4bits(4B+4),B), g=(B+2,0), l=(B+1,B), e=5u+q, xor=5u+e.
vecScanOwn=14u+q+a+g; vecScan(r)=(r+1)vecScanOwn+r e; vec(n)=8u+l+e+vecScan(n).
matrixScanOwn=15u+q+a+g; matrix(m,n)=9u+l+e+(m+1)matrixScanOwn+m vec(n).
col(r)=(r+1)(21u+q+a+3g+e+xor).
word(m,r)=(r+1)(26u+q+2a+g+e+col(m)).
wordProof(m,n)=24u+2g+l+e+vec(m)+vec(n)+word(m,n).
phaseWord=23u+q+2a+3g+e+xor; pair(n)=24u+l+4e+(n+1)phaseWord.
loopSeg(n)=23u+q+2a+2g+pair(n); blocksUnit=26u+q+2a+g+l+e.
blocks(m,j)=(m-j+1)blocksUnit+(2^m-2^j+(m-j))loopSeg(n).
pow=(m+1)(10u+q+2a); weight=(n+1)(12u+q+2a+g).
plain(n,m)=32u+2g+l+(3,2)+2e+pow+vec(n)+weight+blocks(m,0).
Freeze + compare first five previously seen exact prices, and subsequently generated right-shaped wrong evidence under exact E3 graph. Predict sufficient on all and usually looser than 0637. Do not promote formula until kernel main and whole join pass. Inputs other than exact rectangular binary plain question/word/witness/table not admitted to this formula. No installed/native or E4 new XOR claim. Host shape guard is an external input-domain check, unmetered, does not test mathematical certificate correctness.
