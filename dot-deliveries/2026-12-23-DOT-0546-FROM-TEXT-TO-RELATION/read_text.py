"""Grammar-only canonical reader, deliberately closed. No emitter dependencies."""
import re
from dataclasses import dataclass
class Outside(ValueError): pass
class Relation(ValueError): pass
D=r"(?:0|[1-9][0-9]*)"
S=r'"(?:[A-Za-z0-9_. -]|\\[0-3][0-7][0-7])*"'
LEX=re.compile(r'[ \t\r\n]+|'+S+r'|'+D+r'u?|[A-Za-z_][A-Za-z0-9_]*|==|!=|\+\+|--|->|<=|>=|&&|\|\||[{}()[\];,.*&!<>=+:#-]')
@dataclass(frozen=True)
class Token:
    before:str
    value:str
    line:int
def lex(text):
    if not text.isascii(): raise Outside("line 1: non-ASCII text")
    pos=0; tokens=[]; ws=''
    while pos<len(text):
        m=LEX.match(text,pos)
        if not m: raise Outside(f"line {text.count(chr(10),0,pos)+1}: lexical token")
        x=m[0]; line=text.count('\n',0,pos)+1; pos=m.end()
        if x.isspace(): ws+=x
        else:
            if x.startswith('"'):
                b=re.sub(rb'\\([0-3][0-7][0-7])',lambda m:bytes([int(m[1],8)]),x[1:-1].encode())
                try:b.decode('utf8')
                except UnicodeError:raise Outside(f"line {line}: UTF-8 string")
                if b'\0' in b:raise Outside(f"line {line}: NUL")
            tokens.append(Token(ws,x,line));ws=''
    return tokens,ws
def print_back(doc):
    return ''.join(t.before+t.value for t in doc['tokens'])+doc['end']
def split_at(tokens, sep=','):
    depth=0; parts=[[]]
    for t in tokens:
        if t in ('{','(','['): depth+=1
        elif t in ('}',')',']'): depth-=1
        if depth==0 and t==sep: parts.append([])
        else:parts[-1].append(t)
    return parts
def flat(tokens):return ''.join(tokens)
def enclosed(tokens):
    if not tokens or tokens[0]!='{' or tokens[-1]!='}':raise Outside("expected initializer")
    parts=split_at(tokens[1:-1])
    if parts and not parts[-1]:parts.pop()
    return parts
def integer(v, unsigned=False):
    if not re.fullmatch(D+(r'u?' if unsigned else ''),v):raise Outside("noncanonical integer")
    n=int(v.rstrip('u'))
    if v.endswith('u') != (unsigned and n>=2**63) or n>=2**64:raise Outside("integer suffix or range")
    return n
def string(v, nullable=False):
    if nullable and v=='NULL':return None
    if not re.fullmatch(S,v):raise Outside("string field")
    return re.sub(rb'\\([0-3][0-7][0-7])',lambda m:bytes([int(m[1],8)]),v[1:-1].encode()).decode()
def named(v,prefix):
    if not re.fullmatch(prefix+'_'+D,v): raise Outside("array family")
    return int(v.split('_')[-1])
OPS=set("ENTRY LOCAL LITERAL CALL LET ADD SUB COMPARE TUPLE GET LENGTH CASE ANALYSIS".split())
def node(row):
    v=list(map(flat,enclosed(row)))
    if len(v)!=20:raise Outside("node column count")
    op=v[3].removeprefix('A1_')
    if op not in OPS or v[4:6]!=['0','0'] or v[19]!='NULL':raise Outside("node opcode or fixed columns")
    return dict(occ=string(v[0]),site=string(v[1]),literal=string(v[2],True),op=op,parent=integer(v[6]),position=integer(v[7]),definition=string(v[8]),callee=string(v[9],True),arity=integer(v[10]),binding=integer(v[11]),dest=integer(v[12]),args=None if v[13]=='NULL' else named(v[13],'args'),formals=None if v[14]=='NULL' else named(v[14],'formals'),binder=integer(v[15]),choice=integer(v[16],True),alt=integer(v[17],True),arms=None if v[18]=='NULL' else named(v[18],'arms'))
