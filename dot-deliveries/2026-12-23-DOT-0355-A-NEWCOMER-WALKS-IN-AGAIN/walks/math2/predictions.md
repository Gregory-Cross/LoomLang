# Predictions (before execution)
- B2/T03 helper ordinary: returns natural 5 (public actions and later readable state empty); direct linked-exact: same return, total 2/0, selected debit 1/0, availability 0/0.
- Changed B2: pool v0 = 7, start T03-changed, label admission_map i1=nat:7. Same prices and availability; return 7.
- Own E3: x=3 (input), y=2 (literal), addition, result 5. Both operands width 2, m=2, p=bits(2*(2+2+2))=bits(12)=4. Add quote W=2+2+3+16+6=29, C=bits(5)=3. Entry then local then literal each 1/0; add total 32/3. Selected add commit debit 29/3; immediately available 0/0; terminal return 5, cumulative spent 32/3.
- Refusal E3: change only construction grant to 2 and fixture identifier. Entry/local/literal spent 3/0; at add, enough 29 work but construction quote 3 exceeds available 2 by 1. No add charge; selected event never commits, debit 0/0, availability 29/2; cumulative spent 3/0, terminal construction stop.
