"""Questions to A's comparer, with made-up children (no Loom program). python3 -B fakes_0611.py FOLDER_OF_0611"""
import importlib.util, pathlib, subprocess, sys, json
H = pathlib.Path(sys.argv[1]).resolve(); sp = importlib.util.spec_from_file_location("w", H / "compile-linux-r4.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
line = lambda **p: (json.dumps({"kind": "public-projection", "projection": p}) + "\n").encode()
def child(out, code=0, err=b""): return subprocess.Popen([sys.executable, "-I", "-c", "import os,sys;os.write(1,%r);os.write(2,%r);sys.exit(%d)" % (out, err, code)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
def ask(name, a, b):
    r = m.streams(lambda n: child(*(a if n == "reference" else b)), True, 5, 1 << 20); print("%-52s %-16s compared %3d, difference %s" % (name, r["status"], r["compared_bytes"], r["first_difference"] and r["first_difference"]["kind"]))
stop = line(stop={"axis": "work"}); ev = b'{"kind":"private-event","n":1}\n'; other = b'{"kind":"private-event","n":2}\n'
ask("both stop, equal", (ev + stop,), (ev + stop,))
ask("both stop, a different step before it", (ev + stop,), (other + stop,))
ask("compiled breaks off after a wrong step", (ev + stop,), (other, 3))
ask("compiled breaks off after a right step", (ev + stop,), (ev, 3))
ask("compiled ends early, exit 0, no last line", (ev + line(result="1"),), (ev, 0))
ask("both empty, exit 0", (b"",), (b"",))
ask("refusals for different reasons", (b"", 2, b"document: a\n"), (b"", 2, b"program: b\n"))
