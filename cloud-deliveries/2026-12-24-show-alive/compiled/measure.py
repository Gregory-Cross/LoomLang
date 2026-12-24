"""What a compiled program really stores, against what the tool counts. Linux, gcc. usage: python3 measure.py BASE EVALUATOR TOOL NEW_FOLDER START.json...
BASE: main with the eight patches and 1-linux-compile.patch of claude/cloud-2026-12-24-ramsey-compiled. Each start is compiled once by linux-compile.py, its record held
against the evaluator's byte for byte, then linked again with count.c. Three at once."""
import concurrent.futures as cf, importlib.util, json, os, pathlib, re, subprocess, sys
BASE, EV, TOOL, OUT = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:5]); here = pathlib.Path(__file__).resolve().parent
W = ",".join("--wrap=" + n for n in ("calloc", "malloc", "realloc", "free", "live_allocated", "live_freed", "live_stdout"))
ONE = """import importlib.util,sys,pathlib,json,os,subprocess
s=importlib.util.spec_from_file_location('lc',sys.argv[1]); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
start,folder,ev,count,wrap=map(str,sys.argv[2:7]); raw=pathlib.Path(start).read_bytes(); f=pathlib.Path(folder); room=m.build(raw,f)
a,b=m.evaluator(ev,raw,'ordinary'),m.compiled(f,raw,'ordinary'); word,at=m.compare(a,b,50)
flags=[x for x in m.FLAGS if x!='-Werror']
subprocess.run(['gcc',*flags,'-isystem',str(m.M2/'editions/E3/tests/linux'),*sorted(p.name for p in f.glob('*.c')),count,'-Wl,'+wrap,'-o','program'],cwd=f,check=True,capture_output=True)
c=m.compiled(f,raw,'ordinary')
while c.open: c.read()
c.end(kill=False); said=c.said.decode(); line=[l for l in said.split('\\n') if l.startswith('COUNT ')]
print(json.dumps(dict(verdict=word,room=room,same_again=c.size==a.size and c.sha.digest()==a.sha.digest(),**(json.loads(line[0][6:]) if line else dict(said=said[:200])))))"""
def one(s):
    s = pathlib.Path(s).resolve(); f = OUT / s.name.replace(".json", ""); rec = OUT / (f.name + ".jsonl"); raw = s.read_bytes(); d = json.loads(raw)
    with open(rec, "wb") as r: subprocess.run([EV, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(raw))], input=raw, stdout=r)
    p = subprocess.run([sys.executable, "-c", ONE, BASE / "compiler/linux-compile.py", s, f, EV, here / "count.c", W], capture_output=True, text=True)
    got = json.loads(p.stdout) if p.returncode == 0 else {"verdict": "NOT COMPILED " + p.stderr.strip().split("\n")[-1][:150]}
    t = {k: json.loads(subprocess.run([sys.executable, TOOL, s, rec, "--json", "--last-call", k], capture_output=True, text=True).stdout) for k in ("keep", "go-not-first")}
    rec.unlink(); return f.name, got, t
if __name__ == "__main__":
    OUT.mkdir()
    print(f"{'start':<30}{'record':<7}| tool: {'peak':>6}{'values':>7}{'calls':>6}{'names':>6}{'let go':>7} | compiled: {'blocks+':>7}{'bytes+':>9}{'stack':>9}{'text':>9}")
    with cf.ThreadPoolExecutor(3) as ex:
        for n, g, t in ex.map(one, sys.argv[5:]):
            k = t["keep"]; print(f"{n:<30}{g['verdict'][:60] if 'blocks_most' not in g or not g['same_again'] else g['verdict']:<7}|       {k['peak']:>6}{k['values']:>7}{k['calls']:>6}{k['waiting']:>6}{t['go-not-first']['peak']:>7} |           " + (f"{g['blocks_most'] - g['blocks_at']:>7}{g['cells_most'] - g['cells_at']:>9}{g['stack_most']:>9}{g['text_most']:>9}" if "blocks_most" in g else ""), flush=True)
