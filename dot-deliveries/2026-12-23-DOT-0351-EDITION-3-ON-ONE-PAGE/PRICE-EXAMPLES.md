# All 18 priced rows, evaluated
Each row lists the frozen formula example, actual selected (W,C), cumulative paid and terminal result. All checked under linked-exact.
| Row | Example arithmetic | Selected delta | Total paid | Result |
|---|---|---|---|---|
| add.natural | 0+0: a=b=1,m=1,p=4 -> 1+1+2+16+4=24; result width 1 | [24, 1] | [27, 1] | 0 |
| sub.natural | 4−3: a=3,b=2,m=3,p=4 -> 3+2+3+16+8=32; width 1 | [32, 1] | [35, 1] | 1 |
| compare.different-width | 1,2: a=1,b=2,p=4 -> 1+2+3+16+1=23; construction 2 | [23, 2] | [26, 2] | order.0(⟨⟩) |
| compare.same-width | 2,2: a=b=m=2,p=4 -> 2+2+3+16+1+4=28; construction 2 | [28, 2] | [31, 2] | order.1(⟨⟩) |
| add.wrong-kind | a.1(7),a.1(7): h=1 each -> 1+1+1=3 | [3, 0] | [6, 0] | option.0(⟨⟩) |
| sub.wrong-kind | same two cases: 1+1+1=3 | [3, 0] | [6, 0] | option.0(⟨⟩) |
| compare.wrong-kind | same two cases: 1+1+1=3 | [3, 0] | [6, 0] | option.0(⟨⟩) |
| case.form | payload 7 width 3 -> 3+2=5, 2 for tag + one slot | [5, 2] | [7, 2] | a.1(7) |
| tuple.form | fields a.1(7),a.1(7),7: s=1+1+3=5,j=3 -> 9,4 | [9, 4] | [13, 4] | ⟨a.1(7),a.1(7),7⟩ |
| length.tuple | j=0, bits=1 -> 2,1 | [2, 1] | [4, 1] | 0 |
| length.wrong-kind | case h=1 -> 2,0 | [2, 0] | [4, 0] | option.0(⟨⟩) |
| get.inside | two-slot tuple, index1 bits=1 -> 3,0 | [3, 0] | [6, 0] | a.1(7) |
| get.outside | two-slot tuple, index7 width3 -> 1+3+1=5,0 | [5, 0] | [8, 0] | option.0(⟨⟩) |
| get.wrong-kind | tuple and case index h=1 each -> 3,0 | [3, 0] | [6, 0] | option.0(⟨⟩) |
| call.ordinary | one returned bare none, one written call -> 1,0 | [1, 0] | [4, 0] | option.0(⟨⟩) |
| local.read | Entry 1/0 + single read 1/0; selected event 1/0 | [1, 0] | [2, 0] | 0 |
| literal.read | Entry 1/0 + single read 1/0; selected event 1/0 | [1, 0] | [2, 0] | 0 |
| top.entry | Entry 1/0 + single read 1/0; selected event 1/0 | [1, 0] | [2, 0] | 0 |

Independent reader program and controls:
| Start | Actual exit/end | Debit / total | Actual result |
|---|---|---|---|
| A1-invalid | 2/document-error | None / [0, 0] | None |
| A1-invalid-C | 2/document-error | None / [0, 0] | None |
| A1-fixed | 0/return | [7, 3] / [10, 3] | ⟨2,2⟩ |
| A1-fixed-C | 0/construction | [0, 0] / [3, 0] | None |
| A2 | 0/return | [29, 3] / [32, 3] | 6 |
| A3 | 0/return | [28, 2] / [31, 2] | order.1(⟨⟩) |
| B1 | 0/return | [28, 2] / [31, 2] | order.0(⟨⟩) |
| B2 | 0/return | [5, 2] / [8, 2] | 5 |
| B3 | 0/return | [1, 0] / [4, 0] | 7 |
| SourceReview | 0/return | [3, 2] / [13, 5] | 2 |
