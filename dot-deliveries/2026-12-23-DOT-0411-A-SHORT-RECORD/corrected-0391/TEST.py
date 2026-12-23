import answer as a
def refuses(f):
 try:f()
 except ValueError:return True
 return False
assert refuses(lambda:a.check(b'["A1",[],[],[]]\n'))
x=a.canonical([['t',[]],['c','option','7',0]],[1]);b=a.wire(x)
assert refuses(lambda:a.check(b,choices={'option':2},root_count=1))
assert a.check(b,choices={'option':8},root_count=1)==x
assert refuses(lambda:a.check(b,root_count=2))
assert refuses(lambda:a.canonical([],[]))
n=200000;rows=[['n','1']]+[['t',[i-1,i-1]]for i in range(1,n+1)];x=['A1',[],rows,[n]]
try:a.expand(x,limit=1000)
except a.Incomplete:pass
else:raise AssertionError('cap')
assert a.expand(a.canonical([['n','1']],[0]))==b'1'
print('7 corrected checks pass; depth200000 expansion refuses without computing unbounded integer')
