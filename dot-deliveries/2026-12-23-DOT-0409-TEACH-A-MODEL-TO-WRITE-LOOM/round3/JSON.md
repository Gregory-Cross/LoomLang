# E3 — two examples and a final checklist
Submit 01.json ... 10.json, independent packets (not whole starts). Unary main receives input separately. Example A: first field duplicated using let and two distinct reads. Input [8,9] returns [8,8], no option wrapper. Length also returns direct natural.
{"constants":{"zero":0},"program":{"entry":"main","definitions":{"main":{"parameters":["x"],"root":"saved","sites":{"t":["local","main.x"],"i":["literal","zero"],"g":["get","t","i"],"a":["local","main.saved"],"b":["local","main.saved"],"pair":["tuple",["a","b"]],"saved":["let","g","pair"]}}}}}
Example B: natural countdown to 0, compare and choose only one branch.
{"constants":{"zero":0,"one":1},"program":{"entry":"main","definitions":{"main":{"parameters":["x"],"root":"r","sites":{"a":["local","main.x"],"b":["literal","zero"],"c":["prim","compare",["a","b"]],"lo":["literal","zero"],"eq":["literal","zero"],"d":["local","main.x"],"e":["literal","one"],"n":["prim","sub",["d","e"]],"hi":["call","main",["n"]],"r":["case_of","c","order",[[0,"lo"],[1,"eq"],[2,"hi"]],null]}}}}}
Each def root, positive arity. ASCII distinct sites per definition; parameter not site; definitions and children in any written order. Each child site used once across occurrence tree incl alternatives; no unused sites. Sites aren't variables. Let binds definition.site only in body. Read separately for reuse. Constants unique natural contents. Forms:
["local","main.x"]
["literal","one"]
["prim","add",["a","b"]]  (sub, compare)
["get","a","b"]
["length","a"]
["tuple",["a","b"]]
["tuple",[]]
["case","option",1,"a"]
["let","a","b"]
["call","helper",["a","b"]]
["case_of","a","order",[[0,"lo"],[1,"eq"],[2,"hi"]],null]
["case_of","a","option",[[0,"no"],[1,"yes"]],"other"]
a,b etc separately written child sites. Payload binder main.s.b0 first written branch of s, b1 second (position not tag). Exhaustive tags or else. order.0 less, .1 equal, .2 greater. Get zero-based; wrong kind/outside returns option.0(empty), length wrong kind likewise. sub saturates at zero. No multiplication/division/modulo/loops/Boolean operators. Recur with a smaller state and base branch. Direct or let-body-peeled case_of prohibited inside arithmetic/get/length operands; bind outside and read, or helper call. Only selected branch executes. Calls exact arity, arguments left to right. Entry/local/literal/call W1 C0. Harness supplies finite W,C, not source. Avoid rebuilding. Let/case_of structural. Checklist: call arity, literals declared, branch-local reads scoped, empty/zero base cases terminate.