class Parser:
    def __init__(self,tokens):self.t=tokens;self.i=0
    def peek(self):return self.t[self.i].value if self.i<len(self.t) else ''
    def take(self,x=None):
        v=self.peek()
        if not v or (x is not None and x!=v):self.fail("expected "+str(x))
        self.i+=1;return v
    def fail(self,s):
        raise Outside(f"line {self.t[min(self.i,len(self.t)-1)].line if self.t else 1}: {s}")
    def balanced(self,a,b):
        out=[self.take(a)];level=1
        while level:
            v=self.take();out.append(v);level+=(v==a)-(v==b)
        return out
    def declaration(self):
        # Parse one typed declaration by the grammar's closed names, preserving its token span.
        hdr=[]
        while self.peek() not in ('=',';','{'): hdr.append(self.take())
        if self.peek()=='=':
            self.take('='); data=self.balanced('{','}');self.take(';')
            return hdr,data
        if self.peek()==';':self.take(';');return hdr,None
        return hdr,self.balanced('{','}')
def parse(text):
    ts,end=lex(text);p=Parser(ts);tables={};bodies={};prefix=[]
    while p.peek()=='#':
        p.take('#');kind=p.take()
        if kind=='include':
            if p.take()!='"a1.h"':p.fail("include")
            prefix.append('include');break
        if kind!='define':p.fail("prefix")
        name=p.take();value=p.take()
        if name not in ('LOOM_A1','LOOM_A2','LOOM_A3','A1_DEPTH','A1_FILL') or value!=('64' if name=='A1_DEPTH' else '0' if name=='A1_FILL' else '1'):p.fail("build prefix")
        prefix.append(name)
    if not prefix or prefix[-1]!='include':p.fail("missing include")
    # Parse tables and functions; reject unimplemented abstract instruction forms
    # rather than classifying arbitrary C statements as abstract steps.
    while p.peek():
        h,data=p.declaration()
        if not h:p.fail("declaration header")
        if '(' in h:
            name=h[h.index('(')-1]
            if name not in ('a1_image','a1_root','fill','root','a1_empty','a1_full','a1_cell_name','a1_cell_full') and not re.fullmatch('definition_'+D,name):p.fail("function name")
            if data is not None:
                if name in bodies:p.fail("duplicate body")
                bodies[name]=(h,data)
        else:
            name=h[h.index('[')-1] if '[' in h else h[-1]
            if name in tables:p.fail("duplicate table")
            if name not in ('loom_a1_tickets','loom_a1_visits','loom_a1_projection','sets','positions','subjects','written','declared','choices','spoiled','first','nodes','image') and not re.fullmatch(r'(args|arms|formals)_'+D,name):p.fail("table name "+name)
            tables[name]=(h,data)
    for name in ('loom_a1_tickets','loom_a1_visits','loom_a1_projection','written','declared','choices','spoiled','nodes','image'):
        if name not in tables:p.fail("missing "+name)
    nodes=[node(r) for r in enclosed(tables['nodes'][1])]
    if not nodes or nodes[0]['op']!='ENTRY' or nodes[0]['dest']!=0:raise Relation("entry")
    for i,n in enumerate(nodes):
        if n['args'] is not None:
            if n['args']!=i or 'args_'+str(i) not in tables:raise Relation("child table identity")
            args=[integer(flat(t)) for t in enclosed(tables['args_'+str(i)][1])]
            if any(j>=i for j in args):raise Relation("postorder")
            n['children']=args
        else:n['children']=[]
    # Image field count and literal strings, no opaque extra initializer.
    image=list(map(flat,enclosed(tables['image'][1])))
    if len(image)!=31:raise Outside("image column count")
    if image[4]!='nodes' or integer(image[5])!=len(nodes):raise Relation("image nodes")
    if image[7:10]!=['loom_a1_tickets','loom_a1_visits','&loom_a1_projection']:raise Relation("image holder pointers")
    for x in image[:4]:string(x)
    # Remaining body grammar is described by references to BODY not token-level productions.
    # It cannot be safely accepted until each instruction and cleanup is decoded.
    raise Outside("line 1: full body and exact image production not specified by grammar")
if __name__=='__main__':
    import sys
    try:
        d=parse(open(sys.argv[1],encoding='ascii',newline='').read())
        print("ACCEPT",len(d['steps']))
    except (Outside,Relation,ValueError) as e:print(type(e).__name__,str(e));sys.exit(2)
