"""Independent finite model, derived solely from DEFINITION.md."""
import sys
import json

class Malformed(Exception):
    pass

class Halt(Exception):
    def __init__(self, reason): self.reason = reason

def require(test):
    if not test:
        raise Malformed()

def natural(x):
    return type(x) is int and x >= 0

def value_valid(x):
    return x is None or natural(x) or isinstance(x,list) and all(value_valid(y) for y in x)

def bits(x): return max(1,x.bit_length())

def h(x): return bits(x) if natural(x) else 1

def value(v, ref, producer, origin=None):
    return dict(v=v,ref=ref,producer=producer,origin=origin)

def validate(doc):
    require(type(doc) is dict)
    require(all(k in doc for k in ('id','arg','root','grant')))
    require(type(doc['id']) is str and value_valid(doc['arg']))
    g=doc['grant']
    require(type(g) is list and len(g)==2 and all(natural(v) for v in g))
    written=set()
    priced={'@entry'}
    bound_names={'x'}
    def bind(name):
        require(type(name) is str and name not in bound_names)
        bound_names.add(name)
        return name
    def expr(e, scope):
        require(type(e) is list and len(e)>=2)
        op,s=e[:2]
        require(type(op) is str and type(s) is str and '#' not in s and s!='@entry' and s not in written)
        written.add(s)
        arity={'lit':3,'local':3,'tuple':3,'let':5,'add':4,'fail':3,'for':6}
        require(op in arity and len(e)==arity[op])
        if op not in ('let','for'):
            priced.add(s)
        if op=='lit':
            require(value_valid(e[2]))
        elif op=='local':
            require(type(e[2]) is str and e[2] in scope)
        elif op=='tuple':
            require(type(e[2]) is list)
            for child in e[2]: expr(child,scope)
        elif op=='let':
            name=bind(e[2])
            expr(e[3],scope)
            expr(e[4],scope|{name})
        elif op=='add':
            expr(e[2],scope); expr(e[3],scope)
        elif op=='fail':
            expr(e[2],scope)
        elif op=='for':
            count,seed,body,mode=e[2:]
            require(mode in ('last','row') and (mode=='row' or seed is not None))
            local={bind(s+'.x')}
            if seed is not None:
                local.add(bind(s+'.y'))
            expr(count,scope)
            if seed is not None: expr(seed,scope)
            expr(body,scope|local)
            priced.add(s+'#turn')
            if mode=='row': priced.update((s+'#header',s+'#append'))
    expr(doc['root'],{'x'})
    for key,length in [('stop',3),('select',2)]:
        if key in doc:
            marker=doc[key]
            require(type(marker) is list and len(marker)==length)
            require(type(marker[0]) is str and marker[0] in priced and natural(marker[1]) and marker[1]>0)
            if length==3: require(marker[2] in ('before','hold','commit'))

