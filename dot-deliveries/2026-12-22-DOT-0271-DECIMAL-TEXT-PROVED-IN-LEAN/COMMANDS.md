# Commands and replay boundary

Public source blobs were fetched into isolated cloud scratch at the three full commits from INPUT_BINDINGS.json and independently hashed using Python hashlib.sha256 on their exact bytes. All matched before author use. No other source opened.

The final scripts were run one at a time under one shared execution lock and bounded virtual memory. The portable equivalents, from the packet directory, are:

```sh
(ulimit -v 1048576; python -B check.py)
(ulimit -v 1048576; python -B verify_rows.py)
```

The first writes the interval rows and a generated Lean certificate fragment in its parent scratch directory, executes the frozen functional model and width arithmetic, and prints CHECK.log's model results. The original Lean proof text incorporates that generated fragment. The second script does not regenerate it: it checks the fixed JSON's small premises, chain continuity, closed endpoint comparisons, and that the literal numeric arguments occur in DecimalText.lean.

Both final runs: exit 0; no memory cap abort reported. Memory limit 1,048,576 KiB; peak not measured. No compiler, Lean checker, native C, installed binary or OS/ABI runtime check was invoked.
