# M1 resolved graph lowerer

A **site** is one written operation in a definition. An **origin** is its occurrence in the retained table, including the root-entry occurrence. A **temporary** is the position of an obtained result within one definition. A **lowerer** translates a resolved graph to the finite instruction form. A **binding** identifies exact bytes by length and digest. A **receipt** binds one invocation to its inputs and products.

The private entry consumes the exported results of piece 1 and emits the six-field `M1-form-1` specified in M1 R1. Its receipt gives the form, declarations and their upstream identities to the independent W/G checker. W checks internal consistency, G1 compares with the bound source graph, and G2 checks declared guards, runtime entries, observer labels and inventories.

## Build and invoke

Applying the piece 1 and piece 4 patches was part of assembling the original checkout. This checkout already contains the M1 and lowerer sources. Select a fresh native build directory and supply the matching external piece 1 export index. The build reuses the installed OCaml bootstrap, verifies the runtime contract and header, and records the compiler, source and executable identities.

~~~powershell
python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 compiler\m1\lowerer\build_lowerer.py --directory $tools --wait-seconds 600
& "$tools\m1-lower.exe" --index $piece1Index --case P01 --out $fresh
~~~

The default case folder is next to the index. Supply `--input DIR` to read a relocated copy of that case. The index digest is an input to this private edition. A relocated case must still have the exact receipt, interface and ten member files its index row specifies. The loader verifies them on the same file handles that supply the consumed bytes. The independently retained graph and form references reach the output receipt. The executable reads the resolved graph and does not open any expected good form.

## Products

| File | Contents |
| --- | --- |
| `form.json` | Compact `M1-form-1` JSON with the six specified fields, sorted UTF-8 object keys, original array order, exact decimal naturals and no trailing newline. This file is the input to W and G1. |
| `declarations.json` | `M1-lowering-declarations-1`. Carries the bound form, retained Mm/Ma entries, piece 1 inputs, occurrence/formal labels, root-request and use inventories, abstract runtime permissions and the case's concrete piece 4 symbols for G2. |
| `receipt.json` | `M1-lowering-receipt-1`, written last. A successful `READY-FOR-W-G` receipt binds both output files, the export index, the upstream receipt/interface and artifact identities. The checker fields remain `NOT_RUN`. |

Piece 1 receipt and interface paths in this receipt are relative to the piece 1 package root. Piece 1 artifact names are relative to its selected case directory. Lowerer products are relative to the directory that holds the lowering receipt. The runtime header and interface paths are repository-relative.

Exit 0 publishes a candidate for the checker. Exit 1 records a component refusal in a fresh output directory and identifies `Lower.input` or `Lower.form`. An invalid command, occupied destination or output I/O failure exits 2. A host capacity failure exits 3. Consumers require a completed receipt and verify its bindings.

## Instruction order

The resolved entry and definitions retain their integer identities. Only the entry block starts with `["enter",0]`. The lowerer visits a call's children in written order, allocates the first and second results distinct temporaries in that order, and emits the call after both producers. A return moves the block's result without a new paid event. Temporary indices restart at zero in every definition.

The origin array remains ordered by the retained integer definition and site ordinals, independently of instruction order. A child origin has one path tuple containing the caller definition, call site, one-based argument position and child site. The declaration sidecar retains display labels for observation. The compiler follows integer edges and formal slots throughout lowering.

The binary call's private argument list, ownership transfers, frame unwind and projection use the piece 4 entry table. Their names appear in the declarations. The paid form grammar contains only enter, local, literal, call and return. C printing, runtime execution and independent checker verdicts belong to their respective components.
