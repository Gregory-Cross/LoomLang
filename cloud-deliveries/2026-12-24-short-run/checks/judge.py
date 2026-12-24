"""What edition 4's own judge (compiler/m2/editions/E4/tests/run.py) says of programs without a record, on its whole set. argv: folder of programs, list, tree with the set"""
import collections, importlib.util, os, pathlib, subprocess, sys, tempfile
S = pathlib.Path(os.environ["S"]); sys.dont_write_bytecode = True; T = S/sys.argv[3]/"compiler/m2/editions/E4/tests"; sys.path.insert(0, str(S/sys.argv[3]/"compiler/m2/machine")); import a1_emit
spec = importlib.util.spec_from_file_location("e4", T/"run.py"); e4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(e4); docs, rows, want = e4.load(str(T), "large"); c = collections.Counter(); odd = []
for i, l in enumerate(open(sys.argv[2])):
    name = l.split("\t")[0]
    if not name.startswith("e4/") or not (S/sys.argv[1]/str(i)/"program").exists(): continue
    for o in ("ordinary", "linked-exact"):
        r, w = os.pipe(); f = tempfile.TemporaryFile(); f.write(a1_emit.prepare(docs[name[3:]], o)[1]); f.seek(0); p = subprocess.Popen([str(S/sys.argv[1]/str(i)/"program")], stdin=f, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={"LOOM_M1_READY": str(w)}, pass_fds=(w,)); os.close(w); out, err = p.communicate(); os.close(r)
        word, why = e4.judge(want[name[3:], o], p.returncode, out, err); due = "a refusal is due" if want[name[3:], o][0] == 2 else "a record is due"; c[due, "exit %d" % p.returncode, word] += 1
for k, v in sorted(c.items()): print(v, *k, sep="\t")
