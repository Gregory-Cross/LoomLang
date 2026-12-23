"""python3 -B three_records.py NOTATION.PY REF DELIVERY : the nine starts of the delivery's archive with the program taken from checkers/*.loom, against the archived start, both observers."""
import base64, gzip, importlib.util, io, json, pathlib, sys, tarfile
here = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(here.parent / "shared")]
import ref
spec = importlib.util.spec_from_file_location("notation", sys.argv[1]); N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N); D = pathlib.Path(sys.argv[3])
t = tarfile.open(fileobj=io.BytesIO(gzip.decompress(base64.b64decode("".join((D / ("CORPUS-0%d.tar.gz.b64" % i)).read_text().strip() for i in range(4))))))
for n in sorted(x for x in t.getnames() if x.startswith("starts/")):
    d = json.loads(t.extractfile(n).read()); g = N.parse((D / "checkers" / (n.split("/")[1].split("-")[0] + ".loom")).read_text(), external_pool=True)[0]
    r = [(ref.run(sys.argv[2], d, o), ref.run(sys.argv[2], dict(d, program=g), o)) for o in ("ordinary", "linked-exact")]
    ev = [e for e in map(json.loads, r[0][0][1].splitlines()) if e["kind"] == "private-event"]
    print(n, "exits", [a[0] for a, b in r], "W,C", ev[-1]["committed_pair"], "records", ["same" if a == b else "DIFFER" for a, b in r])
