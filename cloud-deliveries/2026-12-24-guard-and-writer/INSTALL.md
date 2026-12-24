# Install

PROPOSED. For each patch: `git apply --index PATCH`, then `git commit -F MESSAGE`; the message has the patch's name with `.msg`. Digests: [SHA256SUMS](SHA256SUMS). All of it was applied in this order in one fresh clone of `8ba9ad83`.

**The guard, edition 3, now.** On the series of [proofs-joined](https://github.com/Gregory-Cross/LoomLang/tree/claude/cloud-2026-12-24-proofs-joined/cloud-deliveries/2026-12-24-proofs-joined) up to `e3/05`:

1. `guard/E3-guard` **in place of `e3/06-guard`**
2. `guard/E3-sentence`

**The guard, edition 4, after its freeze.** On `last-lines-four/series` and `e4/01` to `e4/06`, with `E3-guard` in already:

3. `guard/E4-guard`
4. `guard/E4-sentence`

**The writer, after all steps of last-lines-four**, since that page compares the tree name of `compiler/m2/machine`, which `1-page` changes. Before or after `late-words`, `A-FINAL` and `AGREEMENT`:

5. `writer/1-page`, `writer/2-writer`, `writer/3-test`

Then:

~~~
python3 -B checks/check.py --fresh        in reference/lean/E3-shelf and in E4-shelf
python3 -B checks/check.py --faults       there too, after a build
python3 -B compiler/m2/development/layout_writer_test.py
python3 -B compiler/m2/development/layout_writer_test.py --faults
~~~

Don't install `guard-final`, `pins`, `names`, `fingerprints` or `fingerprints-and-guard` beside these: what stays of them is in.
