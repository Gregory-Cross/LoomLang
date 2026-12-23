# Ten small invoices, calculated from the corrected E4-b table (illustrations; not used to choose cover)
Three preceding commits each charge (1,0): entry, left, right. For each row the grant (W+3,C) commits exactly, except high-priced Boolean if only low grant is used. Binary width is at least one.
| operation and operands | a,b | R,p,T,gamma | primitive W,C | result and names |
|---|---|---|---|---|
| mul(2,3) | 2,2 | 4,4,32,16 | 56,3 | 6, formed1 |
| divmod(7,2) | 3,2 | 7,4,35,53 | 100,6 | 3,1; formed1,2,3 |
| divmod(5,0) | 3,1 | 3,4,0,1 | 8,3 | 0,5; canonical zero, input x, tuple formed1 |
| divmod(1,4) | 1,3 | 5,4,32,10 | 51,5 | 0,1; formed1,2,3 |
| shl(3,0) | 2,1 | 3,4,16,5 | 27,2 | 3, formed1 |
| shr(7,1) | 3,1 | 3,4,16,4 | 27,2 | 3, formed1 |
| shr(7,8) | 3,4 | 1,4,16,1 | 25,1 | 0, formed1, no SizePass |
| and(7,2) | 3,2 | 2,4,16,3 or 8 | 26 or 31,2 | 2, formed1 |
| or(8,1) | 4,1 | 4,4,16,5 or 10 | 30 or 35,4 | 9, formed1 |
| xor(7,7) | 3,3 | 3,5,20,4 or 8 | 33 or 37,1 | 0, formed1 |
At W+2 and the same C, work fails before a WorkHold or PairHold. For sized rows no numerical payload is read; D is the width-derived image, not the actual result's deficit. At W+3,C−1 a sized row reaches WorkHold and SizePass, then ConstructionCheck and Release; the paired positive short division or zero division instead refuses PairCheck. No new formed names in either cut. At an ample grant the public ordinary result is the shown natural/pair; linked exact gives the row debit and available (0,0). These are hand derivations of values, invoices, checks, names and selected balance only, not independently transcribed full canonical wire bytes. The executable model produces full bytes separately.
