# 0197 independent lane: predictions sealed before author comparison

**Standing:** INFERENCE from the named E3 sources and unchanged offers, not an execution of Loom. Datum names are shortened only in this note. No byte-exact private stream or physical cleanup is assumed. Event prefixes below list paid occurrence/visit in publication order, excluding structural lines.

## Five named original offers

- **Gap01** (`gaps/Gap01.json`): start `[41,4]`; the addition's two child positions share written site `d.n1` and value 4, but reach and pay at visits 1 and 2. `d.entry, d.n1#1, d.n1#2, d.n0`; last request `[38,4]` (widths 3,3, p=5, m=3), settled `[41,4]`; return 8, formed 1. Linked `d.n0#1`: debit `[38,4]`, available `[0,0]`.
- **MixA** (`mixed/MixA.json`): start `[56,4]`. `d.entry, d.n2, d.n3, d.n1, d.n4, d.n0`. The repeated value 1 is read at distinct sites; Add 1+1 requests `[24,2]` and creates 2 (formed 1). Compare 2 vs 3 is equal-width, requests `[28,2]`, forms order.0(empty) as formed 2; settled `[56,4]`. Linked `d.n0#1`: `[28,2]` and `[0,0]`.
- **MixB** (`mixed/MixB.json`): start `[43,6]`. `d.entry, d.n2, d.n1, f.read, f.wrap, d.n4, d.n5, d.n3`. Ruled call 1/0 (argument supplier n2); a.1 matches, binds 7; f.wrap quote `[5,2]) forms option.1(7) as formed 1. Selected analysis arm position 0 binds 7; d.n6 else is written but unreached. Add 7+1 requests `[32,4]`, forms 8 as formed 2; settled `[43,6]`. Linked `d.n3#1`: `[32,4]` and `[0,0]`.
- **BareArg** (`mixed/BareArg.json`): start `[4,0]`. `d.entry, d.n2, d.n0, f.x`; analysis d.n1 uses outside noncase 0, skips else d.n3, yields structural Q-CaseNone with supplier paid local d.n2. Call quote assigns that supplier, not a fictional analysis payment; f.x reads bound option.0(empty). Final paid `[4,0]`; the output is admitted none, no new formation. Linked `d.n0#1`: `[1,0]` and immediately after it `[1,0]`.
- **ZeroNew** (`mixed/ZeroNew.json`): start `[108,9]`. `d.entry, d.n2, d.n3, d.n1, d.n6, d.n8, d.n9, d.n7, d.n5, d.n11, d.n12, d.n10, d.n4`. D.n1 Sub `[23,1]` forms zero as formed 1; d.n7 pays `[23,1]` and hits the same logical zero. D.n5 Compare equal `[24,2]` forms order.1(empty) as formed 2. D.n10 Add `[24,2]` forms 2 as formed 3. D.n4 tuple contributes h=1,2, j=2, requests `[6,3]`, formed 4; returns [order.1(empty),2], settled `[108,9]`. Linked `d.n4#1`: `[6,3]` and `[0,0]`.

## Five nested allowance derivations

Edit only the grant of the named original, preserve linked selection separately. Not five claims concerning captured native records. Pair order W,C.

| ID | Source + replacement grant | Paid before refusal (count; debit pair) | Limiting site, whose continuation waits | At attempt and outcome | Linked debit and available |
|---|---|---|---|---|---|
| X1 | MixA [26,1] | d.entry, d.n2, d.n3 (3; [3,0]) | d.n1#1 Add WorkCheck; d.n0 Compare awaits lhs, no obtained lhs, d.n4 rhs never reached | [23,1] before; W request 24 -> deficit 1; possible construction widths {1,2}, deficits {0,1}, undetermined at actual read frontier, no sizing or hold, W cut | d.n0 would have been selected; [0,0], [23,1] |
| X2 | MixB [8,1] | d.entry, d.n2, d.n1, f.read (4; [4,0]) | f.wrap#1 constructor in first selected rule body; caller d.n0 Analysis still awaiting subject, no selected arm | [4,1] before; known [5,2], deficits [1,1], W primary; no hold, debit or result. Ruled call/selected matcher preserved; one formerly open subject, logically cut | d.n3 absent; [0,0], [4,1] |
| X3 | ZeroNew [102,5] | through d.n5, d.n11 and d.n12 (11; [78,4]) | d.n10#1 Add sizing then construction short inside d.n4 field 2 | [24,1] before; hold [24,0], obtain c=2 from sizing; deficit [0,1], release [24,0] once, no full hold/stage/Commit, C cut. Field 1 stays completed (order.1 empty, formed 2, d.n5, contribution 1) and field 2 contributes nothing | d.n4 absent; [0,0], [24,1] |
| X4 | ZeroNew [107,8] | same prefix plus d.n10 (12; [102,6]) | d.n4#1 tuple refuses after both inner results, not in an inner | [5,2] before; request [6,3], deficits [1,1], W primary, no hold/Stage/Commit. Field 1 formed 2 / d.n5 / h=1; field 2 formed 3 / d.n10 / h=2 | d.n4 reached but refused; [0,0], [5,2] |
| X5 | Gap10 [3,0] | d.entry, d.n1, d.n0 (3; [3,0]) | f.y#1 local in new callee activation refuses; d.n0 already paid and awaiting body return, no second entry | [0,0] before; request [1,0], deficits [1,0], W cut, no hold. Incoming call/parameter remains logically identified; no claim about physical storage | d.n0 committed; [1,0], [0,0] |

## Written-but-unreached control frozen

`MixB` with unchanged program/grant and selection replaced by `["d","n6",1]` is legal and returns 8; n6 is written, lies in the static screen's all-alternatives visit, and is never attempted by this run. The linked sample is [0,0] and [0,0]. Pair it with the unchanged selected Add to expose the positive debit; pair with X4 to separate no attempt from a real refused attempt even when both project zero selected debit. A schedule-only target n6 before-quote is independently valid and never triggers if all other premises retained.

Nearest guards: `Direct` and `ThroughLet` are a3b B14 tool errors with no entry even at zero W. `NoAnalysis` and `NoRules` are a3a one located missing-row record before entry despite their zero grant; `NoRules`'s helper is never called. A valid unreachable priced site is neither a row refusal nor a structural selection.

**Source basis:** E3/EDITION.md 9, 15, 19–55, 59–69, 73–112, 116–128; docs/spec/evaluator/{ADD,SUB,COMPARE,CALL,ANALYSIS,TUPLE,LINKED-EXACT,UNMATCHED}.md for scoped support, with E3 precedence; five funded originals, Gap10 and the explicit guard controls. Prices are logical pairs. Do not derive physical counts or private field wire spelling from this note.
