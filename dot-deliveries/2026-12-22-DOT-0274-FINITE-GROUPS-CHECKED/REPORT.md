# 0274 — finite group checking by a verified generating set

**PARTIAL · Author evidence.** The mathematical shortcut is proved for an arbitrary finite closed table with verified two-sided identity and generation witnesses, without presupposing associativity. A complete proposed E3 program, two complete candidate JSON starts, finite independent oracles and exact logical tariffs are included. All 143 frozen cases, both hinted and full-middle arms (286 model runs), agreed with the textual full-triple oracle and a separately written check; all return witnesses checked. Two further separately identified model runs furnish exact grants for the requested S3 starts. No paid-event cap reached. All 14 group isomorphism-class representatives through order 8 passed. The group panel used 883 versus 3,624 associativity triples, 406,358 versus 1,123,617 work and 22,701 versus 58,659 construction. Actual E3 descriptor binding, reader/admission, installed evaluator, native execution, physical capacity and record-byte correspondence are NOT RUN (not available/authorized from the bound inputs). This is candidate source and conditional proof, not installation or release evidence.

## 1. Shorter associativity test

**INFERENCE.** Let X be finite nonempty, with everywhere defined product *: X×X→X. Let e be its verified two-sided identity. Define the middle nucleus
N = {a∈X : ∀ x,z∈X, (x*a)*z = x*(a*z)}.
Clearly e∈N. If a,b∈N, for all x,z,

((x*(a*b))*z) = (((x*a)*b)*z) = ((x*a)*(b*z))
              = x*(a*(b*z)) = x*((a*b)*z).

Use respectively the checked middle a, b, a, b (some in reverse). So a*b∈N without assuming global associativity. Given a list G of g carrier elements, suppose every v has a finite word t_0,…,t_(ℓ−1) of indices into G, with r_0=e, r_(k+1)=r_k*G[t_k], and r_ℓ=v. The parentheses are explicitly successive right multiplications. Check n² triples for every middle G[j]. Then G⊆N and induction on k gives r_k∈N. Each vertex is an endpoint, so N=X and associativity holds. Conversely an associative table passes every such check. With a two-sided identity and inverses this is precisely the group axioms. Inverses are not needed for the nucleus lemma.

Merely trusting a supplied G is unsound: any two-sided identity passes the middle test. On {0,1,2}, rows (0,1,2), (1,0,0), (2,0,2), e=0, middle 0 always passes, yet (1*1)*2=2 and 1*(1*2)=1 disagree. No word using 0 alone reaches 1. The generation test is indispensable.

To obtain hints off-program on a closed table with known identity, use breadth-first reachability from e by right multiplication with G. Retain a shortest word for each reached vertex; append the least not-reached vertex and repeat until all reached. Adding it strictly increases reachability, so g≤n. Any shortest word has length ≤n−1 since a repeated vertex allows removal of the intervening cycle. The producer may be replaced: only its certificate is trusted. This report proves a finite checker, not a claim about a general solver. The E3 program accepts valid generation witnesses in its input, or falls back to all triples; neither an absent nor a wrong hint indicts the table.

## 2. Input and deterministic result

**PROPOSED.** Unary input is exactly tuple(T,G,P), where T is a nonempty ordered tuple of n rows, each a tuple of n naturals in [0,n). G is a tuple of carrier labels of length ≤n (duplicates harmless); P has n words, each a tuple of <n indices into G, word v proving endpoint v. For a checker accepting only T, the ordinary adapter supplies (T,ε,ε), invoking fallback. Malformed outer package or table is a distinct verdict. Malformed/absent hints are simply ignored. No extra kind primitive: Length on wrong kind returns none; Compare on non-natural returns none; the all-variable ordered rule fallback of equal_order and less_order returns false for that subject.

Declare answer/5 and list/2 with existing truth/2, order/3, option/2. Dynamic lists use list.0(ε), list.1(tuple(head,tail)). Return:
- answer.0(tuple(e,inverses)): known two-sided unit e and inverses in descending carrier-label order.
- answer.1(tuple(code,...)): malformed. Code 0 payload (0,length-or-none): outer value not triple. Code 1 (1,length-or-none): table not nonempty tuple. Code 2 (2,i,length-or-none): row i wrong shape or length. Code 3 (3,i,j,observed-value): cell wrong kind or out of range.
- answer.2(tuple(bad-list)): no unit. One failed equation per candidate e, with witness triple (e,x,side), side 0=T[e,x]≠x, side 1=T[x,e]≠x. Descending candidate order.
- answer.3(tuple(x)): identity exists but no two-sided inverse for x. The witness is x; verify by checking all n y against the unique identity, not by one failed product.
- answer.4(tuple(i,m,h,L,R)): L=T[T[i,m],h]≠T[i,T[m,h]]=R, concrete associativity failure.

