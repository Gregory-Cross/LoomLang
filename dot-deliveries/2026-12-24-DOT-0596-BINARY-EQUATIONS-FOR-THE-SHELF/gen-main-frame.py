import json,pathlib
p=pathlib.Path('q0596'); g=json.loads((p/'measurement/fold-e4.json').read_text())
d=g['program']['definitions']['main']; names=list(g['program']['definitions']);pool=g['pool']
def val(ref):
 v=pool[ref]
 if type(v)==int:return f'(.nat {v})'
 if v[0]=='tuple':return '(.tuple [])'
 return '(.case ⟨"'+v[1]+'", '+str(v[2])+'⟩ '+str(v[3])+' '+val(v[4])+')'
def tr(s,env):
 x=d['sites'][s];k=x[0]
 e=lambda a:tr(a,env)
 if k=='local':return 'some '+env[x[1]]
 if k=='literal':return 'some '+val(x[1])
 if k=='prim': 
  a,b=x[2];op=x[1];out={'add':'add','shl':'shl'}[op];return f'({e(a)}).bind fun a{s} => ({e(b)}).bind fun b{s} => some (primEvent .{out} a{s} b{s}).2'
 if k=='call':
  args=x[2];term=f'program.value {names.index(x[1])} ['+', '.join('a'+s+'_'+str(i) for i in range(len(args)))+']'
  for i in reversed(range(len(args))):term=f'({e(args[i])}).bind fun a{s}_{i} => {term}'
  return term
 if k=='length':return f'({e(x[1])}).bind fun a{s} => some (lengthEvent a{s}).2'
 if k=='get':return f'({e(x[1])}).bind fun a{s} => ({e(x[2])}).bind fun b{s} => some (getEvent a{s} b{s}).2'
 if k=='let':return f'({e(x[1])}).bind fun p{s} => '+tr(x[2],dict(env,**{'main.'+s:'p'+s}))
 if k=='case_of':
  body='none'
  for i,(j,z) in reversed(list(enumerate(x[3]))): body=f'if {j}=j{s} then ({tr(z,dict(env,**{"main."+s+".b"+str(i):"p"+s}))}) else {body}'
  return f'({e(x[1])}).bind fun w{s} => onCase ⟨"truth",2⟩ w{s} fun p{s} j{s} => {body}'
 raise ValueError(x)
# reduce syntactic some binds during generation for compactness? Lean dsimp after.
body=tr(d['root'],{'main.q':'v'}) if 'q' in d['parameters'] else tr(d['root'],{'main.'+d['parameters'][0]:'v'})
(p/'delivery/MainFrame.lean').write_text('import FoldProof\nnamespace LoomE4.Rows596\nset_option maxRecDepth 100000\nset_option maxHeartbeats 20000000\nnoncomputable def mainFrame (v:Value):Option Value := '+body+'\ntheorem frame_eq (v:Value): program.value 7 [v]=mainFrame v := by\n  rw [main_value,body_main,mainFrame]\n  rfl\nend LoomE4.Rows596\n')
