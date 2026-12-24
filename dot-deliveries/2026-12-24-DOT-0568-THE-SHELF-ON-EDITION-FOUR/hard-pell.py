import pathlib,sys,json,math,importlib.util
q=pathlib.Path(sys.argv[1]).resolve()
d=661;a0=math.isqrt(d);m=0;den=1;a=a0;period=[]
while True:
 m=den*a-m;den=(d-m*m)//den;a=(a0+m)//den;period.append([m,den,a])
 if a==2*a0:break
p0,p1=0,1;q0,q1=1,0
for a in [a0,*[x[2] for x in period[:-1]]]:p0,p1=p1,a*p1+p0;q0,q1=q1,a*q1+q0
x,y=(p1,q1) if len(period)%2==0 else (2*p1*p1+1,2*p1*q1)
assert x*x-d*y*y==1
case=dict(program='10',id='d-661-extra',cohort='primary',expected='yes',input=dict(data=dict(question=dict(d=d,claim='plus',x=x,y=y),evidence=dict(a0=a0,period=period)),grant={'W':10_000_000,'C':10_000_000}))
(q/'delivery/HARD-PELL-CASE.json').write_text(json.dumps(case,separators=(',',':'))+'\n')
if sys.argv[2]=='run':
 sp=importlib.util.spec_from_file_location('shelf_driver',q/'delivery/run-shelf.py');s=importlib.util.module_from_spec(sp);sp.loader.exec_module(s)
 z=s.evaluate(case,sys.argv[3]);print(json.dumps(z,ensure_ascii=False))
