"""Leaves the member L out: evaluator, runtime, page, members. usage: without_L.py TREE. Then the places (repin.py), the records (remake.py) and the digests (seal.py) are made anew."""
import re, sys
from pathlib import Path
R = Path(sys.argv[1])
def edit(f, *pairs):
    t = (R/f).read_bytes().decode()
    for a, b in pairs: assert t.count(a) == 1, (f, t.count(a), a[:60]); t = t.replace(a, b)
    (R/f).write_bytes(t.encode())
edit("reference/ocaml/src/program.ml", ("""          let common = (let _loom_ord5_176770_0 = (("K",i k)) in
                        let _loom_ord5_176770_1 = (("L",i low)::common) in
                        (_loom_ord5_176770_0)::(_loom_ord5_176770_1)) in
""", """          let common = ("K",i k)::common in
"""))
edit("compiler/m2/runtime/a4_event.h", ('P(",\\"L\\":"); N(x<y?x:y); P(",");', 'P(",");'))
E4 = "compiler/m2/editions/E4/"
edit(E4+"MEMBERS.md", ("| `L` | `divmod.short`, `divmod.funded` | number | min(a,b) |\n", ""))
edit(E4+"EDITION.md", (", K = max(1, a−b+1) and L = min(a,b); L is only shown in the record.", " and K = max(1, a−b+1)."), ('"e4_price":{"K":3,"L":2,"R":8', '"e4_price":{"K":3,"R":8'))
edit("compiler/m2/development/a4_page.py", ("The letters u, l, B, K, L, m\n", "The letters u, l, B, K, m\n"), (', L=r"L = (min\\(a,b\\))"', ""), ('"mBKLu"', '"mBKu"'), ('"let B = b+1, K", "let B = b+2, K"', '"let B = b+1 and K", "let B = b+2 and K"'))
