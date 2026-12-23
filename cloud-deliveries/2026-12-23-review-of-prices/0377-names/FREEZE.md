# 0377, blind freeze: ten programs, marks by hand

Written after reading the draft's rules (text/EDITION.md, patches/text-last-read.patch) and only sections 1 and 2 of the
author's REPORT.md; before PROOF.md, FREEZE.md, the scripts, the readers' files, and the draft's PROOFS.md and evaluators.
No program computed these. The programs in exact form are in `ten.py`; here they are abridged.

A mark is (moment: names, in no order unless said). Moments: *start d* just after the Commit of the call or entry;
*start x* when the let or branch binder x begins; *read s* just after the Commit of the local at site s (`#1`, `#2`: the
first or second run of a child named twice); *select s→n / else / outside*; *rule n*.
S = scope rule: *return* of the body, or a jump (innermost first, then parameters last to first).

| Program | Last-read marks | Why |
|---|---|---|
| **P1** f(n,a,k) = case compare(n,0) of 2 g ⇒ f(sub(n,1), add(a,k), k); else a | read mn: n · read pa: a · read k2: k · start s.b0: g · read e: a · select else: n,k · select outside: n,a,k | the read of n in the subject isn't last, branch reads it. k after pk still has k2 as later child. A jump arguments' reads are last: nothing after the jump |
| **P2** f(n,u) = case compare(n,0) of 2 g ⇒ f(sub(n,1), 0); else n | start f: u · start s.b0: g · read mn: n · read e: n · select outside: n | u is a new binding each round and ends at the start each round |
| **P3** f(n,a,b) = case compare(n,0) of 2 g ⇒ f(sub(n,1), b, a); else {a,b} | start s.b0: g · read mn: n · read jb: b · read ja: a · select else: n · read ea: a · read eb: b · select outside: n,a,b | the swap reads each once, in order b, a |
| **P4** f: (some v, w) ⇒ f(v, {w,v,w}); (q, r) ⇒ {r,r} | rule 0: params x,y · read t2: v · read t3: w · rule 1: x,y and also q (unread, at its start) · read r2: r | hidden params end when the variables have holders; w's first read t1 isn't last |
| **P5** f(i,a,b,c) = let l = (case i of option.0 _ ⇒ a; else b) in {a,l} | start f: c · read si: i · start s.b0: the payload · select 0: b · read x1: b · select outside: b · read z1: a · read z2: l | a is read after the analysis, so x0 isn't its end and else doesn't end it. b in branch 0 can't be read; in outside neither |
| **P6** f(x) = let o = (let n = x in {n,n}) in let z = o in 0 | read nx: x · read y2: n · read zi: o · start z: z | z unread ends as it begins, after zi's read ended o |
| **P7** f(x,y) = {add(r,r), sub(q,q)}, r = x, q = y | read r#2: x · read q#2: y | one written site, reached twice; in the first run it is itself the later child |
| **P8** f(x,w) = let o = add(l,l) in h(w,0), l = (let l = x in h(x,l)); h(p,q) = add(p,p) | run 1 of l: read l2: l · run 2: read l1#2: x, read l2#2: l · start o: o · read g1: w · h: start: q; read h1#2: p | l is a new binding each run and ends in both; x only in run 2, at l1 (not li). h(w,0) at the root is an ordinary call: w has ended before it, under S it stays held through h |
| **P9** f(x) = case (let s.b0 = x in {s.b0}) of option.0 s.b0 ⇒ s.b0; 1 s.b1 ⇒ {s.b1,s.b1} | read i: x · read i1: (let) s.b0 · read k: (branch) s.b0 · read b2: s.b1 | shadowing proper is refused (a name two binders in scope share), but one written name may stand for two binders with disjoint scopes: the let site `s.b0` in the subject, and the 0th branch of s. The subject is a tuple, so the run is outside |
| **P10** f(n,w,x) = case true of 0 _ ⇒ w; 1 _ ⇒ let t = h(x) in f(n,n,t); h(p) = p | start s.b0 and s.b1: payloads · select 0: n,x · read d: w · select 1: w · read gx: x · read j2: n · read j3: t · select outside: n,w,x · h: read h1: p | the branch 0 is never taken but is read off the text, so w is held to the selection. x is read only in an argument before the jump |

Scope rule, S. Each parameter: return of the activation, or the jump. Each binder: return of its body, or the jump.
- P1: jump at j ends g,k,a,n in that order; else and outside: k,a,n at the return (the order at a return isn't given by the draft).
- P2: jump g,u,n; else and outside: u,n. P3: jump g,b,a,n; else and outside: n,a,b.
- P4: jump at j ends v,w and params y,x (variables before parameters); rule 1: q,r and x,y at the return.
- P5: payload at return of x0; l at return of `after`; i,a,b,c at the return of f. Nothing ends at else/outside of s.
- P6: n at return of nb; z at return of zb; o at return of z; x at return of f.
- P7: x,y at return of f. P8: l at return of lb, in each run; o at return of g, so after h(w,0) has returned; x,w after that; h: p,q at its return.
- P9: let s.b0 at return of ib, before the selection; branch binder at return of k or b; x at return of f.
- P10: jump at j ends t, s.b1, x,w,n; branch 0: payload at return of d, then n,w,x; outside: n,w,x; h: p at its return.

---
ERRATUM, added after reading reference/ocaml/PROGRAM-INPUT.md ("Words"); nothing above is changed. A written name has no
dot, so the site `s.b0` of P9 can't be written: P9 as frozen isn't an admitted program. The marks are still right for its graph.
The one real case of two binders with one written name is branch 0 of an analysis at site `r0` and variable `b0` of rule 0.
Replacement **P9'**: f: (some b0) ⇒ b0; (q) ⇒ case q of [site r0] option.0 [binder f.r0.b0] ⇒ f.r0.b0; else q.
Last read, by hand: rule 0: x · read k: the variable · rule 1: x · start branch: nothing · select 0: q · read b: the payload ·
read e: q · select outside: q. The read of q at the subject isn't last, since the else reads it.
