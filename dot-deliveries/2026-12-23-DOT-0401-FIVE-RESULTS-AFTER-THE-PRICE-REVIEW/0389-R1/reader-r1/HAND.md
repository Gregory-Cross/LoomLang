# Independent hand tariff calculation (no price code execution)
Read frozen prices_r1.py formulas only; chose three separating width pairs other than the authors' 1024:1 example: AND(8,3), XOR(4,4), SHR(16,6). Record tuples (alpha,R,T,gamma) and totals:
|pair|old|simple|tight|reviewer preserving old lanes|
|---|---|---|---|---|
|AND(8,3)|(11,3,20,18)=52|(6,3,16,8)=33|(6,3,12,4)=25|(11,3,20,4)=38|
|XOR(4,4)|(8,4,20,10)=42|(8,4,16,10)=38|(8,3,12,5)=28|(8,4,20,5)=37|
|SHR(16,6)|(22,1,24,1)=48|(0,1,24,1)=26|(0,1,0,1)=2|(22,1,24,1)=48|

AND t=3, old p=bits26=5, simple p=bits10=4, tight p=bits4=3. XOR equal positive widths4 means top bits cancel, R=3 for tight (canonical zero width1 accounted); old p=bits20=5, simple p=bits12=4, tight p=bits5=3. SHR b=6>bits16=5, so any shift value of width6 is >=32, result0 without a digit scan; p=bits36=6 for old/simple, tight p=0 means no scratch by explicitly changed reservation convention. Reviewer keeps old full widths/reserve/scratch and uses grouped Boolean result columns+one only, not shifts. Reviewer is conservative relative to named grouped step schedule, not a measured hardware bound. No proof of actual E3/E4 implementation; hand arithmetic only. 
