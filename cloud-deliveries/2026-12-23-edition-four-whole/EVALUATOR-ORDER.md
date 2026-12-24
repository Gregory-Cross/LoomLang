# If the faster evaluator goes in before this series

It will probably do so (`claude/cloud-2026-12-23-lean-and-evaluator`, part b, `order/` there). SOURCE: done here on main `875e89ad` with its six patches for main.

| Patch here | Then |
|---|---|
| `patches/1-evaluator` | **made again**: [order/1-evaluator.patch](order/1-evaluator.patch). Its own `order/1-evaluator` and `order/9-decisions-and-set` are of the old prices and don't serve any more |
| `patches/2` to `7`, `last/1-points` | as they are, byte for byte |
| `last/2-without-L`, `last/3-shift-zero` | **made again**, on top of the ones before: [order/](order). For another choice: [tools/README.md](tools/README.md) |

**How.** (1) Main with the six patches. (2) From that branch's `order/1` and `order/9` the parts under `reference/ocaml`. (3) The change of `program.ml` that the prices bring, which applies without a conflict. (4) `repin.py OLD NEW` makes the tables of places and the pins. It stops at the last step, since `stream_reference.py` names a digest that only the PC can know; that is right, and the patch leaves that file alone. (5) For the last patches `variant.sh` in the same way.

**Seen:** the whole chain applies with Git alone; the evaluator built from it gives the set's records (1,104 of 1,104, with zero 1,128 of 1,128), plain and renamed, edition 3's set and the evaluator's limits. The changed lines of the program are the same as in the other order, so nobody has to read them twice.

**What the PC makes** is the same, with the image of the faster evaluator as the one that the source gate compares with. The Lean text names the `program.ml` that gave its stored answers; in this order that is a digest of the other one, which no check asks.
