# What I would state, before the theorems were opened

PROPOSED. Read before: `Program`, `Run`, `Price`, `Admission`, `Meaning` of edition 3, and the first lines of the two commits' messages. Not read: any file of the two deliveries.

**Sites and places.** P a program; ρ a map of sites, one to one on the sites that occur in P (also the entry's); π a permutation of the places of definitions, with every call and the entry moved along. Then for every input x, allowance k and schedule σ
`Runs P σ x k o ↔ Runs (ρπP) (ρσ) x k (ρπo)`,
where ρπo has the same value, the same balances and the same steps at the same prices, each at the renamed site with the *same visit number*; a failure names the moved definition; a refusal the renamed site.
- One to one is needed for the visit numbers and for σ. For the value and the price without a schedule it isn't.

**More definitions.** P' has the definitions of P at the same places and others after them. A call from an old one goes to an old one. Same entry: the runs are the same, outcome by outcome. Another entry: `P'.value f vs = P.value f vs` for each old f.
- More declared choices change which inputs are let in, not a run.

**Choices.** γ a map of choices, one to one on those in P, in x, and on `option`, `order`, `truth`, which stay as they are. Then runs correspond, with γ applied to x, to every literal, pattern, branch and to the value that comes back. The input must be renamed too.
- The number of constructors is part of a choice. Changing it is no renaming.

**Not covered by either**, and I would say so: another order of rules, of parameters or of constructors; a changed literal; an arm more; the names of parameters and locals (they are gone already in this text); the document's own rules on names, such as length and reserved words.

**Where a wrong statement would show:** two choices made one; a choice called `order`; the input left as it was; a schedule that names an old site; two sites made one; a new definition put in front; a price that depends on a name (in edition 4: does any?).
