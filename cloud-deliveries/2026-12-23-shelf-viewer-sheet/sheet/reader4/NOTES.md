Idea: kind(v) chooses on length(v). For a natural, length is option.0(empty), so
branch 0 returns option.1. For a tuple, length is a natural, so choose runs no
branch and itself gives option.0(empty). item(v,acc) then adds v or walks the tuple;
walk(v,i,acc) goes over the indexes with a running sum. [] gives 0 at once.
Unsure points and what I ASSUMED:
- length of a natural is an ordinary option.0(empty) value that choose can match,
  not an error; the sheet says "none" and defines it so for get.
- compare/add/sub on a wrong kind is not described; the program never does it.
- "gives option.0(empty)" for an unmatched subject is a normal result that can be
  returned from a definition and chosen on by the caller.
- a call result may be a choose subject, and a call/get may be a call argument.
- a branch need not read its payload; an "else" naming a site is legal with order.
- no recursion depth limit: walk recurses once per element.
- costs of get, length, make, add and choose are not given numerically; I guess about
  30-45 W per element or tuple, so inputs of over 1000 nodes should fit W 60000.
  C is the less certain part: whether it is a total or a peak is not stated.
- the indentation in the sheet's examples is layout only; file starts at column 0.
Confidence: 88 percent. Reasoned by hand, not run.