All are normal returned values of the logical program under sufficient grants and the qualified premises below. Document-level refusals, host/storage failures and cuts do not imply a mathematical verdict.

## 3. Complete program, proof and orders

**SOURCE.** compiler/m2/editions/E3/EDITION.md E3-a gives site grammar and entry, E3-b exact price rows, E3-c call origins/matching, E3-d live-operand check, E3-e observer rules. reference/ocaml/PROGRAM-INPUT.md, “The document”, “E3 case formation and comparison”, provides fields, catalogue, resolved sites and distinct call assignments. docs/spec/evaluator/{COMPARE,GET,LENGTH,TUPLE,CASE,ADD,MATCH,CALL,LET}.md give the operation rules. E3 supersedes earlier profile-specific constraints. Prior 0265 REPORT §§1–3 gives paper rules A1–A6, R0–R15, not actual implementation correspondence.

**PROPOSED.** program.py defines all 15 definitions and expands each expression into fresh resolved E3 sites. Both START JSONs contain the whole expanded program (13 plain definitions, two ordered ruled definitions, 542 sites, 56 call sites). No undefined helper or unpaid loop, fixed arity tuple construction and a linked list for variable-length witnesses. equal_order and less_order match the known order constructor then an all-variable fallback. Self recursive loop calls are whole-result through selected continuation/let body; rows/cells are mutual ordinary calls, not assumed cross-definition tail jumps. All actual call argument roots directly produce paid events, no direct analysis or let-forwarded origin. The annotations in program.py identify shapes.

**INFERENCE conditional on 0265 A1–A6.** R1/R2 fresh literal/local reads, R12 length, R13 get, R9 compare, R11 earliest matching head, R5/R6 tuple/case, R3 structural let, R10 structural truth selection, R7 natural Add, R4 ordered positive-arity calls justify the expressions. R8 not reached. Every call position has a fresh paid origin (including aliases); a nested call forwards its own caller Commit, not the body's last payment. The logical model checks origin distinctness and no reuse. Actual cell/ticket/record checks remain A3/A4. All tests that inspect potentially wrong-kind values first use comparison's explicit false fallback, not an unhandled wrong-choice case analysis.

Function invariants and variants for R14/R15:
- entry/begin validate package arity and n>0 observed from actual table length.
- rows/cells: all earlier rows pass shape/range; within row i, first j entries are naturals <n. A bad length or cell returns its concrete observation. At row completion increment i, at all rows closure holds. Lexicographically remaining rows, phase and remaining cells strictly decrease in the mutual component (rows head precedes cells; then cells advance j or next row).
- unit(T,…,e,x,b): b contains one failure per earlier candidate e; earlier x for current candidate passed both equations. On first failure append witness and advance candidate, on x=n a genuine unit is established. If e=n, every candidate refuted. Variant (n−e,n−x). Identity is unique since e*f=e=f for two units.
- inverse: known unit, accumulated inverse list certified for earlier x; all earlier y tried and failed for current x. Success cons y and moves to x+1, failure advances y; y=n proves no inverse, x=n establishes all inverses. Variant (n−x,n−y).
- hint/gens/paths/word: require natural g≤n, P length n, all G entries range checked. At gens i first i passed, variant g−i. At paths i earlier words reached endpoints; word has cursor p and accumulated cur exactly specified left-nested product from e. Range check index before multiplying; p increases, variant z−p, paths variant n−i. Word length z<n. All incorrect hints return only false. choose uses G iff whole certificate passed, otherwise full set.
- assoc: before current triple all earlier selected triples passed, middle chooses G[j] or j; h advances, resets as i advances, finally as j advances. Variant (count−j,n−i,n−h). On mismatch both products are directly computed from validated table; on completion use §1 theorem or full check and only then return group.

Every table lookup that can affect correctness is safe by the prior shape/range and hint tests. All variants are natural well-founded with finite input bounds, independent of truth of associativity; helper calls are either finite direct expressions or terminate separately by their variants before continuation. R14 supplies total-return contracts, R15 whole-result self recursion; R0 charges top entry once. The funding lemma of 0265 ensures exactly summed logical pair under sufficient grants, A1–A6 (valid admission, correct source-level events/assignment, no physical interruption and qualified capacity/storage/evidence). Deterministic scan/rule order means exactly one answer, including malformed cases. This does not bind actual executable or record bytes.

