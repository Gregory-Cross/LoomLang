# What I'd want, written before opening a delivery

Written from the names in the task alone. No file of the four branches had been opened. Everything here is PROPOSED: my yardstick, not a finding.

Words: a **checker** is a program that gets a question and a certificate and answers `shown` or not. It is **sound** if `shown` implies the claim, and **complete** if every true claim has some certificate that it accepts. Soundness is what a visitor needs; completeness tells them when it's no use.

## A. A graph's number of colours

**What a visitor wants to learn.** Finding the least number of colours is hard, but two small things can settle it. A colouring with k colours shows that k suffice. Points that are all joined to each other, k of them, show that fewer don't. Neither is a proof alone; together they meet. That is the whole charm, and it can be seen on a drawing. The visitor should also learn the limit at once: a ring of five points needs 3 colours but has no three points all joined, so this kind of evidence doesn't exist for it.

**The statement I'd want proved.** For all numbers n, k, every list E of pairs, and every certificate w, if the program on (n, k, E), w ends with `shown`, then
1. every pair in E is two different numbers below n;
2. there is c from {0..n-1} to {0..k-1} with c(u) ≠ c(v) for each (u, v) in E;
3. for every j < k there is no such map to {0..j-1}.

And the converse for soundness of the page's words: `shown` is reached for some w exactly when 1 and 2 hold and E contains all pairs of some k points. The proof must be about the program's text run under the edition's rules, with an allowance that is large enough, not about a function in Lean that looks like it.

**Where I'd look for faults.** A point repeated in the joined set; an edge from a point to itself; an end outside the graph; a colour equal to k; pairs written only in one direction; n = 0 and k = 0; a certificate shorter than n.

## B. Do two circuits agree on every input?

**What a visitor wants to learn.** Two circuits that look unlike may be the same function, and one input suffices to show that they aren't. "Agree on every input" is the kind of sentence that tests can't settle and a walk through all 2ⁿ inputs can. The visitor should learn the price: each further input doubles the run. If there is a certificate that is shorter than the walk, that is the interesting part.

**The statement I'd want proved.** For all circuits A, B with n inputs that the program accepts as well formed: the program's answer is `equal` if and only if for all x in {0,1}ⁿ the values A(x) and B(x) are the same; if it answers with an input x, then A(x) ≠ B(x). The meaning of a circuit must be defined separately from the program, gate by gate, and an ill-formed circuit (a gate that reads a later gate) must be refused, not given a value.

**Where I'd look for faults.** A gate that refers forwards or to itself; a wrong number of inputs, equal for both circuits; the order of the input's digits; more than one output, of which only the last is compared; the walk stopping one input early; n = 0.

## C. The 42 points

**What a visitor wants to learn.** Among 42 people it can happen that no five all know each other and no five are all strangers. This is a fact at the edge of what is known: the least number for which it can't happen is known only to lie between 43 and 46. One picture is the whole evidence, and checking it is dull and finite: 850,668 sets of five. A visitor should be able to do the check again.

**The statement I'd want proved.** There is a symmetric relation R on {0..41} without R(x, x), such that no five different points are pairwise in R and no five different points are pairwise outside R. Better, for the program: for every question g, if it ends with `shown`, then the graph written in g has these two properties. If the program takes a shortcut from a table T inside it, the statement must be about the graph in the question alone, and T may not appear in it: a wrong T may only make the program refuse. If T does appear in the statement, the visitor has to believe T.

**Where I'd look for faults.** The shortcut skips sets of five for a reason (a symmetry, or what is already known of a base graph). Is the reason checked by the program, proved, or only stated? Is the graph in the question compared with the table, or assumed near it?

## D. The greatest common divisor with a certificate

**What a visitor wants to learn.** That d divides a and b is easy to check. That nothing greater does is the hard half, and two numbers settle it: if d = u·a − v·b, then each common divisor of a and b divides d. It is the smallest example of a certificate for a "greatest", and one can do it by hand. But Euclid's way is itself fast, so a visitor will rightly ask why anybody would want the certificate.

**The statement I'd want proved.** For all a, b, d and certificates w: if the program ends with `shown`, then d divides a, d divides b, and every e that divides both divides d. For a = b = 0 this makes d = 0; the page must say whether the program allows it. Completeness: for every a, b, some w is accepted with d = gcd(a, b), and none with another d.

**Where I'd look for faults.** d = 0; a quotient that isn't checked; a difference cut off at 0, since Loom's subtraction gives 0 where the result would be negative; a = 0 or b = 0; the sign of u and v.

## What makes a program worth a place

In this order: (1) can a visitor say the claim to a friend in one sentence; (2) is there a surprise in the evidence; (3) does the program do what a plain walk couldn't, or show honestly that it can't; (4) can everybody repeat it; (5) is it proved of the program, not beside it. The shelf has fourteen programs and, with the owner's yes, nineteen.
