# Part 1 · Twelve programs by hand, from DESIGN.md §15 alone

Written and committed before any contributor branch was opened. I had also read the first half of E3/EDITION.md for the language; where I use it, it is named.
SOURCE = text of §15.13 (with §15.11 for S). INFERENCE = my reading.

## Reading used
- Live = sum of S over the blocks alive + frames of open activations. Values of the start count 0.
- Event with a request: a formation (asks S), the entry and a call that opens a frame (ask F). Column `ask` shows live + request. Peak = largest `ask`.
- F = 1 + most places (names, waiting operands, results) held between two Commits on any written path. A paid read is a Commit, so a read leaves one place more behind it.
- `after` = live when the next event is reached, all releases done. Paid reads change nothing and are left out unless they matter.
- option.1 = some, option.0 = none, `e` = the empty tuple of the start, `[..]` = tuple.

## Programs

**P1 last place, not to itself.** `a(n)=case n of 1(p)=>b(p); 0(q)=>n`, `b(n)=case n of 1(p)=>a(p); 0(q)=>n`. Input 1(1(0(e))). F(a)=F(b)=1+{n,p,arg}=4.
entry ask 4 after 4 · call b 8/8 · call a 12/12 · returns 8, 4, 0. **Peak 12.** Only a *self* tail call asks nothing (SOURCE).

**P2 a value held twice.** `f(x)=let t=[x,x]; [t,t]`, x=2. F=1+{x,t,t',t''}=5.
entry 5/5 · [x,x] 8/8 · [t,t] 11/11 · let ends 11 (t is owned by two slots) · return 6. **Peak 11.** One block, counted once.

**P3 unused binder.** `f(x)=let a=[x,x,x]; let b=7; [x]`. F=1+{x,a,b,x'}=5 (also {x,3 operands}).
entry 5/5 · [x,x,x] 9/9 · literal 9 · [x] 11/11 · binders let go 7 · return 2. **Peak 11.** (Release at last use would give 9.)

**P4 a call inside an argument.** `f(x)=[g(x),g(x)]`, `g(y)=add(y,1)`, x=3. F(g)=1+{y,y',1}=4. F(f)=1+{x,r1,x'}=4.
entry 4/4 · call g 8/8 · add→4 (3 digits) 11/11 · return 7 · call g 11/11 · add 14/14 · return 10 · tuple 13/13 · return 9. **Peak 14.**

**P5 self tail call, accumulator grows.** `m(x)=g(x,[])`, `g(n,a)=case n of 1(p)=>g(p,[a]); 0(q)=>a`. Input 1(1(0(e))). F(m)=1+{x,x',[]}=4. F(g)=1+{n,a,p,p',a'}=6.
entry 4/4 · [] 5/5 · call g 11/11 · [a] 13/13 · tail call 13 (old a is a slot of the new) · [a] 15/15 · tail call 15 · return from g 9 · return 5. **Peak 15.**

**P6 self tail call, accumulator replaced.** `m(x)=g(x,0)`, `g(n,a)=case n of 1(p)=>g(p,add(a,1)); 0(q)=>a`. Same input. F(m)=4, F(g)=1+{n,a,p,p',a',1}=7.
entry 4/4 · call g 11/11 · add→1 12/12 · tail call 12 · add→2 (2 digits) 14/14 · tail call 13 (old 1 gone) · return 6 · return 2. **Peak 14.**

**P7 recursion that is not last.** `h(n)=case n of 1(p)=>[h(p)]; 0(q)=>[]`. Same input. F=1+3=4.
entry 4/4 · call 8/8 · call 12/12 · [] 13/13 · return 9 · [.] 11/11 · return 7 · [.] 9/9 · return 5. **Peak 13.**

**P8 nested analyses.** `f(x)=case (case x of 1(p)=>1([p]); 0(q)=>0(q)) of 1(y)=>[y,y]; 0(z)=>z`. Input 1(5). F=1+{x,y,y',y''}=5.
entry 5/5 · [p] 7/7 · 1(.) 9/9 · choice made, subject gone 7 · [y,y] 10/10 · return 5. **Peak 10.**

**P9 rules, match.** `f(x)=r(1([x]))`; `r(1(y))=[y]`, `r(z)=z`. F(f)=1+{x,one}=3. F(r)=1+{arg,y,y'}=4.
entry 3/3 · [x] 5/5 · 1(.) 7/7 · call r 11/11 · [y] 13/13 · return 7 · return 4. **Peak 13** if the argument stays owned to the return. If it lets go at the match: F(r)=3, call 10, then 8, [y] 10, **Peak 10**. NOT SETTLED, see U1.

**P10 rules, no match.** `f(x)=[[x], r([x,x])]`; `r(1(y))=y`. F(f)=1+{x,t,x',x''}=5, F(r)=1+{arg,y,r}=4.
entry 5/5 · [x] 7/7 · [x,x] 10/10 · call r 14/14 · failure; its argument (3) stays owned. **Peak 14.** What is alive after the failure: 3 at the end; the order of the releases is NOT SETTLED (U2), the peak doesn't depend on it.

**P11 a wide tuple.** `f(x)=[x,x,x,x,x,x,x,x]`. F=1+{x,8}=10.
entry 10/10 · tuple 19/19 · return 9. **Peak 19.** The writer pays each field twice, in the frame and in the block.

**P12 a branch never taken.** `f(x)=case x of 1(p)=>p; 0(q)=>[q,q,q,q,q,q,q,q]`. Input 1(3). F=1+{x,q,8}=11.
entry 11/11 · return 0. **Peak 11** and nothing was ever built. On the path taken 3 places are held (4 with the cell).

**Extra P13 a field outlives its tuple.** `f(x)=get([[x],x],0)`. F=1+{x,t,x'}=4.
entry 4/4 · [x] 6/6 · [.,x] 9/9 · get asks nothing, after it 6 · return 2. **Peak 9.**

## What the text does not settle
- **U1.** In a ruled definition: does an argument let go when a head has matched, or at the return? "A parameter" and "an argument kept for a failure" are both owners, but the parameters of a ruled body are hidden and after a match no failure of this call is possible. E3-c keeps it ("the parameter keeps that argument for as long as the variable"). P9: 13 against 10.
- **U2.** Stops and failures: only the normal return and the self tail call have an order. A failure passes through open activations; when do they let go, and until when is the failure's argument kept?
- **U3.** The words "a name in use". Read as "in scope" because "a binder lets go after the result of its scope is held". Read alone they could mean "still to be read" (P3).
- **U4.** Is a moment without a Commit counted in F, as when an arm's binder already owns and the subject has not yet let go? INFERENCE: it cannot matter for arms, since the arm's result later stands beside the same binder. The page should say so.
- **U5.** Is a paid read a Commit in the sense of F? I say yes (E3-b charges it 1/0). If not, F of `f(x)=x` is 2 and not 3.
- **U6.** When work or construction falls short too, is the third shortfall recorded? "After work and construction" gives the order of the reason only. Also: is live size read before or after the size pass?
- **U7.** Whose is the result after the entry's return? I end every count at the return, with the result still counted.
- **U8.** Counted loop, memo, trail, sequences: open in the text itself.
