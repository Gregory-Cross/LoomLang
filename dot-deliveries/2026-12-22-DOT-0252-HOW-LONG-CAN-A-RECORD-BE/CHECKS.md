# Verification log — source inspection only

The root obtained only listed public files as individual pinned Git blobs. Tool versions: Python 3.12.16; git version 2.56.1; ripgrep 15.2.0 (rev e89fff89ac).
The following verification was executed as standard-library Python with a shared serial lock and a 1 GiB virtual-memory cap, in the cloud card folder. Inputs are staged as inputs/<public path>. No imports/execution of project code. No other source path followed.

Exact checks (Python -B):
```python
m = json.loads(Path("public-inputs.json").read_text())
for r in m["files"]:
    b = (Path("inputs") / r["path"]).read_bytes()
    assert hashlib.sha256(b).hexdigest() == r["sha256"]
    for i, line in enumerate(b.decode().splitlines(), 1):
        if re.search(r"order_price|order_publication|order_primitive|a1_order\.h", line):
            lines.append((r["path"], i, line))
assert len(m["files"]) == 11
assert len(lines) == 5
```

Serial command envelope: `flock <shared-check-lock> bash -c 'ulimit -v 1048576; python -B -'`.
Source-reading commands included `nl -ba`, `sed -n` and `rg -n 'order_price|order_publication|order_primitive|a1_order\.h' inputs` on the staged named inputs.
A first packaging attempt failed at shell quoting before writing the metadata; corrected by using a plain Python stdin here-document. The corrected invocation succeeded and reverified all hashes.

All 11 hashes confirmed:
```
reference/ocaml/PROGRAM-INPUT.md 59956 bytes 225 lines ad1a70bc9a7b887b583dec29830566cbed652d54198be8071c4c0c1d25316abd
compiler/m2/editions/E3/EDITION.md 32905 bytes 140 lines 86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685
compiler/m2/editions/E3/REFERENCE.md 7241 bytes 23 lines 5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a
compiler/m2/runtime/a1_records.c 42834 bytes 952 lines 08a19e378ff0214216cbbb4424e75e9edfc4295671ea1ab0c03737295edfd4b4
compiler/m2/runtime/a1.h 13440 bytes 306 lines 3419332e24c808da6fb13d9f24c2227513692fdf593aeeb9ae49356dbaf553b8
compiler/m2/runtime/a1_case.h 3999 bytes 59 lines 1b496572b09542a819689ea5173c7acf7b72888d20c939aeecf64e88ceaa51d3
compiler/m2/runtime/a1_analysis.h 10586 bytes 178 lines e73d1d044a7d933cb44a0d54ac2315c36a488f8006a0ee0e92c7802aa0c8695d
docs/spec/evaluator/OBSERVATION.md 15507 bytes 88 lines d4c9a50110b08e1ef5fddb4bd359bf0134a7d263928cf375ba9e45e9a7707fd5
docs/spec/evaluator/EVIDENCE.md 9978 bytes 74 lines cda92c9b2148931275b8a518d177e360b2534978bc92ec99c51ec89bfe1bc2d6
docs/spec/evaluator/RESULT.md 3549 bytes 17 lines a6f6185ee9d93db47004fa72c4aa4d6199200dae71f759a8b0195e86450ce605
docs/spec/evaluator/OUTCOME.md 18956 bytes 105 lines 04db54b253f5feec1a54af160fe2c041356af33e73c81fd7d6305ecc5ed9f9bd
```

Search — all five hits, all call sites or the include; no definition:
```
compiler/m2/runtime/a1_records.c:328:#include "a1_order.h"
compiler/m2/runtime/a1_records.c:376:    if (e->route==ORDERED) { order_publication(l,e,stage); return; }
compiler/m2/runtime/a1_records.c:413:        if (e->route==ORDERED) order_price(l,e);
compiler/m2/runtime/a1_records.c:425:    if (A1_HEADERS(e) && p->op==COMPARE) order_price(l,e);
compiler/m2/runtime/a1_records.c:596:    if (e->route==ORDERED) order_primitive(l,e,ok);
```

Verified stop assessment UTC: 2026-12-22T23:52:08.214213+00:00
No other experiment was run because point 1 cannot be completed without another sealed source.
