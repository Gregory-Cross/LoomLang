"""python3 -I -B comp.py DOCS OUT: what the compiled side of main answers to new documents; prints where it doesn't agree with page_eval.py."""
import sys, json, importlib.util, tempfile, threading, collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/tmp/claude-0/mine"); import page_eval as p
s = importlib.util.spec_from_file_location("run", "/tmp/claude-0/fin/compiler/m2/editions/E3/tests/run.py"); run = importlib.util.module_from_spec(s); s.loader.exec_module(run)
out, c = {}, collections.Counter()
with tempfile.TemporaryDirectory() as f:
    C = run.Compiled("/tmp/claude-0/repo", f)
    def one(path): return path.stem, path.read_bytes()[:-1], C.answers(path.stem, path.read_bytes()[:-1])
    with ThreadPoolExecutor(3) as ex:
        for n, raw, got in ex.map(one, sorted(Path(sys.argv[1]).glob("*.json"))):
            if type(got) is not dict: print("NOT RUN", n, got if type(got) is str else got[0]); out[n] = str(got)[:20]; continue
            out[n] = {}
            for o, (code, text, words) in got.items():
                e = p.answer(raw, o); same = code == e[0] and text.decode() == e[1]
                c[same] += 1; out[n][o] = [code, words]
                if not same: print("DIFFERENT", n, o, code, words[:150], "| page:", e[0], e[2][:80])
print(c); json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
