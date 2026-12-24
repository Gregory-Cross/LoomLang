import pathlib,json,subprocess,sys,hashlib
f=pathlib.Path('../../../examples/09-shortest-walk/program.json')
old=f.read_bytes()
print('original bytes',len(old),'sha256',hashlib.sha256(old).hexdigest())
base=subprocess.run(['lean','-j1','-s131072','checks/ShelfFull.lean'],capture_output=True,text=True,timeout=120)
print('original exit',base.returncode,base.stdout,base.stderr)
assert base.returncode==0
j=json.loads(old); s=j['program']['definitions']['walk']['sites']['s035']
assert s[0]=='prim' and s[1]=='add'
# Legal different operation at same site, same operand references.
s[1]='sub'
try:
 f.write_text(json.dumps(j,separators=(',',':')))
 p=subprocess.run(['lean','-j1','-s131072','checks/ShelfFull.lean'],capture_output=True,text=True,timeout=120)
 print('plant exit',p.returncode,p.stdout,p.stderr)
 assert p.returncode!=0 and 'full shelf program mismatch' in p.stdout+p.stderr
finally:f.write_bytes(old)
assert f.read_bytes()==old
print('restored exact byte identity')
