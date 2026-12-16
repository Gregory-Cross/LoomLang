# Explicit operand order in Admission

SOURCE. An operand is an immediate input expression. A position is an occurrence with at least two inputs whose order can matter. A span is a half-open interval of byte offsets. A profile is one of the two source projections compiled by the runner. A probe is the diagnostic projection. A gate is a predicate on the staged sources and their evidence.

## Scope

PROPOSED. For this edition only, use written order within the selected expressions. The decision about first error stays open. The transform neither orders simultaneous pattern bindings against one another nor changes dispatch, recovery, field construction, operation labels or site numbering. The two potentially competing recoverable exceptions in `resolve` and `expression` are excluded. A new edition requires a fresh analysis and a new edition file.

## Finding positions

SOURCE. Run `scan.ml` from each directory of 18 staged files and corresponding compiler annotations. Under the host cap and shared slots, use the pinned compiler, compile interfaces and implementations in dependency order with `ocamlc -bin-annot -c`, then invoke

```text
ocaml -noinit -noprompt -I +compiler-libs ocamlcommon.cma PATH/scan.ml OUT.tsv nat json json_in probe_switch core resolved_graph arithmetic program admission driver
```

SOURCE. The first record gives the expression, function and iteration counts. P records give file, byte bounds, one-based line and byte column, form, synthesized flag and operands. Each operand gives byte bounds, effect bits and synthesized flag. X records expose external resolutions. An expression is visited even inside delayed code, but creating a function or lazy value does not execute its body. Invocation follows resolved identifiers and aliases, with qualified exported bindings for persistent cross-unit paths. Union iteration starts at zero and stops at equality. The limits are 250000 visited expressions, 256 rounds and alias depth 48. A reached limit refuses the check.

INFERENCE. Bits 1, 2, 4, 8 and 16 mean possible raise, output, write, diagnostic and mutable read. Bit 32 marks conservative uncertainty, 64 a recognized library operation discounted after checking its arguments and applicable callbacks, and 128 a named diagnostic route. Unresolved calls can have every profile effect. A read participates when an operand can write. Classification in descending priority uses diagnostic, output, state, raise. A library discharge means the second effect disappears when recognized library operations are discounted. A candidate can still have one real effect after discharge. Counts are upper estimates under this model. They are not a proof of dynamic reachability.

INFERENCE. The model assumes the abstract Nat invariant, data-only comparisons in this evaluator, valid standard-library size bounds and sufficient host resources. Nat arithmetic on valid carriers has no observable private scratch state. Negative or unproved `Nat.of_int` can raise. Higher-order callbacks, partial applications, inaccessible module members, exceptional paths and dead branches can overcount. Novel primitives, polymorphic comparisons on closures, refutable let patterns, optional defaults, effects hidden in module initialization and unsupported syntax require separate review before extending the language of this check. Revisit the summaries when a referenced definition or contract changes.

## Rewriting and replay

SOURCE. With exact staged bytes in TYPED/regular and TYPED/probe and SCANS/regular.tsv and SCANS/probe.tsv, run under the memory cap with assertions enabled

```text
python -B PATH/rewrite.py ROOT TYPED SCANS FRESH_OUTPUT
```

SOURCE. ROOT is the directory containing run.py. The edition file binds both permitted inputs, all staged source bytes, both scans, the measured pin substitutions and all four generated postimages. Regenerate the annotations and scans on the second input. The output contains four files and offsets.json. Each offset triple [a,b,c] maps byte i in [a,b) to c+i−a. The source map and the read-instrumented map cover every old byte exactly once. The second run emits identity maps. Tables keep retired IDs, sort, printer, operation and site labels.

INFERENCE. The change moves each selected computation exactly once into a fresh local binding, visits nested positions recursively and leaves a variable at the original use. It never moves the enclosing expression across a function, branch, handler or short circuit. Simultaneous right sides are evaluated before any original pattern enters scope. List cells share a plan for the literal. Operand order follows raw offsets. Remaining operands are inert under the stated model. The renderer checks name freshness, byte conservation, paired projection delimiters, noncrossing read intervals and agreement with both runner projections. It refuses unknown editions. The optional boundary trace is scratch instrumentation only.

## Proposed source-gate rule

PROPOSED. Require a complete freshly typed pair of images and a validated inventory for each. Refuse a new or reopened position with at least two effectful siblings including the callee. Treat direct short-circuit primitives as sequenced. For an inherited row require one-to-one evidence for unchanged operand syntax, resolved symbols, transitive effects, profile projection and controlling context. A missing witness, changed summary, ambiguous mapping, unsupported form or cap refuses the exemption. Never use a total count allowance. Retain each exempt row for follow-up. This proposal does not install exemptions or change the existing gate.

SOURCE. Compile controls.ml without executing its definitions. Scan with stem controls. Require exactly the marked form on every refuse line and no hit on every pass line. The fixtures exercise calls, the callee, arrays, records, constructors, simultaneous bindings, tuples, match inputs, lists, mutable reads, unknown calls, callbacks, output, short circuits, closures and explicit sequencing. PROPOSED additional controls include changing only a called helper to emit, replacing one inherited position with another at equal count, stale annotations, unsupported binding patterns and an exhausted bound. Each must refuse.
