from api import lib,model
import json
z=lib.z
a=(z(1),2);b=(z(1),3);c=(z(5),6)
cases=[
 ('unreduced-b','frac_checkadd',[a,(z(2),6),c,z(-1),z(1)]),
 ('extra-c-add','frac_checkadd',[a,b,(z(5),6,1),z(-1),z(1)]),
 ('bad-u','frac_checkadd',[a,(z(-1),2),(z(0),1),lib.Case('zrow',1,()),z(1)]),
 ('extra-c-mul','frac_checkmul',[a,b,(z(1),6,1),z(1),z(0)]),
 ('collision-zero','mul',[z(0),lib.Case('zrow',0,())])]
for k,op,args in cases:
 out,m=model(op,args);assert out==(0 if op.startswith('frac_check') else lib.NONE)
 print(json.dumps(dict(key=k,op=op,args=lib.pack(tuple(args)),expected=lib.pack(out),shown=lib.display(out),W=m.W,C=m.C,E=m.E),ensure_ascii=False))
