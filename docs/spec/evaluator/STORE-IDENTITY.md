# Store and content identity, actual dependency references

**Words used here.** A *store* is a finite map from identities to records. A *record* is a finite tuple of fields. A *reference* is a field value that names another identity. A *profile* is a pair (canonical form K, hash function H), so the digest of a record is H(K(record)). A *digest* is an element of a fixed finite set of labels; equal digests are not a proof of equal records. A *lookup map* is a finite partial function from keys to entries; if a key is not in its domain, the map is evidence that the entry is absent. *Identity* is an equivalence on records, written ≡. A *dependency reference* of a record is a reference in it; the *transitive references* are the least set closed under taking references. A *judgment* (J) is a derivation from stated premises; no evaluator runs. Loom has no types: we say sort, theory, model and carrier.

**Scope.** Read resolved nodes and their dependency references under the named profile.

**SOURCE · Batch 18 standing.** S-A (b), S-B (a), S-C (a), S-D (a) and S-E (b) are the owner’s readings for this paper trial. The row 07 disposition applies within R-S2. Group equality leaves cross-order member identity open.

## Governing clauses

- **SOURCE L01 [decided].** "A declared symbol is identified by its declaration, a defined symbol by its content, a term by its structure with binders made nameless." **[proposed]** "Hash-bearing identities and references are qualified by their exact canonical/hash profile; replacing it needs explicit new evidence or reviewed migration".
- **SOURCE L17 [decided].** "By default the id of a declared symbol is its theory's id with its position in the theory; names are metadata." Open: "identity across versions of a theory."
- **SOURCE L33, L18 [proposed].** "A theory's id is made from its content, not assigned". "Two declarations may share a display name at record level and stay distinct by position; explicit references identify which is meant." "No position is promised stable across versions." L19 [open]: which content a theory id is made from, and whether reordering changes it; and "the device keeping a theory's id and its declared symbols' ids from resting on each other".
- **SOURCE L34 [proposed].** "The identities of the symbols a theory's declarations mention are part of those declarations' content."
- **SOURCE L20 [proposed].** AppId = (id(F_d), ⟨id(S_1),…,id(S_j)⟩, ⟨i_1,…,i_m⟩); "Index terms are compared as written".
- **SOURCE L21 [proposed].** A recursive group is hashed together, "each member written as its position in the group". [open] the bytes hashed.
- **SOURCE L29 [decided].** "Where two hashes agree and both contents are in hand, the contents are compared: a collision is a refusal, never a merge. Where only a hash is in hand … it is trusted, by name, that the named hash function gave no collision among the items cited."
- **SOURCE F1.** "That equal digests imply equal bytes is the premise CR(H) (collision resistance), not a theorem." F3 leaves the operational store rule open.

## Rule

**PROPOSED · R-S1 Reads.** The start names a profile P, an ordered list of offered keys, a complete lookup map and a selected key with its visit. Read the offered keys in list order. The *k*-th occurrence of a key is its visit *k*. Results are assigned once every offered key has been read. Each read gives exactly one of these results:

| Result | When | Identity established |
|---|---|---|
| absent | the key is not in the map's domain | none; no other key is consulted and no name is searched |
| profile refused | the entry's profile ≠ P and no migration evidence is supplied (L01, L16) | none under P |
| collision refused | the entry's digest equals the digest of another offered read under P, both contents are in hand, and the contents differ (L29). Every read in that collision takes this result, whatever the read order | none for any read in the collision; no content replaces another and none is merged |
| digest only | the entry has a digest and no record reference | equality with the cited read that has the same digest holds under the named premise CR(H) over the items cited (L29 "trusted, by name"); no content references |
| resolved | otherwise | the identity of the referenced record, as below |

