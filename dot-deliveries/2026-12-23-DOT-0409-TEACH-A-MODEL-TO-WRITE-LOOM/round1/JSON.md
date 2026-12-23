# E3 writing sheet — rule-first, resolved JSON
Return one .json per task, 01.json ... 10.json. Each is this packet (not a full start); harness supplies actual input/grant. Example main adds 1:
{"constants":{"one":1},"program":{"entry":"main","definitions":{"main":{"parameters":["x"],"root":"result","sites":{"a":["local","main.x"],"b":["literal","one"],"result":["prim","add",["a","b"]]}}}}}
Constants are unique named natural values, no duplicate numeric constants. Values are naturals, tuples, cases. Entry unary. Every definition one root, positive arity. ASCII names, no dots except qualified binder references. A parameter cannot be a site name; sites unique within definition. Every child site is evaluated left-to-right and occurs exactly once in its definition occurrence tree including all branches. No unused sites. Site names are NOT variables or cached results. To reuse, bind result in let; read that binder at each use, only in body. Call exact arity. Each site value is one array:
["local","main.x"]  parameter (fully qualified definition.parameter)
["literal","one"]   constant
["prim","add",["a","b"]]  (also "sub","compare")
["length","a"]
["get","a","b"]
["tuple",["a","b"]]
["tuple",[]]
["case","option",1,"a"]
["let","a","b"]     initializer then body; binder definition.site
["call","helper",["a","b"]]
["case_of","a","order",[[0,"lo"],[1,"eq"],[2,"hi"]],null]
["case_of","a","option",[[0,"no"],[1,"yes"]],"other"]
For branch payload use local "main.s.b0" for first written branch of s, b1 second (position not tag); all branch trees distinct even equal results. Choose either exhaustive tags or else. order.0 less, .1 equal, .2 greater; compare yields order case not natural. Builtin option.0(empty) none. get zero-based, length arity; wrong kind or out of range yields none. sub saturated at zero. No multiplication/modulo/division/loop/Boolean operators. Repetition via recursive call with base branch. A direct or let-body-peeled case_of inside arithmetic/get/length operand prohibited; bind outside operation and read, or helper call. Do not evaluate both branches in advance.
Entry, local, literal, ordinary call cost 1/0. Tuple j fields W=sum contributions+j+1 C=j+1; natural contributes bits, tuple/case=1. Case W=payload contribution+2 C=2. Get inside 2+bits(index)/0, length 1+bits(arity)/bits(arity). Add/sub/compare depend on widths. Both balances finite. Avoid infinite recursion/rebuilding. No price for let or case_of itself. A return/refusal is not a proof beyond input.
