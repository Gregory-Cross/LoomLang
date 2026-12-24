"""Thirty questions, answers worked out by hand before the first run, and wrong evidence. S, N, L, M: solution, no solution, largest, smallest."""
from common import *
S0='system.0(⟨⟩)';N1='system.1(⟨⟩)';B2='system.2(⟨⟩)';NO='truth.0(⟨⟩)'
def s(n,rows,pt): return {'question':{'unknowns':n,'rows':rows,'claim':'solution'},'evidence':{'point':pt}}
def none(n,rows,y): return {'question':{'unknowns':n,'rows':rows,'claim':'no solution'},'evidence':{'multipliers':y}}
def best(n,rows,of,v,pt,y,c='largest'): return {'question':{'unknowns':n,'rows':rows,'claim':c,'of':of,'value':v},'evidence':{'point':pt,'multipliers':y}}
box=[[[1,1],'<=',4],[[1,0],'<=',3],[[1,0],'>=',0],[[0,1],'>=',0]]
tri=[[[1,-1],'<',0],[[0,1],'<',5],[[1,0],'>',4]]
Q=[
('3x<=2 at 2/3, on the border',s(1,[[[3],'<=',2]],['2/3']),S0),
('3x<2 at 2/3 fails, 0.66 does',s(1,[[[3],'<',2]],['0.66']),S0),
('no unknowns, 0<=0',s(0,[[[],'<=',0]],[]),S0),
('no unknowns, 0<=-1',none(0,[[[],'<=',-1]],[1]),N1),
('no unknowns, 0<0',none(0,[[[],'<',0]],[1]),N1),
('no unknowns, 0=5: multiplier -1',none(0,[[[],'=',5]],[-1]),N1),
('no rows, two unknowns',s(2,[],[0,'-7/3']),S0),
('no rows, no unknowns',s(0,[],[]),S0),
('no rows: largest of 0 is 0',best(2,[],[0,0],0,[5,5],[]),B2),
('x<1 and x>1',none(1,[[[1],'<',1],[[1],'>',1]],[1,-1]),N1),
('x<=1 and x>=1 has 1',s(1,[[[1],'<=',1],[[1],'>=',1]],[1]),S0),
('x<=1 and x>1: one strict row is enough',none(1,[[[1],'<=',1],[[1],'>',1]],[1,-1]),N1),
('x<=1 and x>=2',none(1,[[[1],'<=',1],[[1],'>=',2]],[1,-1]),N1),
('x=y, y=z, x>z',none(3,[[[1,-1,0],'=',0],[[0,1,-1],'=',0],[[1,0,-1],'>',0]],[1,1,-1]),N1),
('x+y=1, x-y=1, y>0',none(2,[[[1,1],'=',1],[[1,-1],'=',1],[[0,1],'>',0]],['1/2','-1/2',-1]),N1),
('x+y=1, x-y=1, y>=0',s(2,[[[1,1],'=',1],[[1,-1],'=',1],[[0,1],'>=',0]],[1,0]),S0),
('open triangle 4<x<y<5',s(2,tri,['4.2','4.4']),S0),
('open triangle, 4<x<y<4',none(2,[tri[0],[[0,1],'<',4],tri[2]],[1,1,-1]),N1),
('Farkas in the plane: x+2y<=1, x>=1, y>=1/3',none(2,[[[1,2],'<=',1],[[1,0],'>=',1],[[0,1],'>=','1/3']],[1,-1,-2]),N1),
('largest 2x+y in the box',best(2,box,[2,1],7,[3,1],[1,1,0,0]),B2),
('smallest 2x+y in the box',best(2,box,[2,1],0,[0,0],[0,0,2,1],'smallest'),B2),
('largest 2x+y=7 from two equations',best(2,[[[1,0],'=',3],[[0,1],'=',1]],[2,1],7,[3,1],[2,1]),B2),
('smallest x+y with fractions: 3x+y>=1, x+3y>=1',best(2,[[[3,1],'>=',1],[[1,3],'>=',1]],[1,1],'1/2',['1/4','1/4'],['1/4','1/4'],'smallest'),B2),
('x<1, largest of 0x is 0',best(1,[[[1],'<',1]],[0],0,[0],[0]),B2),
('twenty digits',s(1,[[[99999999999999999999],'<',99999999999999999999]],['0.99999999999999999999']),S0),
('1/3+1/3+1/3=1',s(3,[[[1,1,1],'=',1],[[1,0,0],'>','0.333'],[[1,0,0],'<','0.334'],[[0,1,-1],'=',0]],['1/3','1/3','1/3']),S0),
('a circle of three: x<y<z<x',none(3,[[[1,-1,0],'<',0],[[0,1,-1],'<',0],[[-1,0,1],'<',0]],[1,1,1]),N1),
('a circle with <= has solutions',s(3,[[[1,-1,0],'<=',0],[[0,1,-1],'<=',0],[[-1,0,1],'<=',0]],[7,7,7]),S0),
('two chambers of three, both by majority: no weights',none(7,[[[1,1,0,1,1,0,-1],'>=',0],[[0,1,1,0,1,1,-1],'>=',0],[[1,1,1,0,1,0,-1],'<',0],[[0,1,0,1,1,1,-1],'<',0]],[-1,-1,1,1]),N1),
('council of 5 and 10, weights 7 and 1, 39 needed',s(3,[[[5,4,-1],'>=',0],[[4,10,-1],'<',0],[[5,3,-1],'<',0]],[7,1,39]),S0),
]
W=[
('point beyond a strict border',s(1,[[[3],'<',2]],['2/3'])),
('0<=0 proves nothing',none(1,[[[1],'<=',1],[[1],'>=',1]],[1,-1])),
('all multipliers 0, a strict row among them',none(1,[[[1],'<',1],[[1],'>=',1]],[0,0])),
('strict row there, but its multiplier is 0',none(1,[[[1],'<=',1],[[1],'>=',1],[[1],'<',9]],[1,-1,0])),
('sign of an inequality turned',none(1,[[[1],'>=',0],[[1],'>=',2]],[1,-1])),
('a column left over',none(2,[[[1,1],'<=',0],[[1,0],'>=',1]],[1,-1])),
('claimed best value too large',best(2,box,[2,1],8,[3,1],[1,1,0,0])),
('claimed best value too small, point reaches it',best(2,box,[2,1],6,[3,0],[1,1,0,0])),
('the bound of an open row is never reached',best(1,[[[1],'<',1]],[1],1,[1],[1])),
('the same, point inside',best(1,[[[1],'<',1]],[1],1,['0.999'],[1])),
('largest and smallest mixed up',best(2,box,[2,1],7,[3,1],[1,1,0,0],'smallest')),
('unbounded: a point is no best value',best(1,[[[1],'>=',0]],[1],5,[5],[1])),
('0 = 5 shown with 1 in place of -1',none(0,[[[],'=',5]],[1])),
]
# not through the adapter: broken shapes, as values
z=lambda v:R.tag('signed',int(v<0),abs(v)); r=lambda j:R.tag('relation',j); e=lambda j,x:R.tag('evidence',j,x)
A=((z(1),z(1)),(z(-1),z(-1)));RR=(r(1),r(1))
good=(1,A,RR,e(1,(z(1),z(1))))
G=(z(1),z(1));AA=((z(1),z(1)),)
b=(1,AA,(r(0),),e(2,(G,1,(z(1),),(z(1),),1)))
SHAPES=[('well-formed none',good,N1),('well-formed best',b,B2),
('denominator 0',(1,((z(0),z(0)),),(r(0),),e(0,((z(1),),0))),NO),('0/0 on 0=5',(1,((z(0),z(5)),),(r(2),),e(0,((z(0),),0))),NO),
('point too long',(1,AA,(r(0),),e(0,((z(1),z(0)),1))),NO),('point too short',(1,AA,(r(0),),e(0,((),1))),NO),
('multipliers too short',(1,A,RR,e(1,(z(1),))),NO),('multipliers too long',(1,A,RR,e(1,(z(1),z(1),z(1)))),NO),
('a sign too few',(1,A,(r(1),),e(1,(z(1),z(1)))),NO),('a sign too many',(1,A,RR+(r(0),),e(1,(z(1),z(1)))),NO),
('a row too long',(1,(A[0]+(z(0),),A[1]),RR,e(1,(z(1),z(1)))),NO),('a row too short',(1,((z(1),),A[1]),RR,e(1,(z(1),z(1)))),NO),
('five fields',good+(0,),NO),('three fields',good[:3],NO),('n is no number',((),)+good[1:],'option'),
('minus 0 as multiplier on <',(1,A,RR,e(1,(R.tag('signed',1,0),z(1)))),NO),
('minus 0 in the rows',(1,((R.tag('signed',1,0),z(-1)),),(r(0),),e(1,(z(1),))),N1),
('goal multiplier 0',(1,AA,(r(0),),e(2,(G,0,(z(0),),(z(1),),1))),NO),
('best: goal too short',(1,AA,(r(0),),e(2,((z(1),),1,(z(1),),(z(1),),1))),NO),
('best: one multiplier too few',(1,AA,(r(0),),e(2,(G,1,(),(z(1),),1))),NO),
('a coefficient without a sign',(1,((1,z(1)),),(r(0),),e(0,((z(1),),1))),'any'),
('a fraction as coefficient',(1,(((1,2),z(1)),),(r(0),),e(0,((z(1),),1))),'any'),
('the signs are numbers',(1,A,(1,1),e(1,(z(1),z(1)))),'any')]
YES={S0,N1,B2}
def panel(prog=None,out=print):
    bad=0
    for t,d,want in Q:
        a,p,by,cl=mine(d,prog=prog); ok=a==want==cl; bad+=not ok; out(('ok   ' if ok else 'WRONG'),t,a,p)
    for t,d in W:
        a,p,by,cl=mine(d,prog=prog); ok=a==NO; bad+=not ok; out(('ok   ' if ok else 'WRONG'),'refused:',t,a,p)
    for t,v,want in SHAPES:
        a,p,by=raw(v,prog=prog); ok=a==want if want.startswith(('system','truth')) else a not in YES; bad+=not ok; out(('ok   ' if ok else 'WRONG'),'shape:',t,a,p)
    out(len(Q),'questions,',len(W),'wrong pieces of evidence,',len(SHAPES),'shapes:',bad,'wrong'); return bad
if __name__=='__main__': sys.exit(panel()>0)
