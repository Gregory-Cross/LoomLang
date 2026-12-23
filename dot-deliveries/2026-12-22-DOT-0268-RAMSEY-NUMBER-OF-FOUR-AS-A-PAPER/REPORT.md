# A finite Loom paper proof of the old bound R(4,4) ≥ 18

**PARTIAL · Author evidence only.** The classical lower bound follows by hand. Two fully funded candidate E3 programs return 1 in the ordinary-value model: each finds maximum clique size 3 in its colour. A separate unpruned check examines all 2,380 four-sets per colour and finds zero monochromatic four-sets. Both complete input documents and exact logical prices are delivered. The E3 descriptor bytes, actual admission, installed evaluator, and independent producer/receipt correspondence are not established by the named sources. Hence this is not an executed Loom proof, compiler qualification or new Ramsey theorem. The six short sections below constitute the paper; JSON and scripts are supporting evidence.

## 1. The two sentences, and why they suffice

**INFERENCE (mathematics).** Let V = {0,1,…,16}, the vertices of K17. Arithmetic in the next paragraph is modulo 17. Let S = {1,2,4,8,9,13,15,16}, the nonzero squares. For distinct u,v give uv the colour red iff v−u ∈ S, blue otherwise. Since −1 = 4² mod 17, −S = S, so this is an undirected two-colouring, with no loops or uncoloured edges. Write G_R and G_B for their two symmetric 0/1 adjacency matrices (zero diagonal). Define the closed finite sentence for c∈{R,B}:

> P_c: for every 0 ≤ a < b < d < e < 17, at least one of the six entries G_c(a,b), G_c(a,d), G_c(a,e), G_c(b,d), G_c(b,e), G_c(d,e) is zero.

P_R and P_B on the specified matrices are the **only two finite sentences** being tested. If both hold, this K17 has no monochromatic K4, so the definition of the Ramsey number R(4,4) gives R(4,4)>17, equivalently ≥18. This is deliberately the old lower bound, not a claim of equality or a search for a new bound.

**Hand proof, independent of any program.** The nonzero squares form a subgroup of index two in the multiplicative group modulo 17 (the squaring map pairs x with −x). Translation and multiplication by a nonzero square preserve red. For a putative red K4, start with any edge u,v; multiply by the inverse of its square difference v−u after translating u to zero. The edge becomes 0,1. The other two vertices must lie in S ∩ (1+S) = {2,9,16}. The positive differences between those three vertices are 7,14,7, none in S. No two of them are red-adjacent. Contradiction. Since 3∉S, multiplication by 3 is a bijection swapping the square and nonsquare cosets; it maps blue edges to red edges. A blue K4 would map to a red one. Thus P_R∧P_B. The proof uses symmetry but **neither program nor direct count below uses symmetry to omit a case**. Cliques of size 3 exist: red {0,1,2}, blue {0,3,6}. The maximum in each colour is exactly 3.

## 2. A complete unpruned candidate program

**SOURCE.** The sealed 0264 REPORT.md §3–4 gives the raw range/filter/expand/siblings enumeration and its increasing-list argument. The supplied 0265 REPORT.md §2–3 defines paper rules R0–R15. E3 `EDITION.md` §a specifies resolved sites, positive arity and a3b-pair; §b prices them. The two prior reports do not include their original JSON/tree files among this card's inputs.

**PROPOSED.** Reconstruct the simpler raw program, not the greedy colour bound. Use a tuple of 17 row-tuples of naturals; `edge` reuses ordinary indexed access. Let `nil` be the pooled `list.0(ε)` and `cons(x,p)` denote the expression `list.1(tuple(x,p))`, not a hidden primitive or call. A list analysis selects exactly the nil arm or the cons arm's bound two-field payload; head and tail below mean get(payload,0) and get(payload,1), with each occurrence separate. Conditions mean case analysis of Compare's `order` tag (0,1,2 for less,equal,greater); equality tests are not extra builtins. Bindings use let. Here is all the program, in readable notation:

```text
main(g) = let n = length(g) in
          if n > 17 then 0 else
            let best = expand(g,range(n,nil),0,0) in
            if best < 4 then 1 else 0
range(n,p) = if n = 0 then p else
              let q = sub(n,1) in range(q,cons(q,p))
edge(g,u,v) = get(get(g,u),v)
filter(g,u,p) = case p of
  nil -> nil
  cons cell -> if edge(g,u,head(cell)) = 0
               then filter(g,u,tail(cell))
               else cons(head(cell),filter(g,u,tail(cell)))
expand(g,p,k,best) = let b = if k > best then k else best in
                      siblings(g,p,k,b)
siblings(g,p,k,best) = case p of
  nil -> best
  cons cell -> let improved = expand(g,filter(g,head(cell),tail(cell)),
                                      add(k,1),best) in
               siblings(g,tail(cell),k,improved)
```