## 4. Exact price recurrence and asymptotic comparison

**SOURCE.** E3-b and 0265 R1–R13: β(x)=max(1,bit_length(x)), operand widths a,b, m=max(a,b), p=β(2(a+b+2)), h(x)=β(x) for natural else 1. Add W=a+b+3(m+1)+4p, C=β(x+y). Compare naturals W=a+b+4+4p+2m*[a=b], C=2; compare wrong-kind W=h(x)+h(y)+1,C=0. Get inside (2+β(i),0), outside/wrong kind (h(t)+h(i)+1,0). Length tuple arity d (1+β(d),β(d)), wrong kind (h(t)+1,0). Tuple j fields (∑h(x_i)+j+1,j+1); Case (h(payload)+2,2); entry/read/call (1,0); chosen analysis, let, match-head selection structural. These count logical tariff, not host time.

Exact paired formula: sum ordered child costs and the site's row if paid, then selected branch/callee-body cost. R4 adds child args + (1,0) + called body; R3/R10 sum initializer/subject and the chosen body only. This computable exact recurrence is implemented on the expanded AST in model.py; exact row totals and activations are in RUNS-*.jsonl. W is not simply a scalar depending only on n,g: e position, inverse locations, widths, and word lengths matter.

**INFERENCE.** Successful group table with valid hints: n²g triples vs n³ with empty hints; each triple computes 4 products via 8 get rows and compares L,R, with charged loops, call and operand reads as written. Hinted middle adds a get. Shape at most n+1 row and n(n+1) cell activations; unit≤n²+1, inverse≤n²+1; generator scan≤g+1, paths≤n+1, word activations ∑(ℓ_v+1)≤n²; four entry/begin/choose/hint. assoc has exactly g(n²+n+1)+1 activations plus n²g middle calls. Sum non-equality-helper activations K≤4n²+3n+10+g(2n²+n+2). For empty hints a sharper K_full=3n²+2n+8+n(2n²+n+1), or conservative K(n,n). For invalid hint prefix within screened lengths use n in place of g after fallback; otherwise actual oversized/malformed header widths are needed, not a claim by n alone.

For well-shaped valid or empty hints B=β(max(3,n)), P=β(4B+4), per paid row work≤5B+6+4P, construction≤max(B,6) (longest formed tuple has 5 slots). Largest definition 95 sites, each visited at most once/activation; helper compare bodies add at most one paid literal per helper call beyond paid caller site. E(n,g)=1+190K(n,g) bounds paid events including top entry. Multiplying E by per-row bounds gives sufficient pair, replacing K by K_full for empty hints. These deliberately loose bounds are O((n²g+n²)log n) vs O(n³ log n); exact prices by recurrence much smaller. Neither covers host time/peak memory/hint producer. Non-groups may stop early, and hint work can overwhelm savings.

## 5. Every group through order 8 and finite data

**INFERENCE.** One representative of each isomorphism class (not each labelling). Lagrange via equal-size cosets. For prime p dividing |X|, cyclic rotation of p-tuples with product e preserves that set (rotation conjugates product); there are |X|^(p−1) tuples. Nonconstant orbits have p members, so the number of constants a^p=e is divisible by p and includes e, hence some a≠e has order p. Prime-order groups therefore cyclic. Order4: if no order4, all nonidentity involutions and (xy)^−1=yx=xy give C2². Order6: choose a of order3 and b of order2; <a> index2 normal, b conjugates a to a or inverse, unique normal forms a^i b^j give C6 or S3. Order8: cyclic if order8; if every nontrivial element has order2, abelian elementary C2³ by adjoining independent involutions. Else choose a order4 and b outside <a>, normal by index2. Conjugation by b fixes/inverts a, b²=a^k. If fixes, k even (odd gives order8); replace b by ab if k=2 to obtain outside involution, giving C4×C2. If inverts, b² commutes with b so k even; k=0 gives D8, k=2 Q8. The normal forms enumerate all eight and determine multiplication. Distinguish these groups by order, commutation and involution counts. Include trivial C1. Thus 14 representatives are justified, and constructors directly generate their normal form tables; all pass independent checks.

