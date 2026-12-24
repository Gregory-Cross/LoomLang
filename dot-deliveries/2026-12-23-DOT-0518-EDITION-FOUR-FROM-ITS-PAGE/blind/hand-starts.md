# Hand-computed starts before comparison
All use d.p offered label x, literal y, root n, visits 1, entry and two reads paid [1,0] each. Grants below include these three work units. Selection d.n.1. Unless specified no interruption. Ordinary result and linked sample shown; event starts at W=grant W-3. Natural widths use bits(0)=1.
| ID | op(x,y) | a,b | R,p,T,gamma | grant | n requested | result or cut | sample debit; available |
|---|---|---|---|---|---|---|---|
| H01 | mul(2,3) | 2,2 | 4,4,32,16 | [59,3] | [56,3] | 6 | [56,3]; [0,0] |
| H02 | divmod(13,3) | 4,2 | 8,5,43,73 | [133,7] | [130,7] | ⟨4,1⟩ | [130,7]; [0,0] |
| H03 | shl(2,1) | 2,1 | 3,4,16,5 | [30,3] | [27,3] | 4 | [27,3]; [0,0] |
| H04 | shr(13,2) | 4,2 | 2,4,16,4 | [31,2] | [28,2] | 3 | [28,2]; [0,0] |
| H05 | and(13,6) | 4,3 | 3,5,20,4 | [37,3] | [34,3] | 4 | [34,3]; [0,0] |
| H06 | or(2,5) | 2,3 | 3,4,16,4 | [31,3] | [28,3] | 7 | [28,3]; [0,0] |
| H07 | xor(7,5) | 3,3 | 3,5,20,4 | [36,2] | [33,2] | 2 | [33,2]; [0,0] |
| H08 | mul(2,3) | 2,2 | 4,4,32,16 | [58,2] | [56,null] | work cut, S={3,4}, D={1,2}, deficits=[1,null] | [0,0]; [55,2] |
| H09 | mul(2,3) | 2,2 | 4,4,32,16 | [59,2] | [56,3] | construction cut, deficits=[0,1]; work hold [56,0] released | [0,0]; [56,2] |
| H10 | divmod(1,2) | 1,2 | 5,4,32,5 | [48,5] | [45,5] | ⟨0,1⟩ | [45,5]; [0,0] |
| H11 | divmod(7,0) | 3,1 | 3,4,0,1 | [11,3] | [8,3] | ⟨0,7⟩ | [8,3]; [0,0] |
| H12 | shl(1,9) | 1,4 | symbolic | [6,1] | [null,null] | certified work cut; S point 1 and interval 9..16, D point 0 and interval 8..15; deficits=[null,null] | [0,0]; [3,1] |

H02 and H10 assign formed 1,2,3 to quotient, remainder, tuple; H11 assigns only formed 1 to tuple, slots [canonical,natural-zero] and x. Normal nondivision assigns formed 1 to result. H12 threshold bits(3)+2=4, power=3. S bounds {power:3,plus:1,minus:0}, {power:4,plus:1,minus:1}; D bounds {power:3,plus:1,minus:1}, {power:4,plus:1,minus:2}. H04 size range operand2 1..0 amount; stage operand1 2..3 copy. H05 size operands1,2 each 2..2 column, stage each 0..2 column. H07 size each 2..1 column, stage each 0..1. H08 no digit ranges or hold. H09 size both 0..1. H10 Stage dividend 0..0 remainder-emission. H11 no digit ranges. Other ranges follow E4-b.
