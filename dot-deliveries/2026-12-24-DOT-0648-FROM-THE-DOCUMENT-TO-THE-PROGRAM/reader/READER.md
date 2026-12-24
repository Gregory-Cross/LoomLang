# Independent lexical correspondence reader (0648)
Read only STATEMENT.md and the three supplied benign JSON documents. SHA-256:
- STATEMENT.md eb84029fff56ccbcbb8701af6c75d3ec9694f92799508199d5b43b3463517806
- 01-forward-3.json ebf09f1834caf5a67814236eb572826d57a02a425092831dadc01d5648c4e0a1
- 03-two-scopes-3.json 7e33f3a34593a30be911e76b0cc460b6260ce472dea332f57cd2be498ea48711
- 09-ruled-3.json 50f2acb39cd7f3caace42f2b981e579dd8bbe8b9e7a54808e35cec578afe430b

No proof, decoder implementation, author outcome or execution consulted. Positions below are counted from 0 in the order described by the statement (the statement says numeric positions but does not explicitly print their index origin).

## 01-forward-3 — forward definition reference

| Written reference | Scope/list | Position/value |
|---|---|---|
| entry main | definitions [main,later] | definition 0 |
| main site a: local main.x | [main.x] | binder 0, input 7 |
| main site r: call later | [main,later] | definition 1, arity 1 |
| later site r: local later.v | [later.v] | binder 0, argument 7 |

The meaning is main(x)=later(x), later(v)=v. The called definition stands later in written order but the call resolves by name, not by the list prefix. Scope belongs to each definition, so equal occurrence ID r in different definitions is unambiguous. Predicted ordinary result **7**.

## 03-two-scopes-3 — lexical let positions

| Written local/literal | Scope at that site | Position/value |
|---|---|---|
| i: literal two | [main.x] | pool label two selects 2 |
| j: local main.r | [main.r,main.x] | binder 0, outer let value 2 |
| u: local main.b | [main.b,main.r,main.x] | binder 0, inner let value 2 |
| v: local main.x | [main.b,main.r,main.x] | binder 2, original input 7 |

The outer let initializer does not see its own binder r. Its body is the inner let b, whose initializer j sees the outer binder r but not b. The addition in b's body sees all three binders; the innermost is first. This is main(x)=let r=2 in let b=r in b+x. Predicted ordinary result **9**. The equal numeric contents of r and b do not make them one binding.

## 09-ruled-3 — constructor and rule-local scope

Definitions [main,f] put entry at index 0 and f at index 1 with arity 2. Main a selects literal boxed = wrap.0(2) (choice count 1, tag 0, nested pool two=2); main b reads main.x from scope [main.x], position 0, input 7. Main r calls f with those two obtained values.

The first rule's head matches the first argument by wrap count/tag/choice and extracts its nested payload into z, and binds the second argument to w. The rule-body scope is [f.r0.z,f.r0.w] in head traversal order; p and q are formal parameter names but not in this rule body scope.

| Written local | Scope | Position/value |
|---|---|---|
| f left: local f.r0.z | [f.r0.z,f.r0.w] | binder 0, unwrapped 2 |
| f right: local f.r0.w | [f.r0.z,f.r0.w] | binder 1, argument 7 |

Meaning: main(x)=f(wrap.0(2),x); f(wrap.0(z),w)=z+w. Predicted ordinary result **9**.

## Scope of the evidence

All three mathematical forecasts assume successful decode, admission, sufficient grant and uninterrupted ordinary execution; the given documents specify large grants and no interruption, but no tariff table was provided, so no exact numerical spend or independently proved sufficiency is asserted. These are written-document lexical readings, not a check of arbitrary JSON bytes, parser/decoder correctness, admission or kernel theorem. The statement's unique in-scope interpretation is sufficient for these inputs; no name collisions or ambiguous scope are present. Its unresolved one-step Decode and graph correspondence obligations cannot be discharged by three examples. Clarifying whether binder positions are zero-based would make the expected numeric graph invariant less implicit.

PASS for comprehensibility and the predicted scope correspondence on the three benign controls; actual evaluator/reader implementation, proofs and admission NOT RUN.
