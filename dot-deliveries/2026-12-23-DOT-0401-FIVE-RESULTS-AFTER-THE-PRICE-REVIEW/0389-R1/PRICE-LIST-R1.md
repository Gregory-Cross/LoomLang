# Four lists and short division option
a,b≥1 widths, m=max(a,b), t=min(a,b) for AND else m, bits(n)=max(1,n.bit_length). W=alpha+R+T+gamma; T=4p bitwise. C exact result width c, not reserve R. 
| row | reviewer alpha | R | p | gamma |
|---|---:|---:|---:|---:|
| AND | a+b | min(a,b) | bits(2(a+b+2)) | R+1 |
| OR,XOR | a+b | m | bits(2(a+b+2)) | R+1 |
| SHL | a+b | a+2^b−1 | bits(2(R+2)) | b+1+R |
| SHR near b≤bits(a) | a+b | max(1,a−L), L=0 if b1 else2^(b−1) | bits(2(a+2)) | b+R |
| SHR far b>bits(a) | a+b | 1 | bits(2(a+2)) | 1 |
Draft old identical except Boolean gamma2(m+1); tight/simple historical formulas in prices.py/SCHEDULES.md, reexecuted with prices_r1.py.
Proof Boolean: lower-aligned result fits R; size scan from R−1 to first1 or canonical zero and emission upward sum (R−c+1)+c=R+1. AND reads ≤t distinct digits each, repeated boundary twice; OR/XOR distinct ≤a+b. p large enough cursor/width R≤a+b. SHL b amount reads, optional zero test, emits c≤a+2^b−1. Reviewer unconditionally reserves zero test; p for R allows amount/cursors. Certified huge-work route refuses before computing2^b; no actual quote code change. SHR near y≥L yields c≤R; b amount reads plus R emissions, y<2^b≤2a, p=bits(2(a+2)) fits. Far y≥2^(b−1)>a, zero without scan, one emission, full alpha/T reserve intentionally unused. Natural row W≥a+b+1 as reviewer desired. No claim every physical host action.
Short division positive y when a<b: x<2^a≤2^(b−1)≤y, natural q0 remainder x. R=a+4 covers numerator copy plus fixed admin. No size pass, gamma=R instead2R; alpha=a+b,T=8p,p=bits(2(a+b+2)), W=a+b+R+8p+R, C=3+bits(q)+bits(r) unchanged. Difference exactly a+4. Other division/product rows unchanged by this option. Existing peer long division schedule relied upon, not new physical proof.
Actual check_r1 enumerated every digit schedule on widths1–8, shl amount≤7, short division width≤8. Results/counts independently checked, safety conditioned on specified grouped schedule. 
