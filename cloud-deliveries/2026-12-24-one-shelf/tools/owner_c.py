"""Sources of the patch on larger grants, from the final tree. usage: owner_c.py FINAL_TREE OWNER_SRC"""
import pathlib, sys
T, O = map(pathlib.Path, sys.argv[1:]); X = O / "c-larger-grants/examples"
s = (T / "examples/run.py").read_text(); a = "MAX_GRANT = 10_000_000\n"; assert s.count(a) == 1
(X / "run.py").write_text(s.replace(a, "MAX_GRANT = 1_000_000_000\n"))
s = (T / "examples/16-proth-prime/README.md").read_text(); a = "A prime of 100 digits needs more work than the 10,000,000 that `run.py` allows."; assert s.count(a) == 1
(X / "16-proth-prime/README.md").write_text(s.replace(a, """[digits-100.json](digits-100.json) has a prime of 100 digits, 939·2^319 + 1. This run takes some ten seconds:

```sh
python3 examples/run.py 16-proth-prime --input examples/16-proth-prime/digits-100.json
```

```text
16-proth-prime digits-100.json | Result: 1 |
```"""))