Two complete framed documents `red-start.json` and `blue-start.json` contain the same six-definition, 108-site program, distinct colour tables, one offered handle, a unique-content catalogue, positive unary top entry, declarations list/2, explicit built-in root labels, selection [main,entry,1], both grants (1,000,000) and no external interruption. `K0`/`H0` are labels, not evidence that the actual descriptor or build is installed. `model.py` writes the JSON directly; no assumed surface parser. `main` computes the finite sentence's truth as natural 1 or 0; the argument that the input is a well-formed adjacency table is external. The cap return of 0 above 17 has **no mathematical truth interpretation**. No new written shape, nullary call or primitive is required.

## 3. Proof of the answer in the 0265 calculus

**INFERENCE, conditional on 0265 A1–A6.** Apply each of the following cited rules at every written occurrence of that kind (source rule names are in §2–3 of the 0265 report):

| Obligation | Derivation |
|---|---|
| Entry and reads (R0,R1,R2) | Entry binds g; literal valid pooled values; local reads bound values freshly, even repeats. |
| Let (R3) | n, q, b and improved always obtain a value before their bodies; the body's return is forwarded. |
| Ordinary calls (R4) | All arguments are reads, Get, Sub, Add, constructor forms, or nested calls; each produces a distinct earlier paid operation at a fresh reach. No argument is a structural analysis or bare none. Pay once before transfer; nested call returns its caller-site origin. |
| Tuple and case (R5,R6) | cons builds exactly two ordered fields and list.1(payload), valid list count; both formation charges apply even on a hit. |
| Add, Sub (R7,R8) | On n>0 subtraction is n−1; k+1 is the new clique size. Both operands natural; no wrong-kind transition. |
| Compare/analysis (R9,R10) | All Compare arguments natural, hence order tags; all list subjects valid list cases. Only selected arms run; no outside-choice result and no missing arm without else. |
| Get/length (R13,R12) | The graph is square, all vertex indices < n; list cons payload has two fields. Each Get is inside; Length yields n. |
| Rules not used | R11 (ordered-rule head selection and unmatched) is not invoked; no ruled definitions. No failure/stop rule needed in successful model under named funding and capacity premises. |

**Invariant.** range(n,p) decrements n, prepending n−1, so range(n,nil) gives 0,…,n−1 in increasing order. In expand an implicit clique K has |K|=k, and the candidate list contains exactly the vertices greater than all of K and adjacent to every member of K (initially all vertices). A siblings call sees the suffix of that list still to be tried. Each head u forms clique K∪{u}; filter discards exactly the vertices not adjacent to u, preserving order. Its retained list contains the larger candidates for this unique child. Induction on increasing vertex sequences: every reached K is a clique, and every clique reaches a unique node; the empty clique is included. Every expand updates best with k. Every sibling continuation receives the best from its child, so best is the maximum witnessed size once all descendants have returned. At the root this equals the graph's maximum clique size. A clique of size ≥4 contains a 4-set. Thus the last Compare returns 1 iff P_c holds.

**Termination and funding (R14,R15).** range decreases n; filter decreases list length. For mutually recursive expand and siblings on a list of length ℓ use measure 2ℓ+1 for expand and 2ℓ for siblings. Expand to siblings decreases by one; siblings to child expand has residual length ≤ℓ−1 and so decreases by at least one; sibling continuation on tail decreases by two. Edge and all other local expressions terminate. Whole-result self calls in range, the rejecting filter arm and the sibling continuation qualify under R15; the accepting filter branch retains a pending cons, so it uses R14, not a tail jump. No actual stack limit follows. All prices are nonnegative and the finite exact pairs below fit both grants: by the 0265 funding lemma each prefix fits. This proves the conditional normal-return result in the paper calculus. A logical proof cannot confer the missing A1/A3/A5 implementation premises.

## 4. Executed desk evidence (not an installed capture)

**SOURCE/INFERENCE.** E3-b prices each entry/read/call (1,0), `get.inside` (2+bits(i),0), length (1+bits(j),bits(j)), tuple (Σh+j+1,j+1), case (h+2,2); β=bits with β(0)=1, h=β for natural and 1 for tuple/case. For binary natural widths a,b, m=max(a,b), p=β(2(a+b+2)), use Add (a+b+3(m+1)+4p,β(x+y)), Sub (2a+b+4p+2(m+1),β(max(x−y,0))), Compare (a+b+4+4p+2m·[a=b],2). Case analysis and let are structural. These are logical charges, not host time or byte sizes.

| Colour | Model ordinary content | Max clique | Visited nodes | Edge looks | Paid steps | Work W | Construction C |
|---|---:|---:|---:|---:|---:|---:|---:|
| Red | 1 | 3 | 154 | 292 | 12,111 | 34,051 | 2,046 |
| Blue | 1 | 3 | 154 | 354 | 13,351 | 37,663 | 2,170 |

