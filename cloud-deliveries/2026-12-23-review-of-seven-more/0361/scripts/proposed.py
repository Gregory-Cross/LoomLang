"""Inputs to add to the author's tests, each with its right answer (written by hand)."""
from interp import K,NONE;from oracle import Z,E,ok
u=();T=K('zrow',1,u);T0=K('zrow',0,u)
C=lambda *a:('check',list(map(Z,a)),0)
P=[C(20,8,1,12),C(8,8,0,8),C(20,-8,-1,12),C(8,-8,0,8),C(-4,8,-2,12),C(-8,8,-2,8),C(-8,-8,2,8),C(-4,-8,2,12),   # a = qb + r holds, r >= |b|, all four sign pairs
 C(-4,256,-2,252),C(5,0,1,5),C(0,0,1,0),C(-5,0,7,-5),C(-5,0,0,-4),C(-5,3,0,-5),C(5,-3,1,5),C(5,-3,1,8),C(0,-16,1,0),('check',[Z(-5),Z(0),Z(0),Z(-5)],1),
 ('frac_read',[(T0,1)],E(2)),('frac_read',[(T,1)],E(2)),('frac_read',[(Z(1),NONE)],E(2)),('frac_read',[(Z(1),u)],E(2)),
 ('frac_checkadd',[(Z(2),4),(Z(1),3),(Z(5),6),Z(-1),Z(1)],0),('frac_checkmul',[(Z(2),4),(Z(1),3),(Z(1),6),Z(1),Z(0)],0),('frac_checkmul',[(Z(1),2),(Z(2),6),(Z(1),6),Z(1),Z(0)],0),
 ('frac_checkmul',[(Z(0),1),(Z(1),3),(Z(0),1),T,Z(1)],0)]
