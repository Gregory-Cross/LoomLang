"""wine_checks.py TOOL : run with a Windows Python (here in Wine), in a folder with player.exe, first.json, rec.jsonl. Prints what happened."""
import os, pathlib, subprocess, sys, tempfile, time, threading
P = pathlib.Path; tool = str(P(sys.argv[1]).resolve()); t = P(tempfile.mkdtemp()); rec = P("rec.jsonl").resolve(); first = P("first.json").resolve(); exe = P("player.exe").resolve()
def go(*a, **e): p = subprocess.run([sys.executable, "-B", tool, *map(str, a)], capture_output=True, env={**os.environ, "REC": str(rec), **e}); return p.returncode, (p.stdout+p.stderr).decode(errors="replace").replace("\r", "").split("\n")[0][:110]
print("plain           ", go("run", first, t/"a", exe), go("check", t/"a", exe))
print("CR LF           ", go("run", first, t/"b", exe, MODE="text"))
print("memory fault    ", go("run", first, t/"c", exe, MODE="crash"))
print("child lives on  ", go("run", first, t/"d", exe, MODE="child"), go("check", t/"d"))
d = t/"with space äö ⟨1⟩ 漢"; d.mkdir(); e = d/"my player é.exe"; e.write_bytes(exe.read_bytes()); s = d/"stärt.json"; s.write_bytes(first.read_bytes())
print("letters, spaces ", go("run", s, d/"rün 1", e), go("check", d/"rün 1", e))
print("name without exe", end=" "); n = t/"player"; n.write_bytes(exe.read_bytes()); (t/"player.exe").write_bytes(b"MZ no program"); print(go("run", first, t/"e", n))
print("folder is there ", end=" "); (t/"f").mkdir(); print(go("run", first, t/"f", exe), len(list((t/"f").iterdir())))
print("forward slashes ", go("run", first, str(t/"g").replace("\\", "/")+"/", exe))
print("PROGRAM is empty", go("check", t/"a", ""))
for n in (200, 236, 250, 300):
    f = str(t) + "\\" + "l"*(n-len(str(t))-1); print("path of", n, "    ", go("run", first, f, exe)[0], go("check", f)[0])
sys.path.insert(0, str(P(tool).parent)); import run_sheet as r
# a scanner or indexer holds a new file open while the folder is saved: a thread that opens every new file in the parent
hold = t/"held"; hold.mkdir(); stop = False; kept = []
def scan():
    while not stop:
        for x in list(hold.rglob("*.json*")):
            if x not in seen:
                try: kept.append(open(x, "rb")); seen.add(x)
                except OSError: pass
seen = set(); th = threading.Thread(target=scan); th.start(); res = {}
for i in range(20):
    try: r.publish(hold/f"x{i}", {"start.json": b"{}", "record.jsonl": b"x"*3_000_000, "run.json": b"{}"}); k = "saved"
    except OSError as x: k = f"{type(x).__name__} {getattr(x, 'winerror', '')}"
    res[k] = res.get(k, 0)+1
stop = True; th.join(); print("files held open while 20 folders are saved:", res, len(kept), "held")
[x.close() for x in kept]
