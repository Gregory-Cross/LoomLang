# How to write a long loop (Edition 3)
Start by running [sum-4.json](sum-4.json), a complete start. It adds the four entries 0,1,2,3 and returns 6.
There is no separate loop statement or mutable variable; the next turn is a call of the same definition.
Here is the *whole document*, also in the file; the site names are human labels, not variables.

```json
{
 "batch":"long","start":"sum4",
 "context":{"admission":"A0","admission_map":"M0","build":"B0",
 "descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},
 "export":"b","program":"P0","schedule":"no-external-interruption","scope":"serial-root"},
 "pool":{"zero":0,"one":1,"two":2,"empty":["tuple",[]],
 "no":["case","truth",2,0,"empty"],"yes":["case","truth",2,1,"empty"],"v6":3,
 "v7":["tuple",["zero","one","two","v6"]]},
 "admissions":{"input":"v7"},"offered":["input"],
 "grant":{"W":2000000,"C":2000000},"declarations":[],"builtin_pool":[],
 "program":{"entry":"main","definitions":{
 "main":{"parameters":["x"],"root":"s1","sites":{
 "s1":["call","walk",["s2","s3","s4","s5"]],
 "s2":["literal","zero"],"s3":["literal","zero"],
 "s4":["local","main.x"],"s5":["length","s6"],"s6":["local","main.x"]}},
 "walk":{"parameters":["i","s","t","n"],"root":"s1","sites":{
 "s1":["case_of","s2","order",[[1,"s5"]],"s6"],
 "s2":["prim","compare",["s3","s4"]],
 "s3":["local","walk.i"],"s4":["local","walk.n"],"s5":["local","walk.s"],
 "s6":["call","walk",["s7","s10","s15","s16"]],
 "s7":["prim","add",["s8","s9"]],"s8":["local","walk.i"],"s9":["literal","one"],
 "s10":["prim","add",["s11","s12"]],"s11":["local","walk.s"],
 "s12":["get","s13","s14"],"s13":["local","walk.t"],"s14":["local","walk.i"],
 "s15":["local","walk.t"],"s16":["local","walk.n"]}}}},
 "selection":["main","s1",1]
}
```

Keep the context and selection above if main's root is still s1; change start to name your own test.
The offered input is the pool label named by admissions.input. Each literal value has one pool label;
if you need another 2, refer to two, don't define another 2. A tuple holds ordered labels, repetitions permitted.
Add a 4 to the list by adding a new numeric pool label, then appending that label to v7's fields.
No other part of the program changes; it reads the input's length.
Build the reference evaluator using [RUN.md](RUN.md). For the small start, quickstart run is enough.
For a large start use the bounded stream command in [LONG-LOOPS-RUN.md](LONG-LOOPS-RUN.md).
The evaluator's direct protocol is executable batch/start ordinary program-stdin byte-count, feeding *exactly* those bytes.
The result is in the final public projection; don't trust process status alone.

