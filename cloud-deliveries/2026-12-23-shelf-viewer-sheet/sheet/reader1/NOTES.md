# Notes
1 PRODUCT: go(b,p,a) returns [b mod p, a*floor(b/p)]; recurse with p doubled until b<p, then unwind by
  double-and-add. About 65 levels. Confidence 85%.
2 MAJORITY: Boyer-Moore from the last index down (count 0 = `fresh`), then one counting pass, len < 2k.
  No list is built. Confidence 82%.
3 BEST-RUN: Kadane; max(0,cur+p-q) is the saturating sub(add(cur,p),q). Confidence 86%.
4 DEEP-SUM: accumulator; length(x)=none marks a natural; get(t,i)=none marks the end. Confidence 75%.

Unsure points and what I assumed
- choose(..,option,0:..,else:..) on a scrutinee that is a plain natural or tuple (not a case) takes
  `else` rather than failing. Only 4.loom needs this; 2 and 3 avoid it by counting an index down.
- `else` may replace any missing tags, and the listed tags may be any subset (e.g. only 1:).
- `else:-` means no else; with an else branch I leave the unlisted tags out.
- make(option,0,a) is legal (only tag 1 is shown); none is option.0 of tuple().
- A let binder and parameters stay visible in nested lets and inside choose branches.
- A let may be a choose branch, and a choose may be a let body.
- A call may be an operand of get and an argument of another call.
- Recursion depth has no limit or cost besides W and C.
- W and C are not defined, and no price is given for compare, get, length, tuple or make. I assumed small
  constants plus something linear in bit width, get and length not depending on tuple size, and
  C not charged for passing a value. No budget was computed.
- Size of the numbers in 2 and 3 and size of the value in 4 are not stated.
- Two constants with different names and values are fine; an option with an explicit literal `0` tag too.
- Mutual recursion (2: fresh/step, 4: total/walk) is allowed.
