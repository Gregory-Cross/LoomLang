# Exact body-price formula (paper trace sum)
SOURCE bound E3-b/E4-b price definitions and shortest unmarked fully successful paths. Pair addition coordinatewise. Let R=(1,0) for a literal or local read; Q(op,a,b) = (work,cons) of exact primEvent first component in bound E4 Price. Let H(z)=(h(z)+2,2) be caseQuote, G(t,j) be getEvent first component. Use these published tariff functions literally (no approximation); they depend on attained operand values only. Natural arithmetic is exact, h(nat x)=bits x, other headers1. Paying body excludes caller's argument reads and (1,0) ordinary call.
All except mask begin with B=2R+Q(compare,x,y). Mask starts B=2R+Q(compare,x,x). Wrong kind returns option.0 with B only: analysis of a different choice returns retained none, no case construction or branch read.
For correct natural types:
* eq/lt/le/min/max: B+R+H(nat result)
* mul: B+2R+Q(mul,x,y)+H(nat(x*y))
* quotient/remainder: B+2R+Q(compare,0,y) then if y=0 add R (read none). Otherwise add 3R+Q(divmod,x,y)+G(tuple[q,r],j)+H(nat selected result), with j=0 or1. Three reads are x,y,index.
* bit: B+3R+Q(shr,x,y)+Q(and,x>>>y,1)+H(nat result). 
* mask: B+3R+Q(shl,1,x)+Q(sub,1<<<x,1)+H(nat result).
Each ordinary invocation of helper adds one caller fee after obtaining arguments; ruler semantics reads case payload binding free, no fee for an untaken branch. To apply in own program sum per obtained argument and selected body price, with exact primitive resource cuts and no assumption that a host will finish. Quoted vs committed construction on insufficient allowance is not asserted by this uncut formula. No hidden loop. The kernel proves contextual value equations, not these numerical expressions; price formulas are hand-derived and separately checked on native measured examples.
