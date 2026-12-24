"""Reference-only supplementary model: add unreachable catch-all to permit C lowering,
then remove the surrogate head from the MODEL ONLY. Original C not available;
never claim text correspondence. Try original reference records."""
import panel,copy,json,collections
from panel import a1_emit,rule_reader,sha,actual,compare
import failure_model
def main():
 c=collections.Counter()
 for name,raw,d in panel.stored():
  try:a1_emit.emit(raw,'production');continue
  except ValueError as e:
   if str(e)!='a definition by rules that may not match not supported yet':continue
  z=copy.deepcopy(d);added=[]
  for nm,fn in z['program']['definitions'].items():
   if 'rules' not in fn or any(all(p[0]=='var' for p in r['patterns']) for r in fn['rules']):continue
   # append new otherwise rule and one unique literal site; only to enable model lowering.
   s='dotfailbody';assert s not in fn['sites'];label=next(iter(z['pool']))
   fn['sites'][s]=['literal',label];fn['rules'].append(dict(patterns=[['var','dotfail'+str(j)] for j in range(len(fn['parameters']))],body=s));added.append(nm)
  try:
   b=a1_emit.emit((json.dumps(z,separators=(',',':'))+'\n').encode(),'production')[0];m=rule_reader.read(b,z)
   for nm in added:
    r=m['rows'][m['roots'][nm]];r['heads'].pop()
   ma=failure_model.Machine(m,d);e,end,s,n=ma.run();c['candidate']+=1
  except Exception as e:print(name,'model outside',type(e).__name__,str(e)[:120]);c['outside']+=1;continue
  for obs in ('ordinary','linked-exact'):
   stat,real=actual(raw,d,obs)
   if stat!='admitted':c[stat]+=1;continue
   pred=ma.printer.render(obs,end,s);line,why=compare(pred,real);c['exact' if why=='exact' else 'diff']+=1;print(name,obs,line,why,sha(pred),sha(real))
 print('counts',dict(c))
if __name__=='__main__':main()
