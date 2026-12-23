# 0382: expectations, written before the author's arguments, REPORT and checks were opened
Read so far: PROGRAM-INPUT.md, EDITION.md (E3), MATCH.md, UNMATCHED.md, TUPLE.md, part of ANALYSIS.md, and one frozen a3b start of the repository for the layout of the records.
Only the file names of the delivery were seen. No program below had been run when this was written; FROZEN.txt binds this file, starts.py, model.py and predictions.json.

## The five programs, predicted by hand (sources: starts.py; steps = committed priced events)
Choice a has 3 cases, b has 1. Rules are written head -> body.
| | Rules | Run | Outcome | Steps | Paid W,C | Left W,C | Linked: selected debit, available |
|---|---|---|---|---|---|---|---|
| P1 specific first | f: a.1(a.0) -> 9; a.1(v) -> v; y -> y | ⟨f(a.1(a.0)), f(a.1(a.2(7))), f(5)⟩ from 30,10 | ⟨9,a.2(7),5⟩, rules 0,1,2 | 11 | 22,4 | 8,6 | d.t: 12,4; 8,6 |
| P2 general first | g: a.1(v) -> v; a.1(a.0) -> 9 | let l = g(a.1(a.0)) in g(l) from 10,2 | rule 0, never 1; then failure g[a.0(⟨⟩)] | 6 | 6,0 | 4,2 | g.v: 1,0; 6,2 |
| P3 crosswise | h: (a.0,y) -> y; (x,a.0) -> x; (a.1(u),a.1(w)) -> u+w; (x,y) -> ⟨x,y⟩ | ⟨h(a.0,a.0), h(5,a.0), h(a.1(3),a.1(4)), h(a.1(3),5)⟩ from 100,20 | ⟨a.0(⟨⟩),5,7,⟨a.1(3),5⟩⟩, rules 0,1,2,3 | 22 | 72,11 | 28,9 | h.b2: 33,3; 53,17 |
| P4 deep heads, cut | k: a.1(a.1(a.1(v))) -> ⟨v,v⟩; a.1(a.1(v)) -> v; a.0 -> 9; z -> a.1(z) | k(k(k(a.1(a.1(a.2(6)))))) by lets from 16,3 | rules 1,3,3; the last formation refused, axis construction | 11 | 13,2 | 3,1 | k.b3 visit 2 never commits: 0,0; 3,1 |
| P5 no rule | m: (a.0,y) -> y; (a.1(a.0),y) -> y; (x,b.0(w)) -> w | ⟨m(m(a.0(5),b.0(4)),a.0(5)), 5⟩ from 9,0 | inner rule 2 (rule 0 fails: payload not empty), outer failure m[4,"a.0(5)"], second field not reached | 7 | 7,0 | 2,0 | d.c1: 1,0; 2,0 |

Working. P3: add of widths 2,3: m=3, p=bits(14)=4, 5+3*4+16=33, C 3; ⟨a.1(3),5⟩ costs 1+3+3=7,3; the outer tuple 1+3+3+1+5=13,5; reads and calls 1+4+4+5+5=19.
Rejected heads: position counted from 1, depth from 0. P5 outer: rule 2 fails at position 2 and discards x.

## What I expect of rules against branches (INFERENCE from the price rows)
1. Trying and rejecting heads is free, whatever their number, order and depth. So is choosing a branch. The only prices are 1 W per call, per written argument read, per subject read, per body read. C never differs if no value is rebuilt.
2. Inside a definition that is called anyway: rules save exactly the subject reads on the taken path. Never worse, if arguments and bodies read the same.
3. Where branches stand inline and rules need a new helper, rules add the call (1) and the argument reads, also of outer values that a body uses (a rule body sees no outer binder), and save the subject reads on the path. With one subject read from a binder: n nested analyses cost n, the helper 2. Tie at n = 2, rules win from 3. Arguments are obtained before the choice, so a dear argument that only one branch needs makes rules worse without bound.
4. The entry cannot have rules, so a ruled entry always needs the helper.
5. A rule body cannot name its parameter. A body under a constructor pattern that needs the whole value must rebuild it (payload width + 2 W, 2 C) or get it as a second argument (1 W on every path). Then rules can lose.
6. No pattern opens a tuple. Fields need get in both forms: 2 reads + 2 + bits(i) W for each. Rules over fields need them all in advance; branches fetch on demand.
7. Meaning differs: a subject outside the choice gives none in an analysis (else does not take it), but goes to the next head in rules, and to a failure of the whole run if no head takes it. A head a.0 with no subpattern needs the empty payload; branch 0 takes any payload. So a translation must be checked on such inputs, or its domain stated.
8. A tight grant can change the outcome: at a grant between the two costs one form returns and the other stops.
