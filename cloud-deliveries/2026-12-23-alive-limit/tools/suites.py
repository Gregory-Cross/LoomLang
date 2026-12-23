"""suites.py REPO BASE TRIAL : every suite of reference/ocaml/run.py through its own argument lists, unpatched image against patched image, switch off."""
import sys, importlib.util, subprocess, os, collections, pathlib, multiprocessing
sys.dont_write_bytecode = True
def one(a):
    n, args, b, t = a; env = {k: v for k, v in os.environ.items() if not k.startswith('LOOM')}
    x, y = [subprocess.run([e, *args], capture_output=True, env=env, timeout=50) for e in (b, t)]
    return n, (x.stdout, x.stderr, x.returncode) == (y.stdout, y.stderr, y.returncode), x.returncode, len(x.stdout) > 0
if __name__ == '__main__':
    here = pathlib.Path(sys.argv[1]) / 'reference/ocaml'; sp = importlib.util.spec_from_file_location('bound', here / 'run.py'); m = importlib.util.module_from_spec(sp); sys.modules['bound'] = m; sp.loader.exec_module(m)
    table = next(v for k, v in vars(m).items() if isinstance(v, dict) and 'b16' in v and isinstance(v['b16'], tuple) and callable(v['b16'][0]))
    jobs = []
    for n, (f, count) in table.items():
        k = 0
        for row in f({}):
            key, obs, *rest = row
            for o in obs if isinstance(obs, (tuple, list)) else [obs]: jobs.append((n, [key, o, *rest], *sys.argv[2:4])); k += 1
        print(n, 'expected', count, 'found', k)
    c = collections.Counter()
    with multiprocessing.Pool(4) as p:
        for n, same, rc, out in p.imap(one, jobs, 8): c[n, 'same' if same else 'DIFFERS', 'exit %d' % rc, 'output' if out else 'no output'] += 1
    for k, v in sorted(c.items()): print(v, *k)