class Machine:
    def __init__(self,doc):
        self.doc=doc
        self.balance=list(doc['grant'])
        self.events=[]
        self.structures=[]
        self.name=1
        self.paid=0
        self.visits={}
        self.sample=None

    def visit(self,site):
        j=self.visits.get(site,0)+1
        self.visits[site]=j
        return j

    def checkpoint(self,site,row,w,c,*,ref=None,fresh=False,data=None,apply=None,sized=False):
        """Quote and commit one event. State changes at commit, before a commit marker."""
        j=self.visit(site)
        before=self.balance[:]
        stop=self.doc.get('stop')
        marker=stop[2] if stop is not None and stop[:2]==[site,j] else None
        record=dict(site=site,visit=j,row=row,request=[w,c],before=before,
            after=before[:],deficit=[0,0],phase=None,debit=[0,0],ordinal=None,
            formed=None,ref=None,data=data)
        reason=None
        if marker=='before':
            record.update(request=None,deficit=None,phase='before')
            reason='host-stop'
        elif before[0]<w:
            deficit_c=None if sized else max(0,c-before[1])
            record.update(request=[w,None] if sized else [w,c],
                          deficit=[w-before[0],deficit_c],phase='WorkCheck')
            reason='work'
        elif before[1]<c:
            record.update(deficit=[0,c-before[1]],phase='ConstructionCheck')
            reason='construction'
        elif marker=='hold':
            record['phase']='hold'
            reason='host-stop'
        else:
            self.balance=[before[0]-w,before[1]-c]
            self.paid+=1
            if fresh:
                ref='F:'+str(self.name)
                self.name+=1
                record['formed']=ref
            record.update(after=self.balance[:],phase='commit',debit=[w,c],ordinal=self.paid,ref=ref)
            if apply is not None:
                apply(record)
            if marker=='commit':
                reason='host-stop'
        self.events.append(record)
        if self.doc.get('select')==[site,j]:
            self.sample=record
        if reason:
            raise Halt(reason)
        return record

    def eval(self,e,env):
        op,s=e[:2]
        if op=='lit':
            record=self.checkpoint(s,'literal.read',1,0,ref='L:'+s)
            return value(e[2],record['ref'],record['ordinal'])
        if op=='local':
            v=env[e[2]]
            record=self.checkpoint(s,'local.read',1,0,ref=v['ref'])
            return value(v['v'],v['ref'],record['ordinal'])
        if op=='let':
            v=self.eval(e[3],env)
            return self.eval(e[4],dict(env,**{e[2]:v}))
        if op=='tuple':
            xs=[self.eval(y,env) for y in e[2]]
            c=len(xs)+1
            r=self.checkpoint(s,'tuple.form',sum(h(x['v']) for x in xs)+c,c,fresh=True)
            return value([x['v'] for x in xs],r['ref'],r['ordinal'])
        if op=='add':
            left,right=(self.eval(e[k],env) for k in (2,3))
            x,y=left['v'],right['v']
            if natural(x) and natural(y):
                a,b=bits(x),bits(y)
                R=max(a,b)+1
                w=a+b+3*R+4*bits(2*(a+b+2))
                z=x+y
                r=self.checkpoint(s,'add.natural',w,bits(z),fresh=True,sized=True)
                return value(z,r['ref'],r['ordinal'])
            r=self.checkpoint(s,'add.wrong-kind',h(x)+h(y)+1,0,ref='none')
            return value(None,r['ref'],r['ordinal'])
        if op=='fail':
            self.eval(e[2],env)
            self.checkpoint(s,'call.ordinary',1,0)
            raise Halt('failure')
        if op=='for':
            return self.loop(e,env)
        raise AssertionError(op)

    def loop(self,e,env):
        _,s,ce,se,body,mode=e
        count=self.eval(ce,env)
        carry=None if se is None else self.eval(se,env)
        j=self.visit(s)
        n=count['v']
        self.structures.append(dict(kind='enter',site=s,visit=j,mode=mode,bound=n))
        if not natural(n):
            self.structures.append(dict(kind='wrong',site=s,visit=j,producer=count['producer']))
            return value(None,'none',count['producer'],dict(site=s,visit=j,count_producer=count['producer'],prior=count['origin']))
        if n>100000:
            raise RuntimeError('INCOMPLETE: implementation iteration cap exceeded')
        entries=[]
        last=None
        row_ref=None
        def on_header(r):
            nonlocal last,row_ref
            last=r['ordinal']
            row_ref=r['ref']
        try:
            if mode=='row':
                self.checkpoint(s+'#header','row.header',1,1,fresh=True,data={'loop':s},apply=on_header)
            for i in range(n):
                record=self.checkpoint(s+'#turn','for.turn',1+bits(i),bits(i),fresh=True,data={'loop':s,'i':i})
                inner=env.copy()
                inner[s+'.x']=value(i,record['ref'],record['ordinal'])
                if se is not None: inner[s+'.y']=carry
                v=self.eval(body,inner)
                if mode=='row':
                    def on_append(r):
                        nonlocal last,carry
                        entries.append(v)
                        last=r['ordinal']
                        if se is not None: carry=v
                    self.checkpoint(s+'#append','row.append',1+h(v['v']),1,ref=row_ref,
                                    data={'loop':s,'i':i,'entry':v['ref'],'producer':v['producer'],'row_ref':row_ref},
                                    apply=on_append)
                else:
                    carry=v
            out=value([x['v'] for x in entries],row_ref,last) if mode=='row' else carry
            self.structures.append(dict(kind='final',site=s,visit=j,filled=len(entries),ref=out['ref'],producer=out['producer']))
            return out
        except Halt:
            self.structures.append(dict(kind='abandon',site=s,visit=j,filled=len(entries)))
            raise

    def execute(self):
        result=None
        try:
            r=self.checkpoint('@entry','top.entry',1,0,ref='arg')
            result=self.eval(self.doc['root'],{'x':value(self.doc['arg'],'arg',r['ordinal'])})
            end='return'
        except Halt as e:
            end=e.reason
        return dict(end=end,events=self.events,structures=self.structures,remaining=self.balance,next=self.name,result=result,sample=self.sample)

def run(doc):
    try:
        validate(doc)
    except Malformed:
        return dict(end='document-error',events=[],structures=[],remaining=doc.get('grant') if isinstance(doc,dict) else None,next=1,result=None,sample=None)
    return Machine(doc).execute()

if __name__=='__main__':
    for line in sys.stdin:
        print(json.dumps(run(json.loads(line)),sort_keys=True,separators=(',',':')))
