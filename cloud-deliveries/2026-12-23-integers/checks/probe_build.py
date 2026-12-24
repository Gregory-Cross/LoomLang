"""Build the probe image on Linux.   probe_build.py TREE OUT"""
import runpy,sys,pathlib,subprocess
tree,out=map(pathlib.Path,sys.argv[1:3]); r=runpy.run_path(str(tree/'reference/ocaml/run.py')); out.mkdir()
locks=r['lock_entries'](r['SOURCE_LOCK']+r['SWITCH_LOCKS']['probe'],18); r['stage_sources'](out,True,locks)
for n,(z,d) in r['PROBE_SOURCES'].items(): assert r['binding'](out/n,n)==r['expected_binding'](n,(z,d)),n
q=(tree/'reference/ocaml/linux-quickstart.py').read_text(); compat=q.split('write_text("""',1)[1].split('""")',1)[0]; (out/'compat.ml').write_text(compat)
def cc(*a): subprocess.run(['ocamlopt',*a],cwd=out,check=True)
cc('-c','compat.ml')
for m in r['MODULES']:
    if (out/(m+'.mli')).exists(): cc('-open','Compat','-c',m+'.mli')
    cc('-open','Compat','-c',m+'.ml')
cc('-o','evaluator','compat.cmx',*(m+'.cmx' for m in r['MODULES'])); print('probe image built')
