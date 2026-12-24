"""Freeze exact harmless semantic source substitutions for the independent reduced evaluator.
We do not run the mutants on arbitrary C/code; only legitimate bounded mathematical E4 data.
"""
from pathlib import Path
import sys,json,hashlib
source=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir()
s=source.read_text(); assert hashlib.sha256(source.read_bytes()).hexdigest()=='2183d61199e0a4f8b2ba54ce57bd22cbbc9cf0e226663e04d5cdcf17729dd27e'
# each one replaces a uniquely occurring source fragment; selected comparisons of legitimate math.
faults=[
 ('F1','reuse earlier formation identity',"sub rr(){['formed',++$formed]}","sub rr(){++$formed; ['formed',1]}",'public envelope','formation'),
 ('F2','zero division forms fresh quotient instead of standing',"T([$zero,$X],rr())","T([N(0,rr()),$X],rr())",'public envelope','divmod'),
 ('F3','short division forwards old remainder instead of fresh',"my $r=N($x,rr());T([$q,$r],rr())","my $r=$X;T([$q,$r],rr())",'public envelope','divmod'),
 ('F4','zero shift one extra work step',"1+4*bits(6)+1,1,sub{N(0,rr())}","1+4*bits(6)+2,1,sub{N(0,rr())}",'price','shl'),
 ('F5','far right shift one extra step',"($R,$T,$g)=(1,4*bits(2*($a+2)),1)","($R,$T,$g)=(1,4*bits(2*($a+2)),2)",'price','shr'),
 ('F6','xor confused with or',"$n=$x->copy->bxor($y)","$n=$x->copy->bior($y)",'answer','xor'),
 ('F7','wrong kind incorrectly charges one construction',"$a+$b+1,0,sub{$none}","$a+$b+1,1,sub{$none}",'price','wrong-kind'),
 ('F8','construction refusal erroneously debits work',"if($C<$c){$stop={axis=>'construction'}","if($C<$c){$W=$W-$w;$stop={axis=>'construction'}",'price','construction'),
 ('F9','selected availability sampled at end',"@{$sample//[[0,0],[$W,$C]]}","@{[$sample?$sample->[0]:[0,0],[$W,$C]]}",'projection','sample'),
 ('F10','paid ordinary call charges arity instead of one',"pay($def,$occ,$act,$t,1,0,sub{$args[0]})","pay($def,$occ,$act,$t,scalar(@args),0,sub{$args[0]})",'price','call')]
rows=[]
for id,desc,a,b,field,focus in faults:
 assert s.count(a)==1,(id,s.count(a))
 t=s.replace(a,b);dst=out/(id+'.pl');dst.write_text(t)
 rows.append(dict(id=id,description=desc,replace=a,by=b,field=field,focus=focus,sha256=hashlib.sha256(dst.read_bytes()).hexdigest()))
(out/'MUTANTS.json').write_text(json.dumps(rows,indent=2)+'\n')
