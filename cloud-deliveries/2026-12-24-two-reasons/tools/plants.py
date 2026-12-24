"""The same exchange planted in the sources of the reference evaluator (four plants, built in scratch folders).
python3 -B tools/plants.py EV-FOLDER TESTS-FOLDER RUN.PY SCRATCH     EV-FOLDER: what linux-quickstart.py built"""
import runpy, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
EV, TESTS, RUN, OUT = map(Path, sys.argv[1:]); MODS = [m + '.cmx' for m in ['compat', *runpy.run_path(str(RUN))['MODULES']]]
CALL = '    before_quote ~definition ~occurrence ~kind ~visit ~activation ~source ~pending_arguments ~pending_construction;\n    let quote = match !at_quote'
PLANTS = {
 'reads, calls, formations: the balance before the stop before the quote': (CALL, '    (let aw,ac = Core.available a in if Nat.compare (fst q) aw <= 0 && Nat.compare (snd q) ac <= 0 then\n' + CALL.replace(';\n', ');\n', 1)),
 'all kinds but add to xor: a stop at `hold` or `commit` before the test of work': ('      Core.stop view;\n      let refused = record false ~phase ~fragments:[quoted; check] ~terminal:(obj ["stop", stop]) in',
   '      Core.stop view;\n      List.iter (fun at -> match scheduled definition occurrence visit at with Some cause -> let stop = host_stop definition occurrence visit at cause in\n'
   '        emit out (record false ~phase:"HostStop" ~fragments:[quoted; check] ~terminal:(obj ["stop",stop])); raise (Boundary (cause,stop)) | None -> ()) [false; true];\n'
   '      let refused = record false ~phase ~fragments:[quoted; check] ~terminal:(obj ["stop", stop]) in'),
 'add, sub, the sized of the seven: a stop at `commit` before the test of work': ('    let cut_for_work work_short certificate =\n',
   '    let cut_for_work work_short certificate =\n      (match scheduled definition occurrence visit true with Some cause -> raise (Boundary (cause,host_stop definition occurrence visit true cause)) | None -> ());\n'),
 'the same: a stop at `hold` before the test of construction': ('      let short = construction_short construction in\n',
   '      (match scheduled definition occurrence visit false with Some cause -> raise (Boundary (cause,host_stop definition occurrence visit false cause)) | None -> ());\n      let short = construction_short construction in\n')}
def one(job):
    i, (name, (a, b)) = job; at = OUT / ('plant%d' % i)
    if at.exists(): shutil.rmtree(at)
    shutil.copytree(EV, at); p = at / 'program.ml'; t = p.read_text(encoding='utf-8'); assert t.count(a) == 1, (name, t.count(a)); p.write_text(t.replace(a, b), encoding='utf-8')
    for c in (['-c', 'program.ml'], ['-c', 'driver.ml']): subprocess.run(['ocamlopt', '-w', '-a', '-open', 'Compat', *c], cwd=at, check=True)
    subprocess.run(['ocamlopt', '-w', '-a', '-o', 'evaluator', *MODS], cwd=at, check=True)
    subprocess.run([sys.executable, '-B', str(TESTS / 'run.py'), '--set', 'large', '--jobs', '2', '--show', '9999', '--out', str(at / 'report'), '--cmd', f'{at}/evaluator {{key}} {{observer}} program-stdin {{bytes}}'], capture_output=True)
    return name, sorted({l.split('\t')[1] for l in (at / 'report').read_text(encoding='utf-8').split('\n') if l.startswith(('different', 'incomplete'))})
if __name__ == '__main__':
    bad = 0
    with ThreadPoolExecutor(4) as ex:
        for name, got in ex.map(one, enumerate(PLANTS.items())):
            new = [n for n in got if n.startswith('meets-')]; old = [n for n in got if n not in new]; bad += not new
            print(name + '\n   older documents that notice it:', ' '.join(old) or 'none', '\n   new ones:', ' '.join(new) or 'NONE')
    sys.exit(bool(bad))
