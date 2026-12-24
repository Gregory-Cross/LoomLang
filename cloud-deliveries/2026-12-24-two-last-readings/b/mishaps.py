"""mishaps.py TOOL-FOLDER EVALUATOR GO-PROGRAM : ten mishaps of the second reader. Needs root for two small disks."""
import os, pathlib, shutil, subprocess as sp, sys, tempfile
P = pathlib.Path; tools, ev, go = (P(x).resolve() for x in sys.argv[1:4]); T = tools/"run_sheet.py"; first = tools/"first.json"
W = P(tempfile.mkdtemp()); R = []
def tool(*a, pre="", **k): return sp.run((["bash", "-c", pre + ' exec "$@"', "x"] if pre else []) + [sys.executable, "-B", str(T), *map(str, a)], capture_output=True, text=True, **k)
def case(n, name, want, got, p): R.append(got == want); print(f"{n:2} {'as frozen' if got == want else 'OTHER    '} {name}: frozen {want}, got {got} | {(p.stdout + p.stderr).splitlines()[0][:90] if p.stdout + p.stderr else ''}")
def both(folder, prog, **k): c = tool("check", folder); d = tool("check", folder, prog, **k); return f"{c.returncode} {d.returncode}"
def disk(name, size): d = W/name; d.mkdir(); sp.run(["mount", "-t", "tmpfs", "-o", f"size={size}", "tmpfs", str(d)], check=True); return d
times = tools/"no-solution.json"
p = tool("run", first, W/"1", ev, pre="ulimit -s 8;"); case(1, "a stack of 8 KB for tool and evaluator", "no yes", "no yes" if p.returncode != 0 and tool("check", W/"1").returncode != 0 else "yes", p)
for n, die, name in ((2, "stack", "a real Go program overflows its stack"), (3, "deadlock", "a real Go program waits for itself"), (4, "map", "a real Go program writes one map twice at once"), (5, "quit", "a real Go program is ended by SIGQUIT")):
    e = {**os.environ, "DIE": die}; p = tool("run", first, W/str(n), go, env=e); case(n, name, "3 3 3", f"{p.returncode} " + both(W/str(n), go, env=e), p)
q = [sp.Popen([sys.executable, "-B", str(T), "run", str(first), str(W/"6"), str(ev)], stdout=sp.PIPE, stderr=sp.STDOUT, text=True) for _ in range(6)]; outs = [x.communicate()[0] for x in q]
case(6, "six runs into one folder at the same time", "[0, 1, 1, 1, 1, 1] 0", f"{sorted(x.returncode for x in q)} {tool('check', W/'6').returncode}", tool("check", W/"6"))
d = disk("full", "1500k"); p = tool("run", times, d/"r", ev); case(7, "the disk is full while the record is saved", "1 1", f"{p.returncode} {tool('check', d/'r').returncode}", p); sp.run(["umount", d])
d = disk("tmp", "1500k"); p = tool("run", times, W/"8", ev, env={**os.environ, "TMPDIR": str(d)}); case(8, "the temporary disk is full while the program writes", "no yes", "no yes" if p.returncode != 0 and tool("check", W/"8").returncode != 0 else "yes", p); sp.run(["umount", d])
a, b, link = W/"ev-a", W/"ev-b", W/"ev"; shutil.copy(ev, a); shutil.copy(ev, b); b.open("ab").write(b"x"); link.symlink_to(a)
p = tool("run", first, W/"9", link); link.unlink(); link.symlink_to(b); c = tool("check", W/"9", link); case(9, "PROGRAM is a link that names another build at the check", "0 0 ANOTHER", f"{p.returncode} {c.returncode} {'ANOTHER' if 'ANOTHER' in c.stdout else 'same'}", c)
p = tool("run", first, "-r", ev, cwd=W); case(10, "a folder whose name begins with a minus sign", "0 0 0", f"{p.returncode} " + " ".join(str(tool("check", "-r", *x, cwd=W).returncode) for x in ((), (ev,))), p)
print(sum(R), "of", len(R), "as frozen"); shutil.rmtree(W)
