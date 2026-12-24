from pathlib import Path
import sys,hashlib,json
s=Path(sys.argv[1]).read_text();d=Path(sys.argv[2]);d.mkdir()
faults=[
('F1','profile dispatch','const PROFILES = ["a3a-pair", "a3b-pair", "a4-pair"];','const PROFILES = ["a3a-pair", "a3b-pair"];','all-mul-hold','kind'),
('F2','product reserve one too high','R=a+b; T=R+8n*p; gamma=a*b+2n*R;','R=a+b+1n; T=R+8n*p; gamma=a*b+2n*R;','all-mul-hold','paid'),
('F3','zero division fresh zero instead of standing','this.form(tuple([this.zero,x]))','this.form(tuple([this.form(natural(0n)).value,x]))','divmod-0-0-F','names'),
('F4','positive division names remainder before quotient','const q=this.form(natural(x.value/y.value)).value;\n          const r=this.form(natural(x.value%y.value)).value;','const r=this.form(natural(x.value%y.value)).value;\n          const q=this.form(natural(x.value/y.value)).value;','all-short-before-quote','names'),
('F5','zero shift pays an extra step','R=1n;T=4n*bits(2n*(R+2n));gamma=1n;c=1n;','R=1n;T=4n*bits(2n*(R+2n));gamma=2n;c=1n;','all-shl-hold','paid'),
('F6','far right shift extra step','gamma=near?b+R:1n;','gamma=near?b+R:2n;','all-far-hold','paid'),
('F7','xor yields or','case "xor": return numbers ? this.form(natural(x.value^y.value))','case "xor": return numbers ? this.form(natural(x.value|y.value))','all-xor-before-quote','outcome'),
('F8','hold interruption consumes grant','if (interrupt === "hold") return stop("interrupted hold", { kind: "stop", cause: schedule.cause });','if (interrupt === "hold") { this.work-=work; this.construction-=construction; return stop("interrupted hold", { kind: "stop", cause: schedule.cause }); }','all-mul-hold','paid')
]
rows=[]
for name,why,a,b,case,field in faults:
 assert s.count(a)==1,(name,s.count(a));p=d/(name+'.js');p.write_text(s.replace(a,b))
 rows.append({'id':name,'why':why,'before':a,'after':b,'case':case,'field':field,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(d/'MUTATIONS.json').write_text(json.dumps(rows,indent=2)+'\n')
