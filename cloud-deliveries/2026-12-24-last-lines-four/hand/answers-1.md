# Answers, starts 1 (by hand from the page)

Exits and line counts are the same for both observers. Refused: exit 2, 0 lines, nothing else found wrong.

| # | start | exit | end | paid | left | requested / deficits (last event) | lines | section |
|---|---|---|---|---|---|---|---|---|
| 1 | refuses-a-parameter-in-a-rule | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Trees) |
| 2 | refuses-an-empty-variable | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Names) |
| 3 | refuses-a-byte-order-mark | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Text) |
| 4 | 64-open-and-a-hold-at-one-more | 0 | interruption: cause timer, at f.c visit 63 (activation 64), HostStop at hold | [128, 0] | [999999872, 1000000000] | [1, 0] / [0, 0] | 130 | E4-e · Interruptions (row hold); also E4-e Limits of a build ('A stop ordered by the schedule ... is judged as the ordered stop') and E3-g frames |
| 5 | example-1-shifted-left-by-9 | 0 | work: axis work at d.r, WorkCheck, certified (2^3 > 3) | [3, 0] | [3, 1] | [null, null] / [null, null] | 5 | E4-b · The certified stop of shl |
| 6 | row-compare-wrong-kind-paid | 0 | result: option.0(⟨⟩), name ["builtin","none"] | [8, 0] | [0, 0] | [5, 0] / [0, 0] | 5 | E3-b · Charges and timing (table, compare.wrong-kind) |
| 7 | refuses-a-program-as-text | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Members) |
| 8 | row-compare-different-width-hold | 0 | interruption: cause why, at d.r visit 1, HostStop at hold | [3, 0] | [25, 2] | [25, 2] / [0, 0] | 5 | E4-e · Interruptions (row hold) |
| 9 | row-length-wrong-kind-commit | 0 | interruption: cause why, at d.r visit 1, HostStop after commit | [6, 0] | [0, 0] | [4, 0] / [0, 0] | 4 | E4-e · Interruptions (row commit) |
| 10 | refuses-a-grant-in-quotes | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Values of these members) |
| 11 | refuses-an-empty-definition-name | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Names) |
| 12 | refuses-admission-mode | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Members) |
| 13 | refuses-a-number-in-quotes | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Values of these members) |
| 14 | equal-value-formed-twice | 0 | result: ⟨9,9,order.1(⟨⟩)⟩, name ["formed",6] | [286, 22] | [0, 0] | [13, 4] / [0, 0] | 16 | E4-c · Names / 'There is no look-up of equal contents' |
| 15 | row-add-natural-before | 0 | interruption: cause why, at d.r visit 1, HostStop before-quote | [3, 0] | [999999997, 1000000000] | null / null | 5 | E4-e · Interruptions (row before-quote) |
| 16 | refuses-a-site-as-parameter | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Names) |
| 17 | reads-declarations-as-object | 0 | result: 5, name "x" | [2, 0] | [999999998, 1000000000] | [1, 0] / [0, 0] | 3 | E4-a · What the reader takes (Values of these members) |
| 18 | refuses-no-admissions | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Members) |
| 19 | screen-under-a-tuple-of-a-rule | 2 | refused | – | – | – | 0 | E4-d · Pre-entry decision (the screen of B14) |
| 20 | refuses-more-in-program | 2 | refused | – | – | – | 0 | E4-a · What the reader takes (Members) |

## Working

