"""Exact bound 0571 failure model on E3 generated C; E4 compare semantic projection/paid pair only."""
import panel,sys,pathlib,json,collections,hashlib
from panel import q,tree,em,ref,stored,fresh,compare
old=next((q/'inputs/dot-deliveries').glob('*0571*'));sys.path.insert(0,str(old));import rule_reader,failure_model
def normalized(b):
 a=[json.loads(x) for x in b.splitlines()];end=a[-1].get('projection');paid=next((x.get('committed_pair') for x in reversed(a) if x.get('kind')=='private-event'),None)
 heads=[{k:x[k] for k in ('selection','target','rejected','selected','failure') if k in x} for x in a if x.get('transition')=='rule-selection']
 return end,paid,heads
def main(items,label):
 c=collections.Counter();why=collections.Counter();h=hashlib.sha256();ledger=[]
 for n,d in items:
  raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode();c['starts']+=1
  try:
   text=em.emit(raw,'production')[0];m=rule_reader.read(text,d);ma=failure_model.Machine(m,d,limit=10000);e,end,s,steps=ma.run();c['complete']+=1
  except Exception as e:why[type(e).__name__+':'+str(e)[:100]]+=1;ledger.append([n,'outside',type(e).__name__]);continue
  for obs in ('ordinary','linked-exact'):
   pred=ma.printer.render(obs,end,s);rc,real,err=panel.driver.reference(ref,raw,d,obs)
   yes=rc==0 and not err and pred==real;c['E3 exact' if yes else 'E3 diff']+=1
   if not yes:why[compare(pred,real)]+=1;ledger.append([n,obs,'E3',compare(pred,real)])
   d4=json.loads(raw);d4['context']['descriptors']['profile']='a4-pair';r4=(json.dumps(d4,ensure_ascii=False,separators=(',',':'))+'\n').encode();rc4,real4,er4=panel.driver.reference(ref,r4,d4,obs)
   eq=rc4==0 and not er4 and normalized(pred)==normalized(real4);c['E4 projected' if eq else 'E4 diff']+=1
   if not eq:ledger.append([n,obs,'E4 projected differs'])
   h.update(hashlib.sha256(pred).digest());h.update(hashlib.sha256(real).digest())
 print(label,'counts',sorted(c.items()),'why',why.most_common(10),'E3 pair digest',h.hexdigest(),flush=True)
 (q/'work'/f'model-{label}.json').write_text(json.dumps(ledger,indent=2)+'\n')
if __name__=='__main__':
 label=sys.argv[2];main(stored('a3b-pair') if label=='stored' else fresh(*map(int,label.split('-')),'a3b-pair'),label)
