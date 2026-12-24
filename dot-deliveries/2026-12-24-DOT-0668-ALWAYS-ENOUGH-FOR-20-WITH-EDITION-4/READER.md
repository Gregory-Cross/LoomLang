# Independent arithmetic-only review • 0668

Read only delivery/FORMULA20.md (SHA256 df88052c6e1145df7a304841526bb797cf5510f1232d461d4fff0ef50e3d363c) and delivery/BODY20.json (SHA256 83f6bf77373e8672b960f54205e24ce4e4c3cc8383bdf0ae4302bc6b9d547a13). Did not read FORMULA20-EVAL.json, source, tests or author outcomes. Hand arithmetic below was independently cross-checked using exact Python integer sums from the allowed body table alone.

## Arithmetic for n=42,s=t=5

Assuming B=43 as specified (all supplied row widths ≤43; ordinary graph rows <2^42 satisfy it):

    D=bits(42)=6, c=bits(4×43+4)=bits(176)=8, R=2^6=64
    bits(2(R+2))=bits(132)=8
    bits(2(B+2))=bits(90)=7

Derived tariff pairs:

| op | W | C |
|---|---:|---:|
| read/call/entry | 1 | 0 |
| add/sub | 250 | 44 |
| compare | 208 | 2 |
| and/or/xor | 205 | 43 |
| shl | 173 | 43 |
| shr | 169 | 43 |
| get | 87 | 0 |
| length | 44 | 43 |
| case | 45 | 2 |

In particular shl W=1+12+128+32=173; shr W=129+12+28=169. The source-specific shift amount bound is needed for these rows, not merely width of the result.

    choose(43,5)=962598
    N(42,5)=1925195
    combined search nodes=3850390

Body dot products and scaling:

| Body | W/C per body | multiplicity | scaled W/C |
|---|---:|---:|---:|
| entry | 1/0 | 1 | 1/0 |
| main | 3934/245 | 1 | 3934/245 |
| validRows | 2467/187 | 43 | 106081/8041 |
| sym | 2036/224 | 1806 | 3677016/404544 |
| search | 5839/592 | 3850390 | 22482427210/2279430880 |

For the largest multiplication, 3850390×5839 = 3850390×(5800+39) = 22332262000+150165210 = 22482427210; 3850390×592=2310234000−30803120=2279430880.

Summing gives the candidate **W=22,486,214,242; C=2,279,843,710**.

## Scope and verdict

PASS arithmetic only, conditional on actual Price.lean rows being bounded by the stated Q and the body vectors and iteration limits applying to each actual reached operation. I did not read the price source, so cannot independently verify the tariff inequalities. In particular for left shifts it is crucial that the left source operand is one and the index ≤n, because result width alone does not bound the reserve. For actual malformed/invalid graph evidence with a raw row wider than 43, this numeric B=43 result need not apply; the general formula includes raw row widths. The count factorization and width/termination hypotheses must still be connected to the exact reference source. Body branch maxima and full search trees are conservative envelopes, not a measured bill or claim every operation is attained. The numeric pair is not minimum, physical memory/time, installed or registered allowance. No source/run verification performed.
