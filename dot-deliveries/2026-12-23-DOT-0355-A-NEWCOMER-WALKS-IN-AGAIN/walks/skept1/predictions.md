Before running any custom starts:
* SheetLocal: entry 1/0, local 1/0. Result 0, exact selection n0 debit 1/0, available 0/0.
* ChangedSheet differs from SheetLocal in input 0 -> 5, and start label. Result 5, exact selected 1/0, available 0/0.
* OwnAdd uses the same Sheet frame with 2 as input and literal 3; addition has bit sizes a=b=2,m=2,p=bits(12)=4. Entry+local+literal costs 3/0, addition 4+3+16+6=29 work, 3 construction cells, total 32/3. Expect result 5 and selected debit 29/3 with 8/2 left at grant 40/5, no other observation.
* OwnRefusal identical with construction 2. Enough work for measuring exact result width 3, insufficient construction by 1; addition debit zero, prefix availability 37/2, construction stop. This is not malformed JSON or a process crash.
