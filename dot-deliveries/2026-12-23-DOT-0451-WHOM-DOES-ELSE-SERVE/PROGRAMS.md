# Programs and exact prices (PROPOSED examples; model execution, not adopted semantics)
These are readable sketches of the exact resolved trees in STARTS.jsonl. Choice cert has alternatives 0 and 1; tree and child each have two alternatives. Built-in truth.1 means yes, truth.0 means no; its empty tuple is admitted, so reading a pooled Boolean costs just one work. The input is a single admitted value, possibly a completely wrong shape. No language text-reader execution is claimed.

## Certificate: witness claims that its payload is exactly the natural 7
This is a minimal but substantive equality certificate: accept iff the input has shape cert.0(7); reject cert.1 or incorrect natural witness; malformed input may instead yield none in E3. The independent expectation compares the actual integer and the kind, not the program's reported answer.
```
check(x) = case x of cert
    cert.0(v) => case compare(v,7) of order
                     order.1(_) => yes
                     else       => no
    else      => no
```
The same nine written sites are evaluated under both rules, one subject exactly once. No branch argument is bound on else. Compare naturally yields order.0/1/2; wrong-kind compare returns admitted none. Keep “yes only” as acceptance condition. If a caller needs a Boolean on every shape, the E3-compatible total version uses ordered rules with final variable heads:
```
main(x) = check(x)
check(cert.0(v)) = decide(compare(v,7))
check(other)    = no
decide(order.1()) = yes
decide(other)    = no
```
This has nine written expression sites across three definitions rather than one; it also has four written heads. The constructor pattern of order.1 requires the empty payload; compare always supplies that on natural inputs. Any other argument matches the variable head; rule selection is structural. B14 is respected: compare arguments are local and literal, not analyses.

| Admitted input | E3 case result W,C | Universal case result W,C | E3 total rules result W,C |
|---|---|---|---|
| cert.0(7) | yes 41,2 | yes 41,2 | yes 43,2 |
| cert.0(3) | no 30,2 | no 30,2 | no 32,2 |
| cert.0(8) | no 36,2 | no 36,2 | no 38,2 |
| cert.0(empty tuple) | none 9,0 | no 10,0 | no 12,0 |
| cert.1(7) | no 3,0 | no 3,0 | no 4,0 |
| number 3, empty tuple, other choice tree.0(...), ordinary tuple | none 2,0 each | no 3,0 each | no 4,0 each |

SOURCE E3-b lines 25–51: entry + subject read 2; mapped certificate additionally reads payload and literal 7 (2), invokes paid Compare, reads yes/no (1) if selected. Widths a,b, m=max(a,b), p=bits(2(a+b+2)); same-width quote a+b+3+4p+1+2m work /2 construction; different-width omits 2m. At 7 and7, a=b=3,p=5 => Compare 36/2; all paid work 41/2. At 3 and7, a=2,b=3,p=4 => Compare25/2, all30/2; 8 and7 a=4,b=3,p=5 => Compare31/2, all36/2. Wrong-kind comparison h(empty)+h(7)+1=1+3+1=5/0; typed order case outside skips fallback, total9/0. Universal then spends one literal unit. Rules add one paid call per reached structural dispatcher (one outer and one inner on selected cert.0). They do not pay for structural header matching; physical examination still occurs.

## Nested reader: get inner child payload, default zero
```
read(x) = case x of tree
    tree.0(v) => case v of child
                     child.0(y) => y
                     else       => 0
    else      => 0
```
This has seven written sites. It recognizes two nested constructors (a tiny reader for a tagged field), returning the intact field value when the nested tag matches. It does not validate the kind of the leaf, by design. A deliberately total version:
```
main(x) = readtree(x)
readtree(tree.0(v)) = readchild(v)
readtree(other)    = 0
readchild(child.0(y)) = y
readchild(other)      = 0
```
Seven written expression sites in three definitions, four heads.

| Input | E3 result W,C | Universal result W,C | E3 total rules result W,C |
|---|---|---|---|
| tree.0(child.0(7)) | 7 4,0 | 7 4,0 | 7 6,0 |
| tree.0(child.1(7)) | 0 4,0 | 0 4,0 | 0 6,0 |
| tree.0(3), tree.0(cert.1(7)) | none 3,0 each | 0 4,0 each | 0 6,0 each |
| tree.1(child.0(7)) | 0 3,0 | 0 3,0 | 0 4,0 |
| number3, empty tuple, cert.1(7), tuple | none 2,0 each | 0 3,0 each | 0 4,0 each |

Entry/subject 2 W; entering nested case reads v for 1; selected leaf or fallback reads once. No formation or metered analysis. If a body is entered but work insufficient, it refuses there. For the malformed outer subject at W=2 typed returns none successfully while universal tries fallback and stops at its before-payment work check. At W=3 universal returns default. No extra construction is required for the already admitted literals.

## Shortest honest total fallback in current fragment
For a single analysis with tests of tags, move dispatch into a unary ruled definition with one constructor head per wanted mapped alternative, a final variable head returning the desired fallback, and call it on the subject. One call Work is the direct observable surcharge relative to universal else (assuming same subject reads, same branch bodies, no extra arguments); no construction. Each ordinary operand still pays. If branch pattern includes a nested constructor, rejecting it or inspecting further is structural; actual physical reads differ. On a fixed pure literal subject known at construction, specialization can avoid the dispatcher but is not a general solution to arbitrary data. No universal minimality across all possible Loom idioms established. For a Boolean checker whose caller tests only yes, keeping none as a third rejected outcome may be entirely satisfactory; not every program requires total Boolean result. Under universal else a programmer wanting a dedicated outside test may cover every ordinal explicitly, then put outside-specific body in else, conditional on correct admission coverage. In an extensible choice this approach's ordinal list must remain aligned with its count. Ordered constructor patterns + final variable head also directly expose outside data.
