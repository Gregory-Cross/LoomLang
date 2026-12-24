"""faults_b.py FOLDER : ten faults of the second reader in run_sheet.py, one at a time, against test_run_sheet.py."""
import pathlib, shutil, subprocess, sys, tempfile, concurrent.futures as cf
P = pathlib.Path; src = P(sys.argv[1]); tool = (src/"run_sheet.py").read_text(encoding="utf-8")
F = [("1 only the program is ended, not its children", "os.killpg(p.pid, signal.SIGKILL)", "os.kill(p.pid, signal.SIGKILL)"),
 ("2 the check runs again always with ordinary", 'ask(files["start"], s["observer"], program)', 'ask(files["start"], "ordinary", program)'),
 ("3 run runs always with ordinary, the sheet says what was asked", "k.encode(), observer, \"program-stdin\"", "k.encode(), \"ordinary\", \"program-stdin\""),
 ("4 the sheet line shows another fingerprint", 'print(f"{s[\'ended\']}: {why}\\nprogram {s[\'program\'][\'sha256\']}\\nsheet   {sheet}")', 'print(f"{s[\'ended\']}: {why}\\nprogram {s[\'program\'][\'sha256\']}\\nsheet   {s[\'start\'][\'sha256\']}")'),
 ("5 the program line shows another fingerprint", "\\nprogram {s['program']['sha256']}", "\\nprogram {s['record']['sha256']}"),
 ("6 the check always says ANOTHER", 'if again["program"] == s["program"] else', 'if False else'),
 ("7 No: ends with exit 0", 'sys.exit(f"No: {why}")', 'sys.exit(print(f"No: {why}"))'),
 ("8 one right label is enough", "and all(x[k] == v for k, v in label.items())", "and any(x[k] == v for k, v in label.items())"),
 ("9 a stop nobody asked for passes", 'type(plan) is dict and plan["cause"] == cause', "True"),
 ("10 a .cmd file is taken as a program", ' and program.suffix.lower() not in (".bat", ".cmd")', "")]
def one(f):
    n, a, b = f
    if tool.count(a) != 1: return f"{n}: NOT PLANTED ({tool.count(a)})"
    d = P(tempfile.mkdtemp()); shutil.copy(src/"test_run_sheet.py", d); (d/"run_sheet.py").write_text(tool.replace(a, b), encoding="utf-8")
    p = subprocess.run([sys.executable, "-B", "test_run_sheet.py"], cwd=d, capture_output=True, text=True); shutil.rmtree(d)
    return f"{n}: " + ("seen: " + (p.stdout or p.stderr).splitlines()[0][:100] if p.returncode else "NOT SEEN")
with cf.ThreadPoolExecutor(3) as e: R = list(e.map(one, F))
print(*R, sep="\n"); print(sum(": seen" in r for r in R), "of", len(R), "seen")
