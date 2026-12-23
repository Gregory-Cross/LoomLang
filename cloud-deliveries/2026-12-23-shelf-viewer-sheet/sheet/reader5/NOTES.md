# Idea
- main(v): length(v) is a natural for a tuple, option.0 for a natural.
- choose over it with the option choice runs branch 0 only for a natural, giving option.1(v);
  for a tuple it runs no branch and gives option.0(empty).
- A second choose then either returns the payload (r.b1) or calls go(v,length(v)).
- go(v,n) sums the first n fields recursively, calling main on each; n=0 gives 0.

# Unsure / ASSUMED
- The E3 header lines: the source starts with `entry main`, then consts, then defs.
- A choose may be the subject of another choose (only arithmetic/get/length operands are barred).
- get returns the field itself, not wrapped in option.1 (read from example A).
- r.b1 names the payload of the second written branch of the choose at site r.
- Both option tags must be listed (or else given); `else:-` marks no else.
- Mutual recursion between main and go is allowed.
- make(option,1,n) has a small constant C cost (one per natural visited).
- get and argument passing do not copy or charge for the size of a subtree.
- Depth of recursion has no limit other than W and C.
- The grant of W 60000, C 6000 is enough for the test inputs. It cannot hold for truly every
  input: any program must visit all of it. Estimate: about 30 W per field, so roughly 1500+ fields.

# Confidence
80%
