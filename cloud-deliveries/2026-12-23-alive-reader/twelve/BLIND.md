# Twelve programs, worked by hand from the page

Each step is `event: values+calls+g = sum`. `→ v+c` is what is still alive (values+calls) once the event is committed and things have ended ("ret" = after the return). Events with g = 0 (reads, gets, jumps, wrong kinds, matches) have no LiveCheck and appear only as `→` notes. After the entry returns, calls is 0.

| No | Steps | largest_alive | End |
|---|---|---:|---|
| 1 | entry 0+0+1=1; call f(3) 0+1+2=3; 3+1=4: 0+3+3=6, ret → 3+1; call inner f(3) 3+1+3=7; 3+1=4: 3+4+3=10, ret → 6+1; call outer f(4) 6+1+3=10; 4+1=5: 6+4+3=13, ret → 6+1; 4+5=9: 6+1+4=11 → 4+1 | 13 | result 9 |
| 2 | entry 0+0+1=1; call p 0+1+2=3; ⟨5,5⟩ 0+3+3=6, ret → 3+1; call p (let) 3+1+3=7; ⟨5,5⟩ 3+4+3=10, ret → 6+1; call q(t) 6+1+4=11; len=2: 6+5+2=13, ret and let ends → 5+1; call p 5+1+4=10; ⟨5,5⟩ 5+5+3=13, ret → 8+1; call q 8+1+4=13; len=2: 8+5+2=15, ret → 7+1; ⟨..,2,2⟩ 7+1+4=12 → 11+1 | 15 | result ⟨⟨5,5⟩,2,2⟩ |
| 3 | entry 0+0+1=1; call sw 0+1+2=3; ⟨9,6⟩ 0+3+3=6, ret → 3+1; call k 3+1+3=7; cmp(6,9)=order.0: 3+4+2=9, choice → 3+4, ret 0 → 3+1; get [0], no check → 0+1 | 9 | result 9 |
| 4 | entry 0+0+1=1; **S run 1:** call f 0+1+2=3; 0+1=1: 0+3+1=4, ret → 1+1; call f 1+1+3=5; =1: 1+4+1=6, ret → 2+1; 1+1=2: 2+1+2=5 → 2+1; **S run 2:** call f 2+1+3=6; =1: 2+4+1=7, ret → 3+1; call f 3+1+4=8; =1: 3+5+1=9, ret → 4+1; 1+1=2: 4+1+2=7 → 4+1; 2+2=4: 4+1+3=8 → 3+1 | 9 | result 4 |
| 5 | entry 0+0+1=1; 4+1=5: 0+1+3=4 → 3+1; call wrap 3+1+3=7; ⟨4,4⟩ 3+4+3=10 → 6+4; opt.1 6+4+2=12, ret → 8+1; choice → 6+1; call g(b) 6+1+4=11; len=2: 6+5+2=13, ret → 8+1; ⟨2,b⟩ 8+1+3=12 → 11+1; outer tuple 11+1+3=15 → 14+1 | 15 | result ⟨5,⟨2,⟨4,4⟩⟩⟩ |
| 6 | entry 0+0+1=1; 1+1=2: 0+1+2=3 → 2+1; ⟨1⟩ 2+1+2=5 → 4+1; ⟨⟩ 4+1+1=6 → 5+1; opt.0 5+1+2=8 → 7+1; call un 7+1+3=11 → 7+4, no rule fits | 11 | failure of un, no rule fits, arguments (⟨1⟩, option.0(⟨⟩)) |
| 7 | entry 0+0+1=1; ⟨⟩ 0+1+1=2 → 1+1; call go 1+1+2=4 → 1+3; len(⟨⟩)=0: 1+3+1=5 → 2+3; ⟨v,0⟩ 2+3+3=8 → 5+3; jump → 4+3; len=2: 4+3+2=9 → 6+3; ⟨0,2⟩ 6+3+3=12 → 9+3; jump → 5+3; rule 2, ret → 5+1 | 12 | result ⟨0,2⟩ |
| 8 | entry 0+0+1=1; call sum(3) 0+1+2=3; cmp=order.2: 0+3+2=5, else → 0+3; 3-1=2: 0+3+2=5 → 2+3; call sum(2) 2+3+3=8; cmp 2+6+2=10 → 2+6; 2-1=1: 2+6+1=9 → 3+6; call sum(1) 3+6+3=12; cmp 3+9+2=14 → 3+9; 1-1=0: 3+9+1=13 → 4+9; call sum(0) 4+9+3=16; cmp=order.1: 4+12+2=18, choice → 4+12, ret 0 → 3+9; 1+0=1: 3+9+1=13, ret → 3+6; 2+1=3: 3+6+2=11, ret → 2+3; 3+3=6: 2+3+3=8, ret → 3+1 | 18 | result 6 |
| 9 | entry 0+0+1=1; 6+1=7: 0+1+3=4 → 3+1; len(6) wrong kind, none, no check; ⟨7,none⟩ 3+1+3=7 → 6+1; a[0], a[5]=none and a+a=none, no check → 6+1; 6-7=0: 6+1+1=8 → 7+1; ⟨7,none,none,0⟩ 7+1+5=13 → 12+1; lets end → 9+1 | 13 | result ⟨7,none,none,0⟩, none = option.0(⟨⟩) |
| 10, L enough | entry 0+0+1=1; call f(3,3) 0+1+2=3; d=2: 0+3+2=5 → 2+3; cmp 2+3+2=7, else → 2+3; 3+2=5: 2+3+3=8 → 5+3; jump → 5+3; d=1: 5+3+1=9 → 6+3; cmp 6+3+2=11 → 6+3; 5+1=6: 6+3+3=12 → 9+3; jump → 4+3; d=0: 4+3+1=8 → 5+3; cmp=order.1: 5+3+2=10, choice → 5+3; ⟨0,6⟩ 5+3+3=11 → 8+3; ret → 7+1 | 12 | result ⟨0,6⟩ |
| 10, L = 11 | the same steps up to cmp 6+3+2=11 (passes, → 6+3); then 5+1=6 asks 6+3+3=12 > 11 | 11 | refusal, axis live, phase LiveCheck: values 6, calls 3, growth 3, limit 11, deficit 1 |
| 11 | entry 0+0+1=1; ⟨1⟩ 0+1+2=3 → 2+1; 1+1=2: 2+1+2=5 → 4+1; call k3(1,u,u) 4+1+4=9; call id 4+5+5=14, ret → 4+5; ⟨2,2⟩ 4+5+3=12, ret → 7+1; ⟨1,1⟩ 7+1+3=11 → 10+1; ⟨⟩ 10+1+1=12 → 11+1; call k3 11+1+4=16; call id 11+5+5=21, ret → 11+5; ⟨1,⟨⟩⟩ 11+5+3=19, ret → 11+1; call outer k3 11+1+2=14; call id 11+3+5=19, ret → 11+3; ⟨..,..⟩ 11+3+3=17 → 14+3; ret → 12+1 | 21 | result ⟨⟨2,2⟩,⟨1,⟨⟩⟩⟩ |
| 12 | entry 0+0+1=1; opt.1(0) 0+1+2=3 → 2+1; opt.1 2+1+2=5 → 4+1; call ev 4+1+2=7; call od 4+3+3=10; call ev 4+6+3=13; truth.1(0) 4+9+2=15 → 6+9; returns → 6+6, 6+3, 2+1 | 15 | result truth.1(0) |

