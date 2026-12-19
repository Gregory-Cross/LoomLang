# M1 private graph compiler entry

A graph is a finite family of definitions whose sites have ordered operand edges. A slot is a formal's position in its definition. An origin is an integer identifying one source occurrence. A manifest is a finite set of dependencies with their sources, roles and acting times. A bound is a set of permitted tuples. A receipt records the bytes and checks of one command. An observer selects which events a run may expose.

This component reads a versioned subject and emits the inputs for M1's low-level form checker. It uses the existing OCaml host toolchain and SHA-256 implementation. Its production executable, transport preparation executable and optional development controls have separate entry points.

## Build and invoke

From the repository root, choose a new build directory beneath the native build root. The builder uses the installed compiler bootstrap for its private environment, slots, memory observations and OCaml tool identity.

~~~powershell
python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 compiler\m1\build_m1.py --directory $tools --controls

& "$tools\m1-compile.exe" --expect $expect --case P01 --subject $subject --render $render --labels $labels --bound $bound --out $fresh
& "$tools\m1-run.exe" --build "$fresh\receipt.json" --offer $fullDocument --observer ordinary --prepare $freshTransport
& "$tools\m1-piece1-control.exe" --expect $expect --twins $twins --control read-binder --variant fault --out $freshControl
~~~

The caller supplies the independently chosen piece-0 edition and a new output directory for each invocation. The compiler verifies the expectation file, its subject index, exact selected subject, rendering, label bytes, representation and bound. Five production keys are registered. The same graph resolver and manifest computation handle every registered subject. Register lookup ends before declaration resolution. Release the shared slots after each build or check.

Exit 0 publishes the last-written receipt. Compiler exit 1 publishes a refusal with its first failing stage, preceding successful stages and diagnostic. An occupied output directory, invalid command or I/O failure exits 2. Host capacity exhaustion exits 3. Consume an interface only when its production receipt has status `READY-FOR-PIECE-2`, all five completed stages in order, and matching exact artifact bindings. A process may stop between file writes. A directory without that receipt is incomplete.

## Piece 2 input

All integers in graph edges index arrays from zero. The five subjects and their expected graphs come from the independently sealed packet. A subject file uses sorted UTF-8 object keys, ordered arrays, exact decimal naturals, and no terminal newline. The reader derives the integer graph, label map and inspected rendering from those bytes. It compares the latter two to the supplied and independently bound bytes. The production reader derives graph and manifest output without reading a golden result.

| File | Edition and interpretation |
| --- | --- |
| `receipt.json` | `M1-piece-1-receipt-1`. Includes the selected case, mode, observed subject and bound, actual Mm and Ma when reached, successful stages, and the interface binding on success. |
| `interface.json` | `M1-piece-2-input-1`. Carries the edition, profile, raw subject digest, artifact paths/byte counts/digests, independent case row including its good form and resolved graph references, expectation and index identities, independent manifest/representation/bound references, and completed checks. |
| `subject.json` | Exact `M1-subject-1` bytes. Its literal closure distinguishes the P2 and P4 translations. |
| `read.json` | `M1-resolved-1`. `entry` indexes `definitions`. Each definition records its `id`, arity, root site and site array. Operations are `["local",definition,slot]`, `["literal",constant]` and `["call",callee,[first_site,second_site]]`. Child site indices belong to the calling definition. |
| `labels.json` | `M1-labels-1`. Definition and site indices select labels. Parameter indexing follows declaration order. An `origins` row contains origin id, definition id, site index or null, local site label, and qualified label. Origin zero is the root-entry occurrence. |
| `rendering.txt` | Exact inspected rendering including its original final line ending. Use the origin and formal arrays for rendering future records. |
| `constants.json` | `M1-constants-1`. Each row is `[pool_label,exact_natural]` in constant-index order. Values may exceed the host word size. |
| `Mean.json` | `M1-mean-1`. Records admitted natural membership, integer definition/formal/result scopes, reached sites in operand order, operation set and empty store/use/request inventories. The root-entry occurrence is separate from the list of written sites. |
| `Mm.json`, `Ma.json` | `M1-manifest-1` with layers `meaning` and `artefact`. Mm is derived from the reached operations, descriptors and admission premises. Ma retains Mm and adds the boxed-naturals/C representation requirements. |
| `bound.json`, `representation.json` | Exact external bound checked at both manifest gates and the independently selected boxed representation contract. |

The stage order is `Read`, `Mean`, `Manifest.bound`, `Represent.closure`, `Represent.bound`. A tuple must match on all four coordinates. Stack at load needs its own permission. The represented manifest must retain the meaning guards and include separate memory and stack obligations. The printer and checker can follow an integer origin, slot or constant directly through this interface. Scope and existence checks use these indices after Read.

## Runner inputs

The private runner accepts `--build RECEIPT --offer FILE --observer ordinary|linked-exact`. Piece 1 prepares input for the separately qualified child. Adding `--prepare FRESH` stores the original document as `document.json`, exact child input as `stdin.json`, and `M1-run-inputs-1` as `transport.json`. This receipt binds the production component, full reference document and child input separately, and carries the four reference arguments after the executable. The bare command reports `Load` when given only this component receipt. Launch requires the later linked-image and same-child load evidence.

Before preparing either invocation, the runner checks the receipt against the pinned edition and checks the exact ten product names listed above. For each product it checks the local name, byte count and SHA-256 on one open file. Subject and bound also receive full byte comparisons against the edition. The rendering, labels, resolved graph, representation and two manifests have separate edition bindings. The computed constants and Mean inventories use their interface bindings. A missing or changed product refuses at Run.prepare before the runner creates the transport directory or reaches Load.

The runner checks the offer program, descriptor profile and referenced pool literals against the compiled subject. It preserves the original document for lowercase hexadecimal encoding in the reference arguments. For child input it copies the non-program members in source order, appends `format`, `subject`, `observer`, encodes compact UTF-8 and writes one LF followed by EOF. Reserved or duplicate members refuse preparation. Observer choice, offered values, grants, admissions and selections remain per purchase. `PREPARED` binds the transport bytes with `child_started=false`. It does not establish that the reference reader accepts the original document. For example, an escape in the program key can survive in the original bytes even when the decoded key matches.

## Development controls

Build with `--controls` to enable the separate command. `--variant good|fault` selects one side of a bound twin. `read-binder` takes both subject identities directly from the sealed control register. Its good branch resolves P01. Its faulty branch must reach the ordinary resolver and identify the absent binder, its enclosing local operation and its qualified occurrence. For P2, `read-expected-subject` changes only the supplied source and keeps the ordinary expected subject. The binder control instead changes the expected source and its authority with the supplied source. `mean-slot` substitutes the validated interstage integer graph. `bound-host`, `artefact-closure`, `bound-stack` and `bound-time` exercise the manifest gates independently. Production links the graph and manifest modules. Only the development executable links the control register selector. All development receipts identify their mode. The runner requires a production receipt.
