# Independent table-only reader (0481)

**Input boundary:** Read GATE-TABLE.md only. The cited numbers and descriptions below are SOURCE *from that inventory*, not independently checked against C sources. No patch, checker, source, or trial result was inspected by this reader.

## Discriminating conditions

| Table location | Reader finding |
|---|---|
| runtime 1751–53 | The maximum count of 8,000,001 is explicitly absent from the stated checker counterpart. The table gives no implication from nonzero capacity to that cap, and no relation between capacity and count. |
| runtime 1768–78 | A generic row/profile check is not enough to establish the identified analysis-profile restriction; the table does not spell out which precise predicate is missing. |
| runtime 1800–05 | Parent/position correctness and root recognition alone do not exclude a second contiguous row of the same definition after a zero-parent root. A definition/interval uniqueness invariant could imply the restriction, but the table expressly says the check is absent and does not exhibit that implication. |
| analysis 172–76, 182–86 | Cell 0 is reserved in at least two contexts, including calls to a definition, not just entry. An in-range choice/cell index is not a sufficient substitute. |
| rules 198–210 | Tag equality and bounds do not by themselves establish the strict increase of named cells, nameless-cell depth positivity, or existence of at least one unrestricted head. These are independently stated conditions. Sentinel equality is not equivalent to unrestricted-head existence. |
| grammar/CLI | C parsing and image construction must preserve numeric identities, head/tag order, label usage and prologue rules; CLI lifetime is not a structural image invariant. A well-formed abstract image does not establish these stages' correctness. |

## Small separating candidates (INFERENCE; not executed)

1. **Unrestricted-head witness.** Take a nonentry rules definition with a single alternative and valid restricted head (valid nonempty named tag path, legal choice and alternative number, correctly ordered cell indices, correct trailing sentinel). Make all heads restricted, leaving everything else unchanged. If all the stated counterpart checks are the only checks in force, the unrestricted-head existence test rejects the candidate independently. Control: change exactly that head to an unrestricted head. This is minimal in head count, but the table does not establish whether a complete one-alternative rules image can be constructed with that tag path; therefore this is a targeted schematic test, not a claimed accepted image or a claimed runtime reproducer.

2. **Cell 0 witness.** Starting from a valid ANALYSIS row in a definition that is also the destination of a call, choose its arm/cell at reserved 0 while preserving choice counts and legal names. Control: move the reservation-sensitive cell to the first legal nonzero cell, changing references consistently. This separates the cited reservation predicate from a simple bound check, *if* the other structural/semantic constraints admit the mutated row. The table does not define that full schema.

3. **Count cap boundary.** A structurally valid image with 8,000,002 rows would fail the runtime's explicit count test. This is the smallest count over that ceiling, not a smallest practical image to build. An integer-payload/model test alone would only exercise the bound, not prove a realizable checker-accepted image.

## Boundaries of any claim

SOURCE (inventory): legacy branches are excluded; choice faults/report-only excluded; external sink, offer fields, exact declaration order, schedule, catalogue and root walk/admission remain runtime checks. An image certificate cannot assert that every offer is admitted or installed. In particular a valid image paired with a scheduled structural site could still refuse. The table supplies neither declaration ordering algorithm nor exact schedule and catalogue validation premises.

INFERENCE: The rest of the rows marked covered may be correct, but short counterpart names cannot establish logical implication in either direction, exact rejection ordering, the spelling/byte-level correspondence between C grammar and image, or absence of new gaps in an amended checker. Full evidence would require the previously excluded source/implementation checks by another seat. Keep an inventory of runtime-only/excluded categories distinct from any repaired image predicate, and use at least one unchanged valid control plus one localized negative candidate per claimed independently repaired condition.