## Blocks

- **2**: `blocks` = `[["natural",5],["tuple",[0,0]],["natural",2],["tuple",[1,2,2]]]`, `result` = 3
- **5**: `blocks` = `[["natural",5],["natural",2],["natural",4],["tuple",[2,2]],["tuple",[1,3]],["tuple",[0,4]]]`, `result` = 5
- **11**: `blocks` = `[["natural",2],["tuple",[0,0]],["natural",1],["tuple",[]],["tuple",[2,3]],["tuple",[1,4]]]`, `result` = 5
- **6**: `blocks` = `[["natural",1],["tuple",[0]],["tuple",[]],["case","option",2,0,2]]`, `arguments` = `[1,3]`

## Questions to the page

1. A-c, "What wasn't formed counts 0: … written literals, the empty tuple inside a comparison": is a `⟨⟩` written in the program a literal (0, no check) or a formation? Taken: a formation by "a tuple 1 and 1 for each field", so c = 1 and a LiveCheck (programs 6, 7, 11).
2. A-c, "a case 2" beside "the empty tuple inside a comparison": the page never says outright that a comparison forms a case costing 2. Taken: c = 2, its payload 0.
3. A-c, "the none … of a position outside a tuple", and A-c's table, "a read, get": the page doesn't say what a get inside the tuple gives, the field itself or a case around it. Taken: the field itself, with nothing formed, since g = 0.
4. A-e.5, `["case",name,count,j,position]`: `count` and `j` aren't defined. Taken: `count` is the number of cases of the family (option 2) and `j` the index of the case. The 2 isn't derivable from the page.
5. Head, "A jump is a self tail call as E3-c defines it": tail position isn't defined on the page. Taken: a call of the same definition that is the whole body, or the last thing in a let body, a branch or an else (program 10 jumps through a let and an else). Calls between two different definitions in tail position are ordinary calls that wait (program 12), and so is the entry's tail call.
6. A-b, "variable of a rule", with A-c, "its parameters, readable or not, its variables and binders": if a pattern is only a name (`z`, `w`), is it a place as a variable besides the place of the parameter? Taken: yes, two places. It changes no number here, because no such activation waits.
7. A-b, "the return of its value", with "The result of the entry's body stays to the end": the page doesn't say what `calls` is after the entry returns. Taken: 0; the last step of each row is given before that return.
8. A-b, "subject of an analysis … when the choice is made: the payload, or the none, gets its owner first": which none is meant isn't said here. Taken: the unformed none of an outside subject; it plays no part in these programs.
9. A-c, "The arguments of the call aren't among them; they have moved", against A-d, "with all operands and arguments still owned": at a call's check the arguments are still owned by the caller, but g doesn't count them. Taken: their values are in `values`, their places aren't in g.
10. A-c, INFERENCE "The number kept is the same at each run of a call": "each run of a call" is unclear (the call site, or the activation). Taken: the call site in the text.
11. A-e.5, "n a JSON number,," has a doubled comma. Taken: a slip of the pen, nothing missing.
12. A-e.5, "`result`, and each entry of `arguments`, is a position": whether `result` is absent in a failure and `arguments` in a return isn't said. Taken: only the one that applies.
13. A-e.3, "the largest A + g over the LiveChecks that passed, paid or not": "paid or not" isn't explained. Taken: it means a planned stop at "hold" or "commit" after the check. The refused check itself doesn't count, so 11 in the second run of program 10.
14. A-e.2, "`requested` [w, c]": w can't be given from this page, since work prices stand elsewhere. Only the five members asked for are given.
