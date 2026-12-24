"""Is the C text that the compiler writes for each start the same in two trees? argv: tree"""
import hashlib, os, pathlib, sys; sys.dont_write_bytecode = True
S = pathlib.Path(os.environ["S"]); sys.path.insert(0, str(S/sys.argv[1]/"compiler/m2/machine")); import a1_bundle
h = hashlib.sha256(); n = 0
for l in open(S/"lists/more.tsv"):
    name, p = l.rstrip("\n").split("\t"); raw = pathlib.Path(p).read_bytes()
    for note in (False, True):
        try: u = a1_bundle.bundle(raw, "production", None, 0, note=note)[0]["program.c"]; n += 1; h.update(name.encode() + u)
        except Exception as e: h.update((name + type(e).__name__).encode())
print(n, "texts", h.hexdigest())
