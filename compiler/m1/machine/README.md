# Comparing an M1 executable and launching the checked child

An image is a finite array of file bytes and a prescribed array of memory bytes. A relative virtual address (RVA) is an index in the memory array. A relocation gives a position, width and address expression. An import names a function supplied by another image. A receipt records the inputs, observations and outcome of a check.

## Inputs

The caller supplies the approved SHA-256 of a plan separately from the plan file. The plan binds the executable, build record, generated and trusted objects, public symbols, compiler and linker arguments, decoder and companion, allowed imports and installed dependency files. The build record binds the original C, preserved compiler assembly, objects, map and executable. The subject never supplies either approval digest.

The selected GCC driver supplies target defaults and reports its cc1 recipe. The fixture builder launches the pinned cc1, assembler and linker directly and identifies each child by its executable file and process creation time. Its compiler-generated dependency files include system headers. Read-only handles pin those inputs across actual use. Both units compile to retained assembly before assembly and linking. The validator accepts every order that preserves the two per-unit dependencies and the final link's fixed inputs. This fixture uses explicit helper argv and rejects an unexpanded response argument. Its startup writes one ready byte to a dedicated inherited handle, closes that handle and blocks on stdin before it calls the subject. The startup, exact import archive and Windows loader are named trust dependencies. A different startup needs independent source review of that ordering.

## Entry points

These are author commands. Use fresh absolute working and receipt paths. Apply the owning build and run slot protocol to every native operation. The plan-printing command computes a candidate digest. Independent selection of the accepted plan and comparison remains the caller's responsibility.

```text
python -B fixture/build.py NEW_BUILD --gcc ABSOLUTE_GCC
python -B fixture/plan.py NEW_BUILD/build.json ABSOLUTE_DUMPBIN NEW_PLAN
python -B machine.py NEW_PLAN APPROVED_PLAN_SHA NEW_DECODER_DIR COMPARISON
python -B launcher.py NEW_PLAN APPROVED_PLAN_SHA COMPARISON APPROVED_COMPARISON_SHA OFFER fixture NEW_CHILD_DIR RECEIPT
```

For the C control, OFFER contains one ASCII digit from 0 through 4 without a newline. `2` returns the bytes `37 0a`. Each launch creates a fresh process. A real subject uses the plan's separately bound subject file and the `M1-offer-1` transport with an ordinary or linked-exact observer. `wire.py` binds the complete original document and the native stdin independently. The runtime owns literal-pool validation. The reference observer and the comparison of native outcomes with reference outcomes belong to the later measurement and comparison pieces.

## Checks

`machine.py` compares opcode, width, operands, direct destinations and data directives in preserved assembly against Microsoft disassembly and actual PE bytes. The COFF object, GNU link map and PE exports independently locate each owned symbol. The recorded original addend determines the linked value for each supported relocation. Exact archive members, trusted startup, import thunks, linker-generated data and padding account for the other ranges. The original assembly and the final disassembly have distinct provenance.

`launcher.py` pins the selected executable and dependency files against writes and renames. After the ready signal it checks the process creation identity, mapped device file paths, section contents, permitted relocation and header adjustments, and the actual addresses in every import slot. Forwarded exports resolve through the pinned module set. The child receives stdin only after these checks. The receipt ties the transferred bytes, stdout, stderr and exit to that process. The raw output is available even when its contents still need an observer-specific comparison.

`MATCH` denotes correspondence for the declared static ranges. `ATTESTED` denotes a completed capture on the verified process. `MISMATCH` records a concrete differing field. `INCOMPLETE` identifies a missing binding or unsupported case. `CAPPED` identifies a reached bound. An unknown opcode, a truncated range, an unexpected module or an uncovered region withholds a positive result. This edition supports the AMD64 forms exercised by the C control. A new instruction form, addressing mode, directory, linker rewrite or runtime helper needs a named rule, a positive control and a fault that the rule rejects.

Byte diagnostics distinguish the named range start, instruction start, differing RVA, file offset and offset within the entire named range. For an operand disagreement with identical encodings, the diagnostic identifies the decoded field. Each import thunk must agree with its own archive member's relocation. Cleanup failures preserve prior input transfers, process identities and available output. Timed-out workers give a capped receipt.

The control driver accepts `passive-data`, `passive-data-later`, `passive-operand`, `passive-operand-later`, `wrong-disk`, `wrong-import`, `wire` and `refusals`. Additional controls in `fixture/revision_controls.py` exercise later data directives, a different permitted import target, unsupported ordinals, descriptor limits and cleanup. `fixture/provenance_controls.py` checks lawful build schedules and corrupt provenance records. Its passive PE copy is only an input to the decoder. The wrong-import control uses the genuine child and withholds its offer. The wire case consumes the supplied piece-0 directory. Independent reviewers select their own checks against the bound bytes.
