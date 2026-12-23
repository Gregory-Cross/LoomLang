# Ideas
1. Doubling d=2^k, m=b*2^k until d>a; on return subtract d from the remainder and add m where it fits. At most 65 levels.
2. Majority vote for a candidate, then count it and compare twice the count with the length.
3. One pass from the end: cur = sub(cur+p, q) (saturation is max with 0); keep the greatest cur.
4. Accumulator recursion; length gives none on a natural, a natural on a tuple; items walks a tuple by index.

# Unsure, and what I ASSUMED
- choose(s,option,0:..,else:..) on a plain natural (not a case) takes else. Task 4 rests on this; the sheet never says it.
- get gives the bare element on success, and length a bare natural (stated); none only on failure.
- A choose may list a subset of tags, in any number, when else is given (2:yes,else:no); branches need no payload read.
- compare gives equal exactly for equal naturals; numbers are unbounded.
- A let binder is visible in nested lets and in choose branches inside its body, and its site can be a choose branch.
- A let's value and call arguments are evaluated before the body or call; a call may be an argument of a call.
- A child of get may be a get or call result; only choose is barred there (a let ending in choose too).
- Recursion depth has no limit apart from W and C; recursion need not be a tail call.
- Parameters of different definitions, and site names of different definitions, may coincide.
- Passing or reading a tuple does not copy it (read is W1 C0); get and length are cheap.
- The cost of arithmetic is unstated ("depends on widths"); I assumed about linear in bits, at most about 1 C per bit.
- Task 4 input size is unstated; I assumed it fits a linear walk.
- const zero/one used by several literals is fine; unindented top-level lines are the real layout.

# Confidence
1: 85%   2: 88%   3: 88%   4: 78%
All programs were checked by hand only; nothing was run.
