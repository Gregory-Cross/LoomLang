"""Create exact one-site variants, preserving all wrote sites. The local negative
proof should no longer elaborate at the changed return; compiled mutant program is
not published. Full semantic counterexamples already bound in 0547."""
import pathlib,sys,json,copy,subprocess,hashlib
root=pathlib.Path(sys.argv[1]);output=pathlib.Path(sys.argv[2]);output.mkdir(exist_ok=True)
src=root/'examples/08-prime-proof-tree/program.json'
prior=next((root/'dot-deliveries').glob('*0547*'))
p=json.loads(src.read_text())
faults=[('prime','s27','PrimeReject','prime_leaf_wrong'),('prime','s134','PrimeReject','prime_node_final_wrong'),('rows','s173','RowsBase','rows_done0'),('rows','s140','RowsReject','rows_bad_power'),('rows','s130','RowsReject','rows_bad_child')]
for j,(d,s,f,t) in enumerate(faults):
 m=copy.deepcopy(p);m['program']['definitions'][d]['sites'][s]=['literal','true']
 dst=output/f'Mutant{j}.json';dst.write_text(json.dumps(m))
 q=output/f'PrimeProgram{j}.lean'
 q.write_bytes(subprocess.check_output([sys.executable,'-B',str(prior/'resolve.py'),str(dst)]))
 print(json.dumps(dict(i=j,definition=d,site=s,module=f,theorem=t,mutant_sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),ast_sha256=hashlib.sha256(q.read_bytes()).hexdigest())))
