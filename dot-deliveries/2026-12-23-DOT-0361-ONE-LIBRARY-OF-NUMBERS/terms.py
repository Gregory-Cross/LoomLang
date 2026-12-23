import json,pathlib,sys
q=pathlib.Path(sys.argv[1]);d=q/'delivery';defs=json.loads((d/'LIBRARY.json').read_text())['program']['definitions'];pub=set(json.loads((d/'NAMES.json').read_text())['public'])
# human-reviewed short domains; private paths do not promise malformed-value behavior.
des={
'add':('two signed rows','signed sum','A'),'sub':('two signed rows','signed difference','A'),'cmp':('two signed rows','order tag','A'),'mul':('two signed rows','signed product','L'),'div':('two signed rows','signed quotient/remainder, (0,a) at divisor0','L'),'check':('four signed rows a,b,q,r','0/1 exact Euclidean relation','L'),'fromnat':('natural','signed nonnegative','A'),'neg':('signed row','signed negation','A'),'size':('signed row','absolute natural magnitude','A'),
'check_core':('validated a,b,q,r','0/1 using ordered heads','L'),'checkneg':('negative dividend magnitude, positive divisor, candidate q,r naturals','0/1 negative-dividend equation','L'),'checkpos':('nonnegative dividend magnitude, positive divisor, candidate q,r naturals','0/1 positive-dividend equation','L'),
'diff':('naturals x,y','signed x−y','A'),'mixed':('naturals x,y representing x and −y−1','signed sum','A'),'mulmix':('natural x,y representing x and −y−1','signed product','L'),'nmul':('two naturals','natural product via smaller factor ladder','L'),'ladder':('natural n, positive step, natural weight','(weight·floor(n/step), remainder)','L'),'packneg':('natural magnitude','signed negative (zero canonical)','A'),
'divpp':('natural quotient/remainder after nonnegative case','signed quotient/remainder','A'),'divpn':('natural quotient/remainder after nonnegative case with negative divisor','signed adjusted quotient/remainder','A'),'divnp':('natural quotient/remainder and positive divisor magnitude, negative dividend','signed adjusted quotient/remainder','A'),'divnn':('natural quotient/remainder and positive divisor magnitude, both negative','signed adjusted quotient/remainder','A'),
'z_isnat':('admitted value','0/1 natural kind','A'),'z_isint':('admitted value','0/1 signed row with natural payload','A'),'z_order_eq':('admitted value','0/1 order equal with empty payload','A'),'z_order_nat':('admitted value','0/1 order equal or greater with empty payload','A'),
'main':('legacy integer command envelope','dispatch public integer result or refusal','L'),'frac_z_main':('legacy fraction command envelope','dispatch public fraction result or refusal','HARM'),
'frac_fromint':('signed row','qout canonical integer/1','A'),'frac_read':('raw signed pair and natural denominator','qout reduced fraction, error at denominator0','G'),
'frac_neg':('canonical fraction','qout negation','G'),'frac_inv':('canonical fraction','qout reciprocal or zero error','G'),'frac_add':('two canonical fractions','qout reduced sum','G'),'frac_sub':('two canonical fractions','qout reduced difference','G'),'frac_mul':('two canonical fractions','qout reduced product','G'),'frac_div':('two canonical fractions','qout quotient or zero error','G'),'frac_cmp':('two canonical fractions','qout order','G'),
'frac_gcdpublic':('two naturals','natural gcd or qout.2','G'),'frac_harmeach':('natural n','qout harmonic reduced each step','HARM'),'frac_harmfinal':('natural n','qout harmonic reduced at end','HARM'),
'frac_checkadd':('canonical a,b, raw well-kinded c, signed u,v','0/1 exact sum + Bezout','G'),'frac_checkmul':('canonical a,b, raw well-kinded c, signed u,v','0/1 exact product + Bezout','G'),'frac_solve':('six canonical fractions','qout (x,y,1) or singular error','G'),
'frac_addcore':('canonical proven a,b','canonical sum','G'),'frac_subcore':('canonical proven a,b','canonical difference','G'),'frac_mulcore':('canonical proven a,b','canonical product','G'),'frac_cmpcore':('canonical proven a,b','order tag via cross products','L'),'frac_divcore':('canonical proven a,b','qout quotient/zero error','G'),'frac_invcore':('canonical proven nonzero or zero fraction','qout inverse or zero error','G'),'frac_negcore':('canonical proven fraction','fraction with negated numerator','A'),'frac_eqcore':('canonical proven fractions','0/1 equality','L'),
'frac_bezout':('well-kinded c and signed u,v','0/1 Bezout identity','L'),'frac_eachwalk':('positive k, natural n, canonical accumulator','canonical harmonic accumulation','HARM'),'frac_finalwalk':('positive k, natural n, raw positive-denominator accumulator','canonical final harmonic','HARM'),
'frac_err':('valid nonzero status code','qout.1 or .2','A'),'frac_gcd':('two naturals','gcd via Euclidean remainder','G'),'frac_isint':('admitted value','0/1 signed kind','A'),'frac_isnat':('admitted value','0/1 natural kind','A'),
'frac_magpack':('signed n and natural x','signed x carrying n sign, canonical zero','A'),'frac_nat_eq':('admitted a,b','0/1 natural equal','A'),'frac_order_eq':('admitted value','0/1 equal order tag','A'),
'frac_quot':('natural n, positive d','floor quotient','L'),'frac_rem':('natural n, positive d','remainder by doubling','L'),'frac_rawadd':('well-kinded positive-denominator pairs','unreduced sum','L'),'frac_rawsub':('well-kinded positive-denominator pairs','unreduced difference','L'),'frac_rawmul':('well-kinded positive-denominator pairs','unreduced product','L'),
'frac_rawstatus':('admitted candidate fraction','status 0 valid raw/1 zero denominator/2 malformed','A'),'frac_status':('admitted candidate fraction','status incl reduced gcd test','G'),'frac_normal':('well-kinded positive-denominator pair','canonical fraction','G'),'frac_red':('signed numerator, positive natural denominator','canonical fraction','G'),'frac_recipval':('canonical nonzero fraction','canonical reciprocal','A'),
'frac_solvevalid':('six validated canonical fractions','qout verified solution or singular','G'),
'frac_z_add':('validated signed rows','unguarded signed sum','A'),'frac_z_sub':('validated signed rows','unguarded signed difference','A'),'frac_z_cmp':('validated signed rows','unguarded order','A'),'frac_z_mul':('validated signed rows','unguarded product','L'),'frac_z_neg':('validated signed row','unguarded negation','A'),'frac_z_size':('validated signed row','unguarded natural magnitude','A'),'frac_z_fromnat':('validated natural','unguarded signed row','A')
}
des.pop('frac_order_eq',None)
assert set(des)==set(defs),(set(defs)-set(des),set(des)-set(defs))
with (d/'TERMS.tsv').open('w') as f:
 f.write('Definition\tVisibility\tInput\tOutput\tWrong input / refusal\tPrice bound class (PRICE.md)\n')
 for k in sorted(defs):
  a,b,c=des[k]
  if k in pub:
   wrong='0 rejects malformed/false' if k in ('check','frac_checkadd','frac_checkmul') else 'qout.2 malformed/noncanonical; qout.1 zero where applicable; qout.3 singular solve' if k.startswith('frac_') else 'option.0(empty) malformed'
  elif k in ('z_isint','z_isnat','z_order_eq','z_order_nat','frac_isint','frac_isnat','frac_nat_eq','frac_order_eq','frac_rawstatus','frac_status'):wrong='kind/status predicate itself checks admitted inputs'
  else:wrong='private; outside domain no result or bound promised (may refuse/stop or plausible wrong value)'
  f.write('\t'.join([k,'public' if k in pub else 'private',a,b,wrong,c])+'\n')
# verify recursion SCCs via reachability
from integrate import calls
edges={k:calls(v) for k,v in defs.items()}
def reached(k):
 s=set();todo=list(edges[k])
 while todo:
  x=todo.pop()
  if x in s:continue
  s.add(x);todo.extend(edges[x]-s)
 return s
assert not any(k!=j and k in reached(j) for k in edges for j in reached(k))
print('self-recursive:',[k for k in edges if k in reached(k)])
print(len(defs),'definitions;',sum(len(v['sites'])for v in defs.values()),'sites')
