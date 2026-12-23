from pathlib import Path
import importlib.util,hashlib,json,sys,shutil,re,difflib
p=Path(__file__).resolve().parent;d=p.parent/'delivery'
base=p/'reference/ocaml'
sha=lambda b:hashlib.sha256(b).hexdigest()
def mod(path):
 spec=importlib.util.spec_from_file_location('bound_run',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def make_sources(reader,packing):
 nat=(base/'src/nat.ml').read_text();mli=(base/'src/nat.mli').read_text();core=(base/'src/core.ml').read_text()
 if reader:
  marker='let bits x = of_int (width_count x)'
  assert nat.count(marker)==1
  nat=nat.replace(marker,(p/'unpack-method.txt').read_text()+'\n'+marker)
  marker='val bits : t -> t'
  assert mli.count(marker)==1
  mli=mli.replace(marker,'''val to_binary_digits : t -> bool array
(** Fresh least-significant-first canonical binary digits; zero has empty backing. *)

'''+marker)
  if reader=='R2':
   start=nat.index('let decode_decimal s =');end=nat.index('let of_decimal s =')
   nat=nat[:start]+(p/'decode-buffer-method.txt').read_text().replace('let decode_decimal_buffer s =','let decode_decimal s =',1)+nat[end:]
  marker='''then make_value digits empty_bits
  else
    let quotient = Bytes.of_string digits in'''
  assert core.count(marker)==1
  core=core.replace(marker,'''then make_value digits empty_bits
  else if n > 9 then
    (* Validation above is unchanged. The decimal spelling is also the existing identity. *)
    (match Nat.decode_decimal digits with
     | Ok x -> make_value digits (Nat.to_binary_digits x)
     | Error _ -> invalid_arg "Core.value: expected canonical decimal")
  else
    let quotient = Bytes.of_string digits in''')
 if packing:
  marker='let limb (a : t) i ='
  assert nat.count(marker)==1
  nat=nat.replace(marker,(p/'pack-method.txt').read_text()+'\n'+marker)
  marker='type decimal_error ='
  assert mli.count(marker)==1
  mli=mli.replace(marker,'''val of_binary_digits : bool array -> t
(** Pack least-significant-first bits into fresh normalized limbs.
    Empty and all-zero input represent zero; the input is never modified. *)

'''+marker)
  start=core.index('    let n = ref Nat.zero in',core.index('let of_bits_with_zero'))
  end=core.index('\n\n(* The B8 digit protocol',start)
  old=core[start:end];assert old.endswith('make_value (Nat.to_decimal !n) bits')
  core=core[:start]+'    make_value (Nat.to_decimal (Nat.of_binary_digits bits)) bits'+core[end:]
 return {'nat.ml':nat.encode(),'nat.mli':mli.encode(),'core.ml':core.encode()}
def diffs(left,right,files):
 return ''.join(''.join(difflib.unified_diff(left[f].decode().splitlines(True),right[f].decode().splitlines(True),'a/reference/ocaml/src/'+f,'b/reference/ocaml/src/'+f,n=2)) for f in files if left[f]!=right[f])
def variant(tag,reader,packing):
 src=make_sources(reader,packing); out=p/f'{tag}-source'; out.mkdir()
 shutil.copytree(base,out/'reference/ocaml')
 root=out/'reference/ocaml'
 before={f:(base/'src'/f).read_bytes() for f in src}
 runner=(root/'run.py').read_text()
 for f,b in src.items():
  old=before[f]
  lock=f'{sha(old)} {len(old)} {f}';replacement=f'{sha(b)} {len(b)} {f}'
  assert runner.count(lock)==1
  runner=runner.replace(lock,replacement)
  (root/'src'/f).write_bytes(b)
 (root/'run.py').write_text(runner)
 m=mod(root/'run.py'); orig=mod(base/'run.py')
 # All guard markers retained verbatim and in same order, including all lexical validation.
 old_marks=[x[0] for x in orig.guard_markers(before['core.ml'])]
 new_marks=[x[0] for x in m.guard_markers(src['core.ml'])]
 assert old_marks==new_marks
 stages=[]
 for prof in ('regular','probe'):
  locks=m.lock_entries(m.SOURCE_LOCK+m.SWITCH_LOCKS[prof],18)
  for name,lock in locks.items():
   b=(root/'src'/('probe_switch_'+prof+'.ml' if name.name=='probe_switch.ml' else name.name)).read_bytes()
   assert (len(b),sha(b))==(lock['bytes'],lock['sha256'])
  stage=p/f'{tag}-{prof}-stage';stage.mkdir()
  names=m.stage_sources(stage,prof=='probe',locks)
  actual=[m.binding(stage/n,n) for n in names]
  ex={name.as_posix():val for name,val in locks.items()}
  ex.update({n:dict(path=n,bytes=size,sha256=h) for n,(size,h) in (m.PROBE_SOURCES if prof=='probe' else m.REGULAR_SOURCES).items()})
  # Need change derived regular/probe locks only for core; all others exactly raw/static.
  for row in actual:
   n=row['path']
   if n=='core.ml':
    old=ex[n];new=(row['bytes'],row['sha256'])
    old_line=f"'core.ml': ({old['bytes']}, '{old['sha256']}')"
    new_line=f"'core.ml': ({new[0]}, '{new[1]}')"
    assert runner.count(old_line)==1
    runner=runner.replace(old_line,new_line)
   else: assert row==ex[n],(tag,prof,n,row,ex[n])
  stages.append(dict(profile=prof,files=actual,old_core_lock=ex['core.ml'],new_core_lock=next(x for x in actual if x['path']=='core.ml')))
 (root/'run.py').write_text(runner)
 m=mod(root/'run.py')
 for st in stages:
  prof=st['profile'];locks=m.lock_entries(m.SOURCE_LOCK+m.SWITCH_LOCKS[prof],18)
  ex={name.as_posix():val for name,val in locks.items()}
  ex.update({n:dict(path=n,bytes=size,sha256=h) for n,(size,h) in (m.PROBE_SOURCES if prof=='probe' else m.REGULAR_SOURCES).items()})
  assert all(row==ex[row['path']] for row in st['files'])
 # Rebinding worksheet only, not source-gate acceptance.
 (p/f'{tag}-bindings.json').write_text(json.dumps(dict(variant=tag,reader=reader,packing=packing,core_guards_retained=len(old_marks),stages=stages,runner_sha256=sha((root/'run.py').read_bytes())),indent=2)+'\n')
 # Source-only changes and separate runner pin changes.
 (p/f'{tag}-source.patch').write_text(diffs(before,src,list(src)))
 (p/f'{tag}-pins.patch').write_text(''.join(difflib.unified_diff((base/'run.py').read_text().splitlines(True),runner.splitlines(True),'a/reference/ocaml/run.py','b/reference/ocaml/run.py',n=1)))
 print(tag,reader,packing,'18x2 stage locks verified, guard markers retained',len(old_marks))
if __name__=='__main__':
 for tag,r,k in [('W',None,False),('P',None,True),('R1','R1',False),('R2','R2',False),('C1','R1',True),('C2','R2',True)]:
  variant(tag,r,k)
