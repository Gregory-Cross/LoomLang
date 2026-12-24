"""New-file-only proposed Linux helper package and one documentation link."""
import pathlib,difflib,hashlib,json,sys,subprocess,shutil
Q=pathlib.Path(sys.argv[1]);D=Q/'delivery';dest=pathlib.Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
root='docs/start/linux-compile/'
files={'compile-linux.py':(D/'compile-linux-r4.py').read_bytes(),
 'README.md':(D/'PAGE-FINAL.md').read_bytes().replace(b'compile-linux-r4.py',b'compile-linux.py')}
for p in [D/'SOURCE-BINDINGS.json',D/'REFERENCE-PROFILE.json',*sorted(D.glob('BASE-SOURCE-*')), *sorted(D.glob('POST-SOURCE-*')),*sorted((D/'linux-shim').glob('*.h'))]:
 files[str(p.relative_to(D))]=p.read_bytes()
P=D/'patches';P.mkdir(exist_ok=True)
for i,(n,b) in enumerate(files.items(),1):
 rel=root+n;s=b.decode('utf8').splitlines(keepends=True);assert s[-1].endswith('\n')
 header=f'diff --git a/{rel} b/{rel}\nnew file mode 100644\n'
 patch=header+''.join(difflib.unified_diff([],s,fromfile='/dev/null',tofile='b/'+rel))
 (P/(f'{i:02}-new.patch')).write_text(patch)
base=(Q/'inputs/docs/start/RUN.md').read_text();label='## The reference evaluator, on Linux\n'
new=base.replace(label,label+'\nFor the separate Linux development compiler recipe, see [Compile on Linux](linux-compile/README.md). It is not an installed Windows compiler check.\n',1)
assert base!=new
rel='docs/start/RUN.md';patch='diff --git a/'+rel+' b/'+rel+'\n'+''.join(difflib.unified_diff(base.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/'+rel,tofile='b/'+rel))
(P/'99-doc-link.patch').write_text(patch)
q=dest/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(base)
for p in sorted(P.glob('*.patch')):
 assert p.stat().st_size<=90000,p
 subprocess.run(['git','apply','--check',str(p.resolve())],cwd=dest,check=True)
 subprocess.run(['git','apply',str(p.resolve())],cwd=dest,check=True)
for n,b in files.items():assert (dest/root/n).read_bytes()==b,n
assert q.read_text()==new
print('verified only new helper files',len(files),'and one documentation link; exact postimage; no Git writes')
