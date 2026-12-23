PASS WITH NITS

Subject: the checker for shortest walks with potentials (DOT-0348). No wrong certificate was accepted, and no certificate inside the
stated format was refused. The mathematics and the prices hold. The findings are about the page and the replay, not the checker.

## Findings
1. PAGE.md, section "The Loom checker" (line 33): the page never gives the format of the input or of the three certificates, and does not
   state three conditions that the checker imposes: P(s)=0, path, prefix and suffix at most n-1 edges, cycle at most n edges.
   They are in PROOFS.md, REPORT.md and FREEZE.md. So a correct argument made from the page alone can be refused. Smallest examples (SOURCE, in faults.py):
   n=1, one edge 1->1 of length 0, S=T=(1), P=(0), path=(1): a true shortest walk, refused (length 1 > n-1 = 0).
   n=1, no edge, S=T=(1), P=(3), empty path: true potentials, refused (P(s) is not 0).
   This is no fault of the program: every true answer still has an accepted certificate. PROPOSED: PAGE-format.patch adds the format,
   the limits and one sentence on what a refusal means. The patch applies to PAGE.md; it changes no behaviour.
2. reader/starts/*.json, examples/*.start.json (context.descriptors): the label is E3-old-wire-trial. The older reference evaluator takes it.
   The evaluator in Lean, which has the later rule for names, refuses it: "canonical is not K0" (SOURCE, all 14 tried). With K0 and H0 the same program and input run on both, with the same result and prices. COMMANDS.md says that old names
   were used; it does not say that a present reader has to change them. PROPOSED: say so there. No patch made.
3. Redundant tests, harmless (INFERENCE, each argued below): any one of 12 of the 61 tests in the program can be dropped without any
   new accept (dropping several at once: NOT RUN). A proof in Lean can skip them; removing them would only make the checker cheaper.
   - check: 1<=n follows from 1<=s<=n; the test that m is a natural follows from the first comparison of the edge loop.
   - finite: t in S and s in T follow from the closed sets and the path. The second part of P(s)=(0,0): from the first part P(s)<=0,
     and from the inequalities and the equality at t, P(t)-P(s) <= cost = P(t), so P(s)>=0.
   - negative: v in 1..n follows from the end of the prefix; "cycle not empty" follows from its length < 0;
     three tests "the walk returned a triple" follow from the read of its first position, since false has none.
   - finite: the same test on its walk. signed: "p is a natural" follows from p=0 or q=0 as tested (with q tested to be a natural).

## The proof, read line by line (SOURCE: PROOFS.md, checker.py, PROGRAM.json)
- Sound: S closed forward from s and T closed backward from t hold every s-t walk in S and T together; the inequalities add up.
  Closure is tested on every edge, the inequality on every edge inside, each parallel edge separately. No tested condition is missing.
- Complete: S = reachable, T = co-reachable, P = least walk length inside. The proof is right, also for zero cycles and s=t.
- The three answers exclude each other and cover all inputs. s=t can never get "no path".
- Negative numbers: p-q with p=0 or q=0. The inequality is tested by adding across, so no truncated subtraction enters.
  sub is used only for v-1 after 1<=v and for n-1 after 1<=n.
- An index outside a tuple gives none, and none makes every later test refuse. No failure reads as an accept.
- The program: PROGRAM.json equals the program inside all 14 start documents. I tested PROGRAM.json.

## What was tried (all SOURCE; own tools in lib.py, own validator, truth by listing simple paths and simple cycles)
- exhaustive.py: every graph with n=1, m<=3 and n=2, m<=2, lengths -1,0,1, every query, all certificates over small parts
  (marks, potentials -1..1, edge numbers also 0 and m+1): 745,982 certificates on 384 questions (214 shortest, 110 no path, 60 unbounded).
  Accepted: 1,228 shortest, 110 no path, 463 unbounded. All true. Every question had an accepted certificate. Differences 0.
- mutate.py: 7,500 random graphs, n<=5, m<=8, lengths up to 2^90 (3,498 shortest, 2,599 no path, 1,403 unbounded): all true
  certificates accepted. 300,000 mutants, also of vertices, edges, shapes and wrong kinds (truth, order, none, tuples for numbers):
  208,597 refused, 91,403 accepted. The accepted ones are unchanged or still right; the validator agreed on each, and
  20,533 with a changed graph or query were solved anew. Also 1,054 false distances and 4,901 no-path claims against a reachable
  target, all refused; 7,500 cheapest cycles anywhere, 1,132 accepted and right, the others not negative or not on a route.
- evaluator.py: the reference evaluator on 255 inputs at exactly the price: same result, work, construction and event count.
  150 of them are true certificates compared with the enumeration (50 of each answer). 64 of the 255 again with one unit
  less of work and of construction: cut on that axis each time. The evaluator in Lean on 1,600 inputs (513 accepted): same.
- faults.py: planted faults. Each of the 61 tests dropped in turn: 49 noticed, each because an input outside the format is accepted; the other
  12 are finding 3. 33 swaps of branches: all noticed. 21,441 cases.
- prices.py: own price interpreter. PRICES.md: the ladder rows 8 to 1024 and 1965 agree in W, C and E, all ten primary rows too;
  n=1966 costs 10,001,056 > 10,000,000 as claimed. The seven block counts K of PRICE-PROOF.md agree. The bound held on
  33,590 inputs, accepted and refused; the largest used 3.1% of the work bound, 1.5% of construction and 47% of the events. The
  derivation reads right; "well-formed" is needed, since an input without n and m has no bound (624 such inputs left out).

EXPECTED.md was written before the proofs, the program and the panels were opened. My guesses 1 to 7 there did not come true; guess 8
was a doubt about the words "one component zero": (0,0) is accepted, as it should be; the patch says so.

## NOT RUN
- The author's scripts. The reference evaluator at large sizes (own price interpreter only from n=8 on for the ladder).
- Exhaustive search for n>=3. A machine proof. Any compiled Loom program. The linked-exact observer.
- A rerun of the author's 276 wrong inputs, and a recount of the hashes and bindings of the package.
