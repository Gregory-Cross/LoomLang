import sys,pathlib,importlib.util,shutil,subprocess,os
q=pathlib.Path(__file__).resolve().parents[1]; inp=q/'inputs/reference/ocaml'; build=q/'build';build.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('bound_runner',inp/'run.py');m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
m.stage_sources(build,False,m.lock_entries(m.SOURCE_LOCK+m.SWITCH_LOCKS['regular'],18))
shutil.copyfile(q/'inputs/dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/evaluator/compat.ml',build/'compat.ml')
p=build/'program.ml';s=p.read_text();(q/'staged-before.ml').write_text(s)
