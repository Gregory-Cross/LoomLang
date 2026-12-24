"""Hand-designed mathematical claims frozen before finder/checker execution."""
import json,pathlib
D=pathlib.Path(__file__).resolve().parent
rows=[]
def add(name,a,claim,kind,proof,why):
 rows.append({'name':name,'coefficients':a,'known':kind,'expected':proof,'certificate':claim,'reason':why})
def e(name,a,p,s):
 add(name,a,{'claim':'eisenstein','prime':p,'shift':s},'irreducible','answer.1(⟨⟩)','Eisenstein directly or after shift')
def m(name,a,rows_):
 add(name,a,{'claim':'mod','rows':rows_},'irreducible','answer.2(⟨⟩)','complete field factorization with empty proper-degree intersection')
def one(name,a,p):m(name,a,[{'prime':p,'factors':[[x%p for x in a]]}])
def f(name,a,g,h):
 add(name,a,{'claim':'factors','left':g,'right':h},'reducible','answer.0(⟨⟩)','explicit product of monic proper factors')
e('e01-x2+2',[2,0,1],2,0)
e('e02-x2-2',[-2,0,1],2,0)
e('e03-x3+2',[2,0,0,1],2,0)
e('e04-x4+2',[2,0,0,0,1],2,0)
e('e05-x5+2',[2,0,0,0,0,1],2,0)
e('e06-cyclo3',[1,1,1],3,1)
e('e07-cyclo8',[1,0,0,0,1],2,1)
e('e08-cyclo5',[1,1,1,1,1],5,1)
e('e09-x2+5',[5,0,1],5,0)
e('e10-x3-5',[-5,0,0,1],5,0)
one('m01-x2- x+1',[1,-1,1],2)
one('m02-x2+1',[1,0,1],3)
one('m03-x2+4',[4,0,1],3)
one('m04-x2+x+3',[3,1,1],2)
one('m05-x3+x+1',[1,1,0,1],2)
one('m06-x3+x2+1',[1,0,1,1],2)
one('m07-x4+x+1',[1,1,0,0,1],2)
one('m08-x4+x3+1',[1,0,0,1,1],2)
m('m09-two-rows',[1,0,-7,3,1],[{'prime':2,'factors':[[1,1],[1,1,0,1]]},{'prime':3,'factors':[[1,0,1],[1,0,1]]}])
one('m10-x5+x2+1',[1,0,1,0,0,1],2)
f('f01-difference-squares',[-1,0,1],[-1,1],[1,1])
f('f02-square',[1,2,1],[1,1],[1,1])
f('f03-x3-x',[0,-1,0,1],[0,1],[-1,0,1])
f('f04-quadratic-square',[1,0,2,0,1],[1,0,1],[1,0,1])
f('f05-difference-quadratics',[4,0,-5,0,1],[-1,0,1],[-4,0,1])
f('f06-degree-five',[-1,1,-1,1,-1,1],[-1,1],[1,0,1,0,1])
f('f07-binomial-cube',[1,3,3,1],[1,1],[1,2,1])
# Exact finite rows for three irreducible biquadratic quartics (proof in PROOF.md).
add('u01-sqrt2-sqrt3',[1,0,-10,0,1],{'claim':'mod','rows':[{'prime':2,'factors':[[1,1]]*4},{'prime':3,'factors':[[1,0,1]]*2}]},'irreducible','0','both primes retain degree2')
add('u02-sqrt2-sqrt5',[9,0,-14,0,1],{'claim':'mod','rows':[{'prime':2,'factors':[[1,1]]*4},{'prime':5,'factors':[[3,0,1]]*2}]},'irreducible','0','biquadratic: both retain degree2')
add('u03-sqrt3-sqrt5',[4,0,-16,0,1],{'claim':'mod','rows':[{'prime':2,'factors':[[0,1]]*4},{'prime':3,'factors':[[1,0,1]]*2}]},'irreducible','0','biquadratic: both retain degree2')
assert len(rows)==30
bad=[]
def wrong(name,a,c,why):
 bad.append({'name':name,'coefficients':a,'known':'wrong certificate','certificate':c,'expected':'0','reason':why})
wrong('w01-composite',[4,0,1],{'claim':'eisenstein','prime':4,'shift':0},'4 is not prime')
wrong('w02-prime-outside',[11,0,1],{'claim':'eisenstein','prime':11,'shift':0},'valid prime outside finite supported set')
wrong('w03-shift-outside',[2,0,1],{'claim':'eisenstein','prime':2,'shift':2},'shift outside standing domain')
wrong('w04-not-divisible',[2,1,1],{'claim':'eisenstein','prime':2,'shift':0},'linear coefficient odd')
wrong('w05-square-divides',[4,0,1],{'claim':'eisenstein','prime':2,'shift':0},'p² divides constant')
wrong('w06-wrong-product',[1,0,1],{'claim':'factors','left':[1,1],'right':[1,1]},'product differs')
wrong('w07-unit-factor',[1,0,1],{'claim':'factors','left':[1],'right':[1,0,1]},'unit not positive degree')
wrong('w08-reducible-field-factor',[1,0,1],{'claim':'mod','rows':[{'prime':2,'factors':[[1,0,1]]}]},'field factor is reducible')
wrong('w09-field-product',[1,1,1],{'claim':'mod','rows':[{'prime':2,'factors':[[1,1],[1,1]]}]},'field product differs from f')
wrong('w10-degree-intersection',[1,0,-10,0,1],{'claim':'mod','rows':[{'prime':3,'factors':[[1,0,1]]*2}]},'degree2 remains possible despite valid complete factorization')
(D/'TEST-FORECAST.json').write_text(json.dumps(rows+bad,ensure_ascii=False,indent=2)+'\n')
