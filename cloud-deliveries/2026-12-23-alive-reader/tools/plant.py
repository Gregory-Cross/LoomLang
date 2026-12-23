"""python3 plant.py MERGED_TREE BUILD.py WORK [names] : each fault alone in the merged evaluator, built and compared with count.py on drawn programs.
A comparison that sees no fault proves nothing; here each fault must be seen."""
import sys, shutil, subprocess, concurrent.futures as F; sys.dont_write_bytecode = True
from pathlib import Path
LC = "(match live_check cost with"
FAULTS = {
 'division-no-check': (LC, "(match true, [] with"),
 'division-all-on-the-tuple': ("embody id part share [||]", "embody id part Nat.zero [||]", "embody w.count name own children", "embody w.count name cost children"),
 'division-parts-twice': ("embody w.count name own children", "embody w.count name cost children"),
 'division-shares-swapped': ("Some [|qr;rr|]", "Some [|fst qr,snd rr;fst rr,snd qr|]"),
 'division-check-before-construction': ("        let cost = Nat.of_int (B8.construction measured) in\n", "        let cost = Nat.of_int (B8.construction measured) in\n        (match live_check cost with true,_ -> () | _,fields -> fragment \"LiveCheck\" fields; let released = pair (Core.outstanding a) in Core.stop view; releases := [released]; refuse \"LiveCheck\" \"live\" (Some Nat.zero));\n"),
 'paired-rows-no-check': ("match live_check c with", "match true, [] with"),
 'sums-no-check': ("(match live_check construction with", "(match true, [] with"),
 'dead-values-stay': ("owners.alive <- Nat.sub_trunc owners.alive b.cost;", ""),
 'one-too-strict': ("let affordable = Nat.compare amount limit <= 0", "let affordable = Nat.compare amount limit < 0"),
 'jump-asks': ("if limited && not (Hashtbl.mem jumps (env.d.name, occurrence))", "if limited"),
 'keeps-nothing': ("then 1 + kept (List.length completed) else 0", "then 1 + 0*kept (List.length completed) else 0"),
 'equal-contents-twice': ("match Hashtbl.find_opt by_content key with", "match (if Hashtbl.length by_content > 3 then None else Hashtbl.find_opt by_content key) with"),
}
def job(a):
    name, tree, build, work = a; d = Path(work) / name; shutil.rmtree(d, ignore_errors=True); (d / 't').mkdir(parents=True); shutil.copytree(Path(tree) / 'reference', d / 't/reference')
    p = d / 't/reference/ocaml/src/program.ml'; s = p.read_text(); f = FAULTS[name]
    for x, y in zip(f[::2], f[1::2]):
        if s.count(x) != 1: return name, 'text found %d times: %s' % (s.count(x), x[:50])
        s = s.replace(x, y)
    p.write_text(s); b = subprocess.run([sys.executable, build, str(d / 't'), str(d / 'img')], capture_output=True, text=True)
    if b.returncode: return name, 'does not build: ' + (b.stdout + b.stderr)[-300:]
    code = "import sys; from draw import main; bad,t,_=main(sys.argv[1],'a4-live',40000,30,quiet=True,stop_at=5); print(len(bad),'differences in',t['runs'],'runs; first in',sorted({str(x) for b in bad[:9] for x in (b[3] if isinstance(b[3],list) else [b[-1]])}))"
    r = subprocess.run([sys.executable, '-B', '-c', code, str(d / 'img/evaluator')], capture_output=True, text=True); shutil.rmtree(d); return name, (r.stdout.strip().split('\n')[-1] if not r.returncode else r.stderr[-300:])
if __name__ == '__main__':
    with F.ThreadPoolExecutor(4) as e:
        for n, r in e.map(job, [(n, *sys.argv[1:4]) for n in (sys.argv[4:] or FAULTS)]): print('%-36s %s' % (n, r), flush=True)