| Group |n|g|Triple tests hinted/full|W hinted/full|C hinted/full|
|---|---:|---:|---:|---:|---:|
|C1|1|0|0/1|1161/1354|81/89|
|C2|2|1|4/8|3612/4182|230/260|
|C3|3|1|9/27|6568/10516|399/607|
|C4|4|1|16/64|10538/21714|637/1237|
|C5|5|1|25/125|15801/40619|927/2208|
|C6|6|1|36/216|22163/68380|1273/3602|
|C7|7|1|49/343|29624/106719|1675/5497|
|C8|8|1|64/512|38054/155955|2164/8064|
|V4|4|2|32/64|14681/21719|862/1237|
|S3|6|2|72/216|31269/68447|1739/3602|
|C4×C2|8|2|128/512|53904/156000|2970/8064|
|C2³|8|3|192/512|71405/156012|3832/8064|
|D8|8|2|128/512|53789/156000|2956/8064|
|Q8|8|2|128/512|53789/156000|2956/8064|
|Total|||883/3624|406358/1123617|22701/58659|

The 100 uniform random small tables use seed274, n=1..8 and entries drawn independently (not a random-group sampler); 17 groups. Twenty labelled instances based on group constructors n≥2 retain original hints and change a single entry to another in-range value; all non-groups. Nine explicit malformed/hint controls include empty, ragged, range, wrong-kind table/row/cell/outer, bad word and bad generator kind; last two still groups.

| Panel |cases|groups|W hinted/full|C hinted/full|paid hinted/full|triples hinted/full|
|---|---:|---:|---:|---:|---:|---:|
| group reps |14|14|406358/1123617|22701/58659|97319/266116|883/3624|
| random |100|17|451799/455834|31742/31922|100566/101517|8/31|
| changed |20|0|263974/241030|16323/14933|59940/53843|200/236|
| controls |9|2|92595/92289|5036/5019|22663/22579|280/280|

All results match an independent textbook test of identity, inverse and all triples, and the returned witnesses replay against actual table entries. check_packet.py independently checks Latin rows/columns, all triples and identities/inverses for all 143, and verifies actual logical price subtotals. On the 14 groups the hint arm saves work; changed-table cohort costs more despite fewer triple tests, because obsolete hint validation and different early stopping can cost. This is bounded evidence, no timing/universal saving claim.

## 6. Two explicit candidate starts

START-S3.json uses lexicographic permutations, product x∘y(i)=x(y(i)), identity0, two generation hints. Inverses descending 5..0 are (5,3,4,2,1,0). Return answer.0, logical pair (31269,1739), 7602 paid, 72 triples. START-S3-ONE-ENTRY.json changes T[1,1] from0 to1; unit still exists, inverse missing for label1. Return answer.3(tuple(1)), pair (7233,445), 1563 paid, 0 triples. Each document supplies exactly its model-derived grant and top-entry selected visit1 (debit (1,0), available (W−1,C)). Full normalized expected values and row totals in START-ANSWERS.json. Context build/program/etc. are candidate labels, not verified installed bindings. Compact UTF-8 and one final LF. The two docs have 26 unique catalogue entries, 542 tree sites, 56 call sites, 13 plain + 2 ruled definitions, max 95 sites/definition. Static audit covers catalogue uniqueness/cycles, scope/arity/tree, complete arms, direct paid origin roots, and B14 live operand prohibition.

## 7. Acquisition and scope

**SOURCE.** All 18 public inputs in INPUT_BINDINGS.json acquired as hash-verified blobs at specified full public commits using git cat-file blob in separate cloud scratch. Each was rehashed before use. No unlisted files, private inputs or external literature. E3 edition is proposed, not an installed gate. 0265 A1/A3/A4/A5 and physical/canonical wire conditions remain independent. No actual descriptor.json bytes in card; the digest quoted in EDITION.md is carried as candidate metadata only.

FREEZE.md fixed the panel before generation and model run. The supplemental two exact-start model executions are outside the 286 scored runs (288 actual models including demonstration starts); explicit deviation from the panel count, not appended scoring rows. No model exceeded 4,000,000 paid event bound and no run was killed for memory. All checks serialized under 1 GiB virtual memory. Reproduction commands and actual versions in COMMANDS.txt. Programs are author model only, no repo imports or native/installed execution. NOT RUN: actual E3 reader, independently bound descriptor/admission, carrier ticket/record-wire and physical storage/capacity checks, compiled programs and evaluator. Independent reviewer should run both complete docs in its admitted environment and inspect proof, not infer release qualification from this packet.
