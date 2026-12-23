# Fixed before inspection of test documents (page-only)
Source: compiler/m2/editions/E3/EDITION.md. Each row is an independently proposed single logical rule mutation, not a measured defect. Prediction: an exact-record comparator can detect each on its witness if reachable/admitted; whether the sealed 434 contains such witnesses is UNKNOWN. W=work,C=construction. F means fully funded. No memory faults.
| ID | Line | Wrong rule | Small discriminating situation |
|---|---|---|---|
| M01 | 29 | Add returns x-y truncated | F add(2,1), expected3 |
| M02 | 50 | Sub returns absolute difference | F sub(1,2), expected0 |
| M03 | 55 | compare equal returns less | compare(3,3), order.1 |
| M04 | 55 | compare different widths by reversed header order | compare(1,4), order.0 |
| M05 | 39 | get treats index as one-based | get(tuple(2,3),0), 2 |
| M06 | 40 | get clamps outside index to final position | get(tuple(2),1), none |
| M07 | 42 | length counts distinct content not positions | length(tuple(2,2)), 2 |
| M08 | 30 | wrong-kind Add returns zero | add(tuple(),0), none |
| M09 | 51 | wrong-kind Sub returns operand | sub(case,0), none |
| M10 | 38 | wrong-kind compare returns equal | compare(tuple(),0), none |
| M11 | 41 | wrong-kind get accepts natural subject | get(2,0), none |
| M12 | 43 | length of natural is width | length(3), none |
| M13 | 53 | tuple deduplicates slots | tuple(2,2), two positions |
| M14 | 33 | case payload replaced with empty | case truth.1(2) retains 2 |
| M15 | 44 | let reads initializer twice | let x=literal2 in x+x, one initializer |
| M16 | 31 | operands evaluated right to left | sub(literal2,literal1), records order left first |
| M17 | 19 | repeated primitive child evaluated only once | add(s,s), two paid read visits |
| M18 | 31 | later operand evaluated after stopped first | W enough for entry only, binary Add |
| M19 | 45 | literal read free | entry with literal return, two paid events |
| M20 | 46 | local read free | entry returns parameter, W=2 |
| M21 | 32 | call price depends on arity k | second definition with 2 params, call W=1 |
| M22 | 49 | ordinary call charges extra entry | one unary call returning parameter, single call commit |
| M23 | 52 | top entry free | grant W0, entry must cut |
| M24 | 29 | add construction reserved width rather than actual bits | 1+0, C=1 fits |
| M25 | 50 | sub construction uses operand width | 3-3, C=1 fits |
| M26 | 29 | Add work omits reservation 4p | add(1,1), requested W differs |
| M27 | 36 | unequal-width Compare charged as same-width | compare(1,4), no bit scan |
| M28 | 37 | same-width Compare early-difference reduces quoted cost | compare(2,3), exact row price unchanged |
| M29 | 53 | repeated tuple slot contribution counted once | tuple(3,3), W includes two widths |
| M30 | 55 | case contribution uses payload width | tuple(case payload7,case payload7), h=1 twice |
| M31 | 42 | empty length returns canonical zero name | length(empty) forms zero, C=1 |
| M32 | 67 | equal content formation reuses pooled name | add(1,1) with catalogue2, fresh formed |
| M33 | 67 | refused formation consumes next serial | refused form reports no newly formed name |
| M34 | 67 | get manufactures new formed name | get inside returns existing slot name |
| M35 | 65 | catalogue zero retains label | seeded zero input requires canonical-zero |
| M36 | 67 | first formed number 0 | any funded tuple formation starts at1 |
| M37 | 3 | recursive visit count resets per activation | recursion reaches same call site twice, visits differ |
| M38 | 146 | top entry event names activation1 | entry activation null |
| M39 | 150 | self jump reuses activation | self tail repetition gets fresh activation |
| M40 | 57 | pair deficit reports only W when both short | known-price tuple W0/C0 after prefix |
| M41 | 59 | arithmetic work cut guesses construction width | add(1,0), S={1,2}, unknown requested C |
| M42 | 59 | arithmetic sizes before work funding | same cut, no operand digit access |
| M43 | 59 | construction short retains work debit | add funded W, C too small, prefix only |
| M44 | 136 | emits Hold in place of FullHold | entry funded; exact fragments |
| M45 | 136 | work fail hides construction_affordable | both axes insufficient on form |
| M46 | 142 | before-quote scheduled stop emits Quote | entry before-quote, no request |
| M47 | 142 | hold scheduled stop publishes Stage | entry hold-stop, no Stage |
| M48 | 142 | commit scheduled stop cancels payment | entry commit-stop, payment retained |
| M49 | 130 | ordinary observer emits selected_debit | any ordinary projection |
| M50 | 144 | absent selection reports last debit | linked-exact selected dead site, zero debit |
| M51 | 130 | projection prints shared tuple once | tuple(shared,shared), repeated paths expanded |
| M52 | 47 | rule matching chooses last complete head | two all-variable heads; first body only |
| M53 | 48 | unmatched call refuses before entry | wholly unmatched call; call commits then failure |
| M54 | 35 | analysis evaluates else after matching branch | truth.1 branch and else, branch only |
| M55 | 19 | ruled bodies may read parameter directly | ruled body local parameter, document error |
| M56 | 116 | grant W=0 treated as missing | explicit W0/C0 entry work cut |
| M57 | 118 | duplicate builtin declaration counted once | option declared twice, three grounds |
| M58 | 120 | a3a permits dead analysis | unreachable written analysis, missing row |
| M59 | 122 | multiple grounds yield one report | missing W plus missing offered map, exit2 no records |
| M60 | 132 | funded result exits nonzero | trivial funded local return, projection last, exit0 |
