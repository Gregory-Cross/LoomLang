# Independent page-only handover eligibility reader

Read frozen RULE.md and its quoted page sentence only. No patch implementation or emitter result inspected. SOURCE: “a compiled program **may** *hand over* a call of another definition that stands where a call of its own definition would be a jump.” In RULE's inherited E3-c context, self jump position is whole-result through plain root or a rule body root, let body, selected analysis arm/else; initializer, subject, operands have residual action. Build chooses each such cross-definition site once; manifest by definition/occurrence; omitted is ordinary and increases depth. First frame hands nothing over even if site listed.

## Independent structural decision

Start with tail flag true at every plain root and every root of a rule body. Propagate flag unchanged only into a let body and every possible analysis arm or else. Initializer and analysis subject always false. Every operand/argument/field/choice payload false; all descendants beneath false stay false, even apparent last expression of an internal let/analysis. At a call site in definition d, mark eligible for NEW handover precisely if tail=true and target≠d. A same-definition call in tail position is an existing self-jump case, not a cross-definition handover. A same-definition call in non-tail position cannot jump. The structural marking is independent of actual branch outcomes, recursion/SCC membership, argument count, values, activation, or whether the site is reached. It is a permission, not a requirement.

## Twenty hand-drawn trees (before reveal)

Notation: F[x] denotes plain unary definition F unless explicitly ruled; call site letters in brackets are distinct written occurrences in that definition. “eligible” always means optional NEW cross-definition handover; “no” means not permitted as NEW. “self-tail” means old self-jump position, not eligible NEW. Leaf definitions G,H,J return their argument unless noted; literal leaves are 0/1. All choices declared; default complete analysis branches or explicit else. Types can be made valid with returns appropriate to get/length/case; syntax here conveys only the control tree. For each example every call is shown.

| # | Written tree(s) | Hand decision at all call sites | Reason/control |
|---|---|---|---|
| 1 | F[x] = [a]G(x) | F.a eligible | cross root, even nonrecursive |
| 2 | F[x] = [a]F(x) | F.a self-tail | root would jump to own definition; no new cross handover |
| 3 | F[x] = [a]G([b]H(x)) | F.a eligible; F.b no | argument of waiting call is not last place |
| 4 | F[x] = add([a]G(x),[b]H(x)) | F.a no; F.b no | primitive still owes computation after both operands |
| 5 | F[x] = tuple([a]G(x),[b]H(x)) | F.a no; F.b no | tuple formation remains even for last field |
| 6 | F[x] = case choice.0([a]G(x)) | F.a no | case formation remains |
| 7 | F[x] = get([a]G(x),[b]H(x)) | F.a no; F.b no | index and tuple selection remain |
| 8 | F[x] = length([a]G(x)) | F.a no | length operation remains |
| 9 | F[x] = let v=[a]G(x) in [b]H(v) | F.a no; F.b eligible | initializer must bind and continue; tail let body inherits |
| 10 | F[x] = let v=let u=[a]G(x) in [b]H(u) in [c]J(v) | F.a no; F.b no; F.c eligible | inner let body is still outer initializer; cannot reset false to true |
| 11 | F[x] = [a]G(let v=x in [b]H(v)) | F.a eligible; F.b no | nested last expression within an argument still has caller residual action |
| 12 | F[x] = analysis [a]G(x) of choice: 0→[b]H(x), else→[c]J(x) | F.a no; F.b/F.c eligible | subject selection remains; chosen whole-result continuation inherits |
| 13 | F[x] = let v=(analysis x of choice: 0→[a]G(x), else→[b]H(x)) in [c]J(v) | F.a/F.b no; F.c eligible | analysis arms nested in initializer are never whole result of F |
| 14 | F[x] = [a]G(analysis x of choice: 0→[b]H(x), else→[c]J(x)) | F.a eligible; F.b/F.c no | analysis inside call argument, not direct primitive analysis (avoid B14 ambiguity) |
| 15 | F[x] = analysis (let v=x in [a]G(v)) of choice: 0→[b]H(x), else→x | F.a no; F.b eligible | let body inside subject still owes analysis |
| 16 | F[x] = analysis x of choice: 0→(analysis [a]G(x) of choice: 0→[b]H(x), else→[c]F(x)), else→[d]J(x) | F.a no; F.b eligible; F.c self-tail; F.d eligible | nested selected tail branch inherits tail, but inner subject false |
| 17 | F[x] = [a]G(x); G[y] = [b]F(y) | F.a/G.b eligible | mutual recursion irrelevant to structural permission; both cross roots |
| 18 | F[x] = [a]G(x); G[y] = [b]H(y); H[z]=z | F.a/G.b eligible | nonrecursive chain equally eligible |
| 19 | F ruled: constructor-rule0 body [a]G(payload); all-variable rule1 body let v=[b]H(x) in [c]F(v); later rule2 body [d]J(x) | F.a eligible; F.b no; F.c self-tail; F.d eligible if written even though dead | each ruled body root yes under profile with rules; reachability and optional manifest selection separate |
| 20 | F[x]=let v=[a]F(x) in [b]G(v); G[y]=[c]H(y); unrelated K[z]=[d]J(z) | F.a no (self non-tail); F.b/G.c/K.d eligible | recursion alone does not imply jump; unrelated written def statically eligible but may be omitted/unreached |

For #19, a3a-style profile that excludes rules cannot launch such a document; this is classification under a profile admitting ruled calls, not a claim about all profile implementation support. If a build discards dead definitions/bodies, it can omit their eligible sites; no requirement to emit unreachable code. A written manifest entry is a promise about the chosen site, not proof that it was reached.

## May vs must and first frame

For every numbered case, an empty handover manifest is permitted by “may”. Any subset of eligible cross-definition sites also permitted, chosen once per written occurrence; including a site marked no/self-tail is incorrect as NEW cross-definition handover. Manifest identity is (definition, occurrence), so e.g. F.a and G.a are distinct even if same spelling. If manifest promises a site but first frame has no creator, the initial call cannot hand over a nonexisting frame; the site's static eligibility does not disappear. In #18, if F is entry's own first frame, F.a may be listed but actual F→G must preserve first frame/ordinary transition, then G.b on a frame created by a caller may hand over if selected. An omitted site remains ordinary even if later reached in a frame that could otherwise hand over. No claim of fixed stack capacity, no elimination of call charge or event records, no forced handover of every eligible site. A later stack guard, or no guard for a case where ordinary calls would exhaust stack, is a permitted capacity difference, not an exact-observation guarantee absent the declared limit rules.

No emitter/compiled/ABI/native record evidence in this page-only classification. The twenty independent expected trees are a test proposal; actual agreement must be checked separately. No implementation patch inspected.