**INFERENCE from run.** `model.py` walks the delivered AST, in written order, evaluates actual integer widths and records price-class counts, distinct mathematical origin assignments (4,091 red, 4,463 blue), and ordered model-paid digest. These do not establish installed cells/tickets/private evidence. The common clique histogram by size 0,1,2,3 is 1,17,68,68. `check.py` imports no model; from the candidate graph independently validates every table entry by testing existence of a square root, then tries every k-set k=0…4 via combinations, inspecting all six edges of every four-set. 2,380 quartets per colour (4,760 total), zero K4 in either. It also checks all 289 ordered pairs for complement and x↦3x colour-swap. These counts use no search tree, pruning, loop invariants or symmetry of the model. The graph condition and proof are common mathematical premises, not independent implementations of the compiler. Counts for sizes above four need not be computed: existence of one would imply a four-set.

The independent script checks both trees, catalogue uniqueness, named scopes, arities, precise branches, no direct analysis operand under the B14 shape screen, and all 19 source hashes. It derives paid row counts from n=17, Q=154, X=Q−1, L=edge looks, S=X−n. For example, each nonempty filter cell causes two graph Gets and two list Gets; each success another list Get, each nonempty sibling three more; total Gets=4L+S+3X. Every call/row count, structural count and histogram sum matches (check.log). It does not repeat the AST meter or measure independent actual prices. A first check mistakenly asserted the blue edge-look count equals red's 292. Relabeling swaps colours but does not preserve increasing-order scans; blue's actual 354 remains. The failed log is retained. Both candidate values and all proof counts remained unchanged. New wrapper and reconstructed tree explain why these prices differ from 0264's original raw run; they are not a replay of those earlier bytes.

## 5. Exactly what generalises to any table colouring

**INFERENCE.** The six definitions generalise line by line to any labelled n-vertex complete graph with a given two-colouring and n≤17 (change the explicit cap for a larger mathematical domain, then reestablish funding/capacity separately).

| Line | General statement / boundary |
|---|---|
| main Length | n is number of rows; square and 0/1 conditions are external premises. |
| main cap | Bounds this experiment; changing it does not prove physical capacity. |
| range | All labels 0…n−1 independent of colours. |
| edge | Two indexed reads implement exactly the supplied table, no modular arithmetic needed. |
| filter | Selects neighbours in that colour, preserving strictly increasing order. |
| expand | max of prior witness and current clique size; no pruning. |
| siblings | One branch per head; filter larger neighbours, recursively enumerate then advance tail with returned best. |
| final test | Exactly the all-four-sets sentence for whichever colour table was supplied. |

For any two complementary, symmetric loop-free 0/1 tables, the pair of resulting truths is equivalent to “this colouring witnesses R(4,4)>n.” Both must be 1 and admission+normal returns must be established. Neither a fuel cut nor a missing result is truth or falsehood. The Paley symmetry proof is specific to the graph; general inputs need not have it. There is no universal Ramsey bound just because the checker terminates on these inputs. The direct count is an independent result for n=17 only, not a search strategy or a large-n experiment.

## 6. Trust list and exact limits

**SOURCE.** Bound paths and digests are in INPUT_BINDINGS.json, all 19 reverified. The relevant pinned sections are E3/EDITION.md §a–g, PROGRAM-INPUT.md “The document” and its E3 section, ADD/SUB/COMPARE/TUPLE/CASE/GET/LENGTH for prices and results, LET/CALL/ANALYSIS for actual order and origins. MATCH/UNMATCHED are unused language paths, RESULT/OUTCOME/OBSERVATION distinguish actual result from a stop or checked correspondence. Prior 0264 §3–5 and 0265 §1–3 are paper evidence at their own sealed report commits. No other files were read as input.

**INFERENCE (trust chain).** (i) Trust the elementary group/counting proof and definition of Ramsey number; (ii) trust the specific mathematical colour tables, separately checked via all pairs, not the model's square-set generator alone; (iii) trust the mathematical representation invariant and R0–R15 conditional proof; (iv) for the measured price trust E3-b as the specified tariff, the candidate tree construction, the Python model, and independent aggregate checks; (v) for a claim about an actual Loom run, first discharge 0265 A1–A5: source-to-resolved-tree/reader and offer/descriptor binding, actual admitted roots/identities, implementation refinement and origin/ticket checks, physical/record/cleanup capacity and successful independent observer/producer evidence. A6 is the ordinary mathematical logic premise. `OBSERVATION.md` V3 explicitly leaves fields unchecked without checker evidence. None of (i)–(iv) substitutes for (v).

**What remains:** exact E3 descriptor and imported A04/B14 tables, installed build/admission checks, independent receipt binding, actual byte-exact ordinary run and any machine-checked proof kernel. They were not bound/available for this task; no attempt was made to use installed or private inputs. The candidate graph correctness and hand Ramsey proof are complete as mathematics; product claims are PARTIAL. Reproduce with `model.py` then `check.py` using standard-library Python under the shared cap; no compiler, novel theorem or performance claim.