**PROPOSED · R-S2 Identity of a resolved record.** All of these are taken under P. Comparison is by logical field content, with digests treated as opaque labels.
- Declared symbol: the pair (its theory's identity, its position). The display name is not part of the identity.
- Defined or evaluated symbol: its content, meaning signature, body or rule, and checked-action description. Whether a display name is part of a defined symbol's content is an open record field; this trial excludes it (PROPOSED). This content is written with referenced identities, not keys.
- Node: its structure, with each referenced node replaced by that node's identity. Two nodes with equal structure are one node (L01). Key spelling never gives equality.
- Application of a family: AppId as in L20. Sort arguments and index nodes are kept in their written order.
- Recursive group: the ordered list of members, in the supplied order. Each in-group reference is written as the referenced member's position in that list (L21). Compare the ordered, position-written member contents to decide group equality even when individual member identity across the two orders remains unestablished. L21's bytes stay open.
- Theory: its content in supplied declaration order. A reorder is a different theory; equal content in equal order is one theory. How a theory's id and its declared symbols' ids avoid resting on each other is open (L19); no comparison here needs that device, because each is decided by declaration order.

**PROPOSED · R-S3 Dependency references.** The outgoing edges of a record are exactly the fields in this table, read in the order given; within a list-valued field, its elements are read in supplied order. A null slot names no identity. The table exhausts the outgoing-edge fields.

| Record kind | Outgoing edges, in order | Fields that are not edges |
|---|---|---|
| Theory | declarations, then definitions | none other |
| Declared symbol | parameters, result, references (its explicit declaration references) | theory and position (its address under R-S2, not a reference), name, kind, literal values |
| Defined symbol | parameters, result, body | name |
| Evaluated symbol | parameters, result, body, then the fields of its checked action in supplied order: arguments, build, body, result check, literal check | name |
| Node: literal | sort | value, width |
| Node: local | none | index |
| Node: call | symbol, then arguments | none other |
| Node: tuple | fields | none other |
| Node: case | choice, then payload | ordinal |
| Node: let | initializer, then body | none other |
| Built-in choice | none | count, field arities |
| Application of a family | family, then sort arguments, then indices | none other |
| Recursive group | members | none other |
| Dependency record | references | name, kind, role, time |

- The *direct references* (occurrence list) of a resolved record are the values of its edges, one element per occurrence, in table order, with repeats kept. A sort that is both a parameter and the result occurs twice; an evaluated symbol's body occurs once as the symbol's body and once in its checked action. Each element is the identity named; Provenance keeps the presented key beside it.
- The *transitive references* (closure) are listed by a depth-first walk over identities. Start with the resolved record marked reached. Visit its direct references in order. On reaching an identity not yet reached, list it, mark it reached, and visit its own direct references in order before continuing. An identity already reached is not listed again. The resolved record itself is never listed in its own closure, even where a cycle leads back to it.
- Every identity-valued field in R-S2's content of a record is an edge here, except a declared symbol's theory coordinate, which is its address. A display name never adds a reference.

**PROPOSED · R-S4 Relations.** For the selected read, report its relation to each other offered read: same identity, distinct, or not established (with the reason). A repeated offer of one key has one identity at several visits, so the identity is counted once and its occurrences are counted separately (L01, L02).

**PROPOSED · R-S5 Interruption.** A supplied interruption before the selected read stops the judgment at that boundary. The record is incomplete: it names the read at which it stopped, gives the reached prefix of reads and the retained offers. It supplies no result and no charge.

## Observers

- **Record.** The offered keys in order. For each read: its result and, if resolved, its identity. For the selected read: its result, identity and relations (R-S4).
- **Provenance.** Adds the profile (K, H), the exact declaration (theory, position) or content, the named premise CR(H) where a digest-only read is used, and, for every resolved read, both the direct references (occurrence list) and the transitive references (closure) of R-S3. Neither list stands for the other.

A store read is a judgment and spends no execution grant.

## Where the numbers and limits come from

- Visit numbering starts at 1, as in the inputs. Changing the base changes labels only.
- The order of the depth-first walk is a convention, which R-S3 fixes. Another order changes the listed order of transitive references, not their set.
- The theory coordinate of a declared symbol is its address, so it is not an edge; otherwise every declaration would reach its whole theory.
- Results are assigned after all reads so that read order never decides identity.
- No price is introduced. A store read is a judgment, so no execution grant is spent.
