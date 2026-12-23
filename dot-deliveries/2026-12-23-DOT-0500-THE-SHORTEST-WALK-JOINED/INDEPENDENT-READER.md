# 0500 independent statement-only reader

**Disposition: conditional mathematical theorem valid provided one aggregation implication is explicit; otherwise the seven-premise paraphrase leaves a logical gap.** This review uses only the supplied final statement. No Shelf source, definitions, proofs, results or compiled code inspected.

Let G be the graph decoded from typed certificate q, with source s, target t, edge weights interpreted as exact signed numbers, masks S,T, and exact potential P. The first five named premises transport the specified successful `checkBody` computation through dispatch/finite to the endpoint masks, an `edgesFinite yes` result and a `boundedWalk` triple. Under their intended common-data interpretation, the endpoint masks give S(s), T(t), and the return gap a−b equals P(t)−P(s), with the indexed path cost equal to this same gap. The seventh premise makes the indexed path a genuine directed edge-list walk with its cost the signed sum of those actual edges.

The sixth premise supplies an implication from a local **true** `finiteEdge` computation to forward/backward closure and the potential inequality for that edge. To use it, one additionally needs the following aggregation implication (either an explicit premise or a previously derived consequence of the actual meaning of `edgesFinite`):

```
edgesFinite(q) Computes yes
  => for every actual input edge e of G,
       finiteEdge(q,e) Computes true.
```

This must mean the same q and the same graph/edge positions, including parallel edges. Merely saying `finiteEdge` computes a Boolean for each input edge does not say that its Boolean is true. Merely naming `edgesFinite yes` does not, as a statement about a helper return, supply the displayed aggregation implication unless its meaning is defined to do so.

## Small separating interpretation if aggregation is not provided

Take s != t, two actual parallel edges e5 and e0 from s to t with weights 5 and 0; S=T={s,t}; P(s)=0, P(t)=5. The submitted indexed path is [e5], return a=5, b=0. Thus endpoint masks hold, the path is valid and its cost equals the gap 5. Give the local Boolean true on e5 and false on e0. The implication true => closure plus inequality holds for e5, and vacuously for e0; all edges have a Boolean. Assign the aggregate helper `edgesFinite` a yes computation despite the false local check; nothing in the literal supplied list states that this is forbidden. The remaining success/dispatch/finite and bounded-walk implications can hold as stated. Yet the competing path [e0] costs 0<5. This is a counterinterpretation of the paraphrased premises with an unconstrained aggregate helper, **not** an actual source-level Shelf counterexample: if its fixed encoded definition/established lemma already forces every local Boolean true on `edgesFinite yes`, this interpretation violates that definition and is not a counterexample in the intended system. The needed definition or lemma cannot be verified in a statement-only review.

## Proof once aggregation is supplied

By the aggregation implication and local true-check theorem, every input edge has the asserted closure consequences and potential inequality whenever both endpoints lie in S∩T. Take an arbitrary finite directed competitor walk from s to t with vertices v0=s,...,vn=t and actual edges e1,...,en. Forward induction from S(s) puts all v_i in S; reverse induction from T(t) puts all v_i in T. For each actual edge e_i therefore P(v_i)−P(v_(i−1)) ≤ w(e_i). Summing gives

```
a−b = P(t)−P(s) ≤ sum_i w(e_i) = cost(other).
```

The supplied seventh premise and equality of the submitted path cost to the gap prove the other two advertised conclusions. Empty walks when s=t, repeated edges, self-loops and parallel edges need no extra restriction. An on-path negative cycle would violate the potential inequalities under summation; off-path ones are immaterial. No counterexample satisfies the strengthened common-data premises.

## Dependencies and precision

- The dispatch and finite bridge premises must carry the same original typed encoded q, graph, endpoints, masks, potential, and particular returned (a,b)/indexed path. Otherwise the gap computed for one graph says nothing about a path in another graph. I take that indexing agreement to be the intended meaning of the supplied phrases, but it should be visible in formal binders.
- `a−b` must be signed subtraction after decoding a,b (not truncated natural subtraction); all local inequalities, path accumulation and potential differences must live in the same ordered additive group, without machine overflow. The supplied expression and mention of exact signed weights suggest this intent.
- The local theorem must cover each actual graph edge, not just distinct endpoints, and the walk theorem must preserve ordered index/weight correspondence.
- No claim is made that any of the named semantic implications is implemented or proved. The theorem is conditional, as stated, and does not establish acceptance/termination, completeness, negative/no-path behavior or a particular machine run.

Suggested minimal clarification: state that a successful finite `edgesFinite` computation certifies a true local `finiteEdge` computation at every edge position, or name the already-proved aggregation lemma/definition that entails this. Then the mathematical statement has a direct proof under the listed hypotheses.