1. **refuses-a-parameter-in-a-rule**: 'a parameter in the tree under the root'; E3-a 'Hide parameters in ruled bodies.' Site f.a reads f.q in a rule's body, so it names no binder in scope.
2. **refuses-an-empty-variable**: 'The name of ... a pattern variable isn't empty'. Pattern ["var",""]; the local f.r0. would otherwise resolve.
3. **refuses-a-byte-order-mark**: 'in strict UTF-8, without a byte order mark'. File begins EF BB BF; the rest is a sound start.
4. **64-open-and-a-hold-at-one-more**: 3+2*62+1=128 paid, event 129 stops; no let-extension line, since no initializer returns. Events: entry [1,0]; d.q local [1,0]; d.r call [1,0]; 62 times (f.a local [1,0], f.c call [1,0]); f.a visit 63 [1,0]; f.c visit 63 quoted [1,0], held, released.
5. **example-1-shifted-left-by-9**: At the shift W=3, a=1, b=4 >= bits(3)+2=4. S=1+8..1+15, D={minus1,plus1,power3}..{minus2,plus1,power4}, short, both deficits null. Events: entry [1,0]; d.a local [1,0]; d.b literal [1,0]; d.r shl.natural refused, no written price.
6. **row-compare-wrong-kind-paid**: h(5)+h(tuple)+1=3+1+1=5; 3+5=8=W; c=0 with C=0. Nothing formed. Events: entry [1,0]; d.a local [1,0]; d.t literal [1,0]; d.r compare.wrong-kind [5,0].
7. **refuses-a-program-as-text**: 'The program has exactly `entry` and `definitions`'; E3-a 'So is a value of another form or kind'.
8. **row-compare-different-width-hold**: a=3,b=2,p=bits(14)=4: 3+2+3+16+1=25, c=2; exactly funded, so FullHold is reached. Events: entry [1,0]; d.a local [1,0]; d.b literal [1,0]; d.r compare.different-width quoted [25,2], held, released.
9. **row-length-wrong-kind-commit**: h(5)+1=4; 2+4=6=W. Paid, then stopped; projection has stop, no result. Events: entry [1,0]; d.a local [1,0]; d.r length.wrong-kind [4,0], commit and stop.
10. **refuses-a-grant-in-quotes**: '`W` and `C` are numbers'. W is the string "5"; it is present, so not the ground missing-required-grant.
11. **refuses-an-empty-definition-name**: 'The name of a definition ... isn't empty'. Definition "" is otherwise sound.
12. **refuses-admission-mode**: 'Any other member ... is a document error'; E3-a 'Reject admission_mode', 'All the rest stays rejected'.
13. **refuses-a-number-in-quotes**: '`pool` maps each label to a value: a number in decimal, ...'. y is the string "6"; it is unused, but the rule holds for every label.
14. **equal-value-formed-twice**: mul 2+2+4+36+12=56; compare 8+3+20+1+8=40; tuple (4+4+1)+3+1=13. W 1+4*58+40+13=286, C 16+2+4=22. m,n,m2,n2,c,r are formed 1..6; slots formed 1,2,5. Events: entry [1,0]; a,a [1,0] each, m mul [56,4]; a2,a2, n mul [56,4]; a3,a3, m2 mul [56,4]; a4,a4, n2 mul [56,4]; c compare.same-width [40,2]; r tuple [13,4].
15. **row-add-natural-before**: Operands obtained, fragments [], requested and deficits null. Events: entry [1,0]; d.a local [1,0]; d.b literal [1,0]; d.r add stopped, no quote.
16. **refuses-a-site-as-parameter**: 'The parameters of one definition differ from each other and from the names of its sites'. f has parameter a and site a.
17. **reads-declarations-as-object**: '`declarations` is an object from choice name to count, or a list of pairs'. choices shows a:1 besides the built-ins. Events: entry [1,0]; d.r local [1,0].
18. **refuses-no-admissions**: 'The top object has exactly ... `admissions` ...', 'any that is missing is a document error'. No ground unadmitted-handle: that needs the member.
19. **screen-under-a-tuple-of-a-rule**: 'if at a live site the operand is an analysis ... the start gets exit 2 and no line'. f reached from d.r, rule 0 live, f.m mul has operand f.c = case_of. Document and grounds are clean (option resolves, else is there).
20. **refuses-more-in-program**: 'The program has exactly `entry` and `definitions`'. The member note is more.

## Ambiguities

None changes an answer. #4: the table of E3-c/E4-e gives no limit on frames for the reference (E3-g), so the frame bound of 64 plays no part; only a compiled run could stop earlier. The section of #4, #6 and #14 is a choice among several that fit.
