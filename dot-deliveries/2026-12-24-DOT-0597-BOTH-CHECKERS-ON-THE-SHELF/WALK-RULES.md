# Stage 2: source-indexed ownership and provenance

The exact source tree is expanded independently in physical occurrence
postorder. Each edge, including repeat uses of one written site,
has a separate occurrence path and each physical row is identified by
its ordinal in that tree. The candidate plan must match that independently
derived row exactly: ordered child indices, parent and position, local
binder row and binding cell, operation, literal and target, formal vector,
rule tag and binder. Independently computed lexical environment keys
are unique physical binder objects, not display names or payloads.
First representative is separately determined by written occurrence.
Thus the walk starts from source-indexed roles, not arbitrary plan roles.

At an ordinary operand read, require expected ordered child producer
role in its exact allocated cell. At local read require the source
binder identity and exact role in the independently derived binding
cell. Distinct result occurrences remain different roles even if
values equal or are interned; move a role by consuming the old holder,
not by copying arbitrary content. Frame-local let/branch/rule slots
carry precise binder row and alternative/position. A join maps the
edge-specific valid result role to the common carrier port; unreachable
refusal/failure paths have no result. For a self-tail or cross-tail,
consume the exact ordered argument roles, discharge old formals and
active binders, require the remaining frame empty, and establish
target's parameter-role map under next-relative activation renaming.
This proves local cell typing under helper contracts, not actual
numeric commit or formation ordinals, fresh dynamic activation, creator
continuation, or retained paid prefix. The actual helper semantics
must maintain those invariants; failure/stop cleanup is a fixed
template but detailed stopped helper state is not independently
verified here. Each finite body/branch is visited without call
unfolding; per-frame back edge closes on the invariant. Physical
canonical choices need not be necessary for semantic equivalence.
Body ordering alone can vary with the same complete prototypes and
all exact definitions; source plan is still verified.
