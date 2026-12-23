# A1 · Optional canonical answer table (PROPOSED, not E3)
A1 is a new bought public observation; unchanged E3 retains expanded results and all private accesses.
An A1 answer is the ordered visible value tree: natural magnitude, ordered tuple fields, or choice spelling, alternative and payload.
Preserve exact scalar spelling, never Unicode-normalize; this is not equality of hidden resolved tag descriptors or values' provenance.
Keep return, failure (including definition name and ordered arguments), cut, and pre-entry distinct in the outer observation.
On return use one root; on failure use the ordered one-per-argument roots, not a newly synthesized tuple. No table for a cut or pre-entry. The table is made after the last Commit, asks for neither work nor construction, and so changes no pair and no stop.
For finite acyclic values write ["A1",tags,rows,roots].
Row/Tag IDs are zero-based natural integers.
A natural row is ["n",s], s the minimal nonempty ASCII decimal digit string, zero written "0".
A tuple row is ["t",[child IDs in order]], including repeated IDs and empty list.
A case row is ["c",tag ID,payload ID]; a tag row is [exact visible choice name, decimal alternative string as above].
Visit ordered roots left to right, then each node's children left to right, completing a node after its children.
Use an exact typed key of the completed child IDs and natural digits or tag/payload; assign a row the next ID only at its first complete distinct key.
Assign each tag its next ID on the first completed case that uses it; physical sharing is not part of the key. In a run compare choices by their resolved numbers, not by the bytes of their names.
Every child ID is less than its row; an already completed memory node can reuse its assigned row.
No duplicate equal rows, duplicate tags, unused rows or tags, alternate topological numbering, dangling or cyclic edges are legal.
Compact UTF-8 JSON arrays, canonical minimal integer ID numerals, no BOM/whitespace except one final LF.
Strings are scalar values U+0020 and above, no surrogate; escape only quote/backslash; preserve E3 choice-name restrictions.
A reader checks envelope, row types/arity, names, canonical digits and reference domains, then recomputes ordered canonical numbering. There is at least one root: exactly one for a return, and for a failure as many as the definition has parameters. With the start at hand it also refuses a choice that the program doesn't have or an alternative not below its count.
Reject unless re-encoding gives the exact offered bytes, including LF; do not silently normalize.
A part is reached by a root position then zero-based ordered tuple slots (case payload is slot 0); natural has no child.
Full unfolding produces the old visible tree but may exceed a separately stated physical expansion bound; report incomplete then, never false return.
This table witnesses content only. It does not attest actual repeated reads, tickets, paid origins, matching decisions or physical delivery.
PROPOSED choice for the projection: list its accesses once for each body reached, at the first time it is reached, header first, then each slot followed by the accesses of a body not yet reached; a failure argument marks the bodies first reached from it. Any other compressed private event/frame observation needs its own accepted replay rule and preservation of every occurrence and order.
