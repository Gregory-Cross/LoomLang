import json
def lit(x='two'):return ['literal',x]
def local(x='main.p'):return ['local',x]
def tup(*xs):return ['tuple',list(xs)]
def prim(op,x='a',y='b'):return ['prim',op,[x,y]]
def call(x='a'):return ['call','id',[x]]
pool={'two':2,'one':1,'zero':0,'empty':['tuple',[]],'single':['tuple',['two']],'some':['case','option',2,1,'empty']}
starts=[]
def add(i,sites,root='r',inp='two',W=10000,C=10000,L=10000,stop=None,calls=False):
 defs={'main':dict(parameters=['p'],sites=sites,root=root)}
 if calls:defs['id']=dict(parameters=['x'],sites={'r':local('id.x')},root='r')
 d=dict(pool=pool,declarations=[],admissions={'input':inp},offered=['input'],grant=dict(W=W,C=C,L=L),program=dict(entry='main',definitions=defs),selection=None,context={'schedule':{'selection':['main','r',1],'after':stop,'cause':'test'} if stop else 'no-external-interruption'})
 starts.append(dict(id=i,document=d))
add(1,{'r':lit()}); add(2,{'r':local()}); add(3,{'r':tup()})
add(4,{'a':lit(),'r':tup('a')}); add(5,{'a':lit(),'b':lit(),'r':tup('a','b')}); add(6,{'a':lit(),'r':['case','truth',1,'a']})
for i,op,x,y in [(7,'add','two','two'),(8,'sub','two','two'),(9,'sub','one','two'),(10,'compare','two','two'),(11,'compare','one','two')]:add(i,{'a':lit(x),'b':lit(y),'r':prim(op)})
add(12,{'a':lit('single'),'r':['length','a']})
for i,y in [(13,'zero'),(14,'two')]:add(i,{'a':lit('single'),'b':lit(y),'r':['get','a','b']})
add(15,{'a':lit(),'r':['length','a']}); add(16,{'a':lit('single'),'b':lit(),'r':prim('add')})
add(17,{'a':tup(),'r':['let','a','b'],'b':local('main.r')})
add(18,{'a':tup(),'b':tup(),'r':tup('a','b')})
add(19,{'a':tup(),'r':['let','a','b'],'x':local('main.r'),'y':local('main.r'),'b':tup('x','y')})
add(20,{'a':lit(),'r':call()},calls=True); add(21,{'a':tup(),'r':call()},calls=True)
add(22,{'a':tup(),'b':lit(),'c':call('b'),'r':tup('a','c')},calls=True)
add(23,{'s':local(),'x':local('main.r.b0'),'c':['call','main',['x']],'r':['case_of','s','option',[[1,'c']],'else'],'else':lit('empty')},inp='some')
add(24,{'r':lit()},L=2); add(25,{'r':tup()},L=3); add(26,{'r':lit()},W=0,L=0); add(27,{'r':tup()},C=0,L=3)
add(28,{'r':tup()},stop='hold'); add(29,{'r':tup()},stop='commit'); add(30,{'r':tup()},L=3,stop='before-quote')
json.dump(starts,open('starts.json','w'),indent=1)