## How the turn works
walk(i,s,t,n) asks i=n; if so return s; otherwise call walk(i+1,s+t[i],t,n).
Every occurrence has a distinct written site, even repeated reads of walk.i; root links form a tree.
Only one parent may point to each written child (do not share s8 in another expression).
Each variable read uses the definition name plus a dot plus the parameter, e.g. walk.i, not a site identifier.
Definitions can each have their own s1. Every listed site is reachable from its own definition's root.
Calls name a definition and an ordered list of sites, one per parameter. Operands run left to right.
A field read is ["get",tupleSite,indexSite]; a length read ["length",tupleSite].
Index is zero-based; check it against the length before reading the field.
Arithmetic and comparison: ["prim","add",["a","b"]], ["prim","sub",["a","b"]], ["prim","compare",["a","b"]].
Subtraction is truncated at zero. compare returns order.0 for less, order.1 for equal, order.2 for greater.
["case_of","test","order",[[1,"done"]],"step"] selects done for equal, step otherwise.
For less or greater, put the corresponding tag in that pair; for multiple arms use separate pairs.
The final else site must exist (or be null where no otherwise is wanted); branch sites are distinct.
Choices are tagged values; truth.0 is no and truth.1 is yes; literals in the pool above make those values.
A let ["let",initializerSite,bodySite] saves a value; in body read it by ["local","walk.<let's site name>"].
An analysis (case_of) cannot directly be an operand of add, sub, compare, get or length,
even if hidden under nested let bodies. It may be a call argument or let initializer.
For example, to add a selected 0 or 1, let-bind the case_of result, then use a *local read* as add's operand,
or put an add in each branch. A call argument may be a choice directly, as in a conditional accumulator update.
This is the live-operand rule in reference/ocaml/PROGRAM-INPUT.md, E3 (edition's B14 clause).
A case payload's binder is the branch-list position, not its tag, e.g. walk.s1.b0 for first arm.
A tuple expression is ["tuple",["child1","child2"]]. Do not confuse it with a pool tuple of labels.
To emit a second comparison, write a fresh subtree of sites. Do not link to the earlier test or branch's sites.
A helper's new name belongs in definitions. Its parameter names and references must agree.
When you replace a subtree, remove its obsolete sites: the written tree must not have dangling or unreachable nodes.
Before coding a loop, name its invariant ("s is the sum of the first i entries"), its initial value,
its progress (i strictly increases), and its base case. Decide separately what an empty input means.
For a conditional update, write both branches as complete expressions; they may each call walk in last place.
If one branch carries s unchanged, it still needs its own local-read site.
Test a tiny input with hand-calculated answer, then empty / singleton and a case exercising each branch.
A self call in last place has no waiting work in that definition; placing a recursive call inside arithmetic is different.
For two lists, pass a pair of tuple values; compare lengths first then carry the list pair, length and index into walk.
In each turn compare corresponding entries. On mismatch return no; after the last matching entry return yes.
Use exactly the same number of arguments as parameters. No tuple access before the length check.

## Work and construction, before you try a bigger input
Count the paid reads and operations each turn. Work includes the reads; construction includes new logical values.
Numeric prices depend on obtained widths, so multiplying a measured cost by the number of turns is only an estimate.
The caller's grant and the tool's maximum input or output sizes are different things. Raising a grant does not lift a tool cap.
Prefer a short run first, then enlarge the input and check the terminal result and paid pair.
Every paid operation contributes to the cumulative charge, including the final return path.

## Every byte matters
Record lines carry context, so one completed event may write thousands of bytes; bytes are not a fuel axis.
Count bytes and LF from the stream rather than save it. Repeated long names and large grant numerals can make lines bigger.
Avoid leaving outer operands waiting around a large computation; compute expensive arguments before passed-through values.
Do not carry a claimed result through every turn if it can be checked after the loop.
Avoid building transient tuples just to extract their fields; sometimes two parameters and branches are cheaper.
Let-bind a value needed twice. A chain can avoid indexed reads but costs larger inputs and cannot jump by index.
An unrolled loop must handle its odd remainder. Counting down can help, but not if it needs extra index arithmetic.
Use narrow operands only where mathematically valid; do not truncate an exact computation.
Try the original and changed program on the same inputs; compare paid work, construction, bytes and final result.
A result from a small panel is not a universal cost theorem.
Never read a refused run or a truncated stream as a completed answer.

## Whole programs on a longer input
The files below are complete starts. The sum and the equality check both use the repeating list of 0 through 12.
The equality check takes a pair of tuples, compares lengths, then each field; the last-difference control changes the last field.
Run on Linux by Dot with the reference evaluator, ordinary observer; these figures measure the actual stream, not a compilation.
Each number has a command in [LONG-LOOPS-RUN.md](LONG-LOOPS-RUN.md).

| Start | Result | Paid W / C | Lines | Bytes |
|---|---|---:|---:|---:|
| [sum-10.json](long-loop-starts/sum-10.json) | 45 | 1,189 / 92 | 174 | 427,213 |
| [sum-2000.json](long-loop-starts/sum-2000.json) | 11989 | 450,972 / 49,218 | 32,014 | 84,016,127 |
| [equal-10.json](long-loop-starts/equal-10.json) | truth.1(⟨⟩) | 1,274 / 85 | 239 | 550,361 |
| [equal-2000.json](long-loop-starts/equal-2000.json) | truth.1(⟨⟩) | 388,183 / 28,001 | 42,029 | 101,105,376 |
| [last-diff-10.json](long-loop-starts/last-diff-10.json) | truth.0(⟨⟩) | 1,190 / 79 | 227 | 521,902 |

Both long records exceed the shelf runner's source-documented stdout cap; use the stream commands instead.
For these fixed programs the observed line counts fit 16n+14 for sum, and 21n+29 for equal lists.
The work per turn varies with number width. Measure again if you change the representation or arithmetic.
