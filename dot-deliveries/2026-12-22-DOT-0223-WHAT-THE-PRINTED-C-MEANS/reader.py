"""Bounded independent reader of the frozen healthy generated-C fragment.
Only text tokens, no C execution. Does not import the original printer.
"""
import re
import json
from dataclasses import dataclass
from pathlib import Path

MAX_LINES, MAX_CHARS, MAX_INT = 1200, 120000, 1000000
MAX_NODES, MAX_FRAME = 100, 100
TOKEN = re.compile(r'"[A-Za-z_][A-Za-z_0-9.-]*"|[A-Za-z_][A-Za-z_0-9]*|[0-9]+|->|--|\+\+|==|\|\||[!*&.\[\]{}(),;=+?:<>-]')
DEC = re.compile(r"0|[1-9][0-9]*")
NAME = re.compile(r'[A-Za-z_][A-Za-z_0-9-]*(?:\.[A-Za-z_][A-Za-z_0-9-]*)*')
OPS = {"ENTRY":0, "LOCAL":0, "LITERAL":0, "CALL":None, "LET":2, "ADD":2, "SUB":2, "TUPLE":None, "GET":2, "LENGTH":1}

class Refused(ValueError):
    def __init__(self, line, reason):
        super().__init__(f"line {line}: {reason}")
        self.line, self.reason = line, reason

def lex(line, num):
    out = []
    pos = 0
    while pos < len(line):
        if line[pos] in " \t":
            pos += 1
            continue
        m = TOKEN.match(line, pos)
        if m is None:
            raise Refused(num, "outside lexical alphabet")
        token = m.group()
        if token[0].isdigit() and (not DEC.fullmatch(token) or len(token)>7 or int(token)>MAX_INT):
            raise Refused(num, "noncanonical/out-of-bound decimal")
        if token.startswith('"') and not NAME.fullmatch(token[1:-1]):
            raise Refused(num, "outside bounded quoted name")
        out.append(token)
        pos = m.end()
    return out

class Line:
    def __init__(self, line, num):
        self.ts, self.n, self.p = lex(line,num),num,0
    def peek(self):
        return self.ts[self.p] if self.p<len(self.ts) else None
    def take(self):
        s = self.peek()
        if s is None:
            raise Refused(self.n,"premature end of line")
        self.p += 1
        return s
    def eat(self, template):
        for t in lex(template,self.n):
            if self.take() != t:
                raise Refused(self.n,f"expected {t}")
    def end(self):
        if self.peek() is not None:
            raise Refused(self.n,"trailing tokens")
    def dec(self):
        s = self.take()
        if not DEC.fullmatch(s):
            raise Refused(self.n,"expected decimal")
        return int(s)
    def name(self, optional=False):
        s = self.take()
        if optional and s == "NULL":
            return None
        if s.startswith('"') and s.endswith('"'):
            return s[1:-1]
        raise Refused(self.n,"expected quoted name")
    def indexed(self, prefix, optional=False):
        s = self.take()
        if optional and s == "NULL":
            return None
        if s.startswith(prefix) and DEC.fullmatch(s[len(prefix):]) and len(s[len(prefix):])<=3:
            return int(s[len(prefix):])
        raise Refused(self.n,"expected indexed "+prefix)
    def items(self, get):
        self.eat("{")
        out = [get()]
        while self.peek()==",":
            self.eat(",")
            out.append(get())
        self.eat("}")
        return out

@dataclass
class Reader:
    lines: list
    index: int = 0
    def peek(self):
        if self.index == len(self.lines):
            return []
        return lex(self.lines[self.index],self.index+1)
    def get(self):
        if self.index == len(self.lines):
            raise Refused(self.index+1,"premature end of fragment")
        self.index += 1
        return Line(self.lines[self.index-1], self.index)
    def exact(self,text):
        l=self.get(); l.eat(text); l.end()
    def table(self):
        formals,children,written = {},{},None
        while True:
            ts=self.peek()
            if ts[:4]==["static","const","char","*"]:
                l=self.get(); l.eat("static const char * const"); k=l.indexed("formals_")
                l.eat("[]="); v=l.items(l.name); l.eat(";"); l.end()
                if k in formals: raise Refused(l.n,"duplicate formals declaration")
                formals[k]=v
            elif ts[:3]==["static","const","size_t"]:
                l=self.get(); l.eat("static const size_t")
                if l.peek()=="written":
                    l.eat("written[]="); written=l.items(l.dec); l.eat(";"); l.end()
                    if written[-1:] != [0] or 0 in written[:-1]: raise Refused(l.n,"literal order sentinel")
                    break
                k=l.indexed("args_")
                l.eat("[]="); v=l.items(l.dec); l.eat(";"); l.end()
                if k in children: raise Refused(l.n,"duplicate args declaration")
                children[k]=v
            else:
                raise Refused(self.index+1,"expected metadata or literal order")
        self.exact("static const node nodes[]={")
        rows=[]
        while self.peek()!=["}",";"]:
            l=self.get(); l.eat("{"); v=[]
            kinds=["name","name","opt","op","dec","dec","dec","dec","name","opt","dec","dec","dec","args","formals","dec"]
            for j,k in enumerate(kinds):
                if j: l.eat(",")
                if k=="name": x=l.name()
                elif k=="opt": x=l.name(True)
                elif k=="op":
                    x=l.take()
                    if x not in OPS: raise Refused(l.n,"outside operations")
                elif k=="args": x=l.indexed("args_",True)
                elif k=="formals": x=l.indexed("formals_",True)
                else: x=l.dec()
                v.append(x)
            l.eat("},");l.end();rows.append(v)
            if len(rows)>MAX_NODES: raise Refused(l.n,"node cap")
        self.exact("};")
        return formals,children,written[:-1],rows
    def body(self):
        l=self.get(); l.eat("static __attribute__(("); l.eat("noinline")
        if l.peek()==",":
            l.eat(",unused)) bool"); f=l.indexed("definition_")
            l.eat("(run *r,activation *caller,size_t call,cell *pass) {"); top=False
        else:
            l.eat(")) m1_status root(run *r) {"); f="root"; top=True
        l.end()
        q=self.get();q.eat("cell frame[");size=q.dec();q.eat("]={0};")
        if top:q.eat("activation f={.cells=frame};")
        q.end()
        if not 1<=size<=MAX_FRAME:raise Refused(q.n,"frame cap")
        if not top:self.exact("activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};")
        actions=[]
        bad="M1_INVALID" if top else "false"
        # Record control locations, not a run. The stop tail has exactly one sweep and exit.
        def action(line):
            l=Line(line,self.index)
            tokens=l.ts
            if tokens==["body",":"]:return ["body"]
            if tokens==["a1_close","(","r",",","&","f",")",";"]:return ["close"]
            if tokens[:3]==["if","(","!"] and len(tokens)>3:
                l.eat("if(!"); action=l.take()
                if action=="a1_project":
                    l.eat("(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }")
                    l.end()
                    if not top: raise Refused(l.n,"project outside root")
                    return ["project"]
                if action=="a1_release":
                    l.eat("(r,&f,")
                    if l.peek()=="SIZE_MAX":
                        l.eat("SIZE_MAX,false)) return M1_INVALID;"); l.end()
                        if not top:raise Refused(l.n,"projection outside root")
                        return ["release_projection"]
                    k=l.dec();l.eat(f",false)) return {bad};");l.end()
                    return ["release",k]
                if action=="a1_receive":
                    l.eat("(r,&f,"); k=l.dec();l.eat(",pass+");j=l.dec();l.eat(")) return false;");l.end()
                    if top or k!=j:raise Refused(l.n,"receive relation")
                    return ["receive",k]
                if action.startswith("a1_") and action[3:] in {"open","step","return","move","bind","tail","jump"}:
                    l.eat("(r,&f,");k=l.dec();l.eat(")) goto stop;");l.end()
                    if action=="a1_jump":self.exact("goto body;")
                    return [action[3:],k]
            if tokens[:3]==["{","cell","pass"]:
                l.eat("{cell pass[");k=l.dec();l.eat("]=")
                def c():
                    l.eat("frame[");v=l.dec();l.eat("]");return v
                v=l.items(c);l.eat(";");l.end()
                if k!=len(v) or len(v)!=len(set(v)):raise Refused(l.n,"copy count or distinctness")
                for j in v:self.exact(f"frame[{j}]=(cell){{0}};")
                self.exact("A1_GUARD(stack_call,fill();)")
                invoke=self.get();invoke.eat("if(!");target=invoke.indexed("definition_");invoke.eat("(r,&f,");site=invoke.dec()
                invoke.eat(",pass)) goto stop; }");invoke.end()
                return ["pass",site,target,v]
            if tokens==lex("return M1_DONE;" if top else "return true;",l.n):return ["finish"]
            raise Refused(l.n,"outside action grammar")
        while self.peek()!=["stop",":"]:
            if not self.peek():raise Refused(self.index+1,"missing stop boundary")
            raw=self.lines[self.index];self.index+=1
            actions.append(action(raw))
        self.exact("stop:")
        self.exact(f"if(r->fault) return {bad};")
        self.exact(f"for(size_t i={size};i-->0;) if(!a1_release(r,&f,i,true)) return {bad};")
        self.exact("a1_abandon(r,&f);")
        if top:
            self.exact("if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }")
            self.exact("return a1_project(r)?M1_DONE:M1_INCOMPLETE;")
        else:self.exact("return false;")
        self.exact("}")
        actions += [["stop"],["fault"],["sweep",size],["abandon"]]
        actions += [["cleanup_projection"],["stopped_project"]] if top else [["stopped_return"]]
        actions += [["end"]]
        return f,size,actions

def decode(text):
    if not isinstance(text,str) or len(text)>MAX_CHARS or len(text.splitlines())>MAX_LINES:
        raise Refused(1,"fragment size cap")
    if not text.endswith("\n") or "\r" in text or any(not s.strip() for s in text.splitlines()):
        raise Refused(1,"line grammar")
    r=Reader(text.splitlines())
    formals,children,written,rows=r.table()
    functions={}
    while r.peek():
        ident,size,actions=r.body()
        if ident in functions: raise Refused(r.index,"duplicate function")
        functions[ident]={"frame":size,"actions":actions}
        if len(functions)>MAX_NODES:raise Refused(r.index,"function cap")
    # These are name/reference consistency checks, not proof the printed tables
    # came from a valid resolved source or all dynamic holder states are good.
    if not rows or "root" not in functions:raise Refused(1,"missing graph/root")
    roots=0
    for i,v in enumerate(rows):
        occ,site,lit,op,left,right,parent,pos,owner,callee,arity,binding,dest,args,formal,binder=v
        if left or right or site != owner+"."+occ:raise Refused(1,"E2 row shape")
        if (op=="LITERAL") != (lit is not None):raise Refused(1,"literal identity")
        if OPS[op] is not None and arity!=OPS[op]:raise Refused(1,"operation arity")
        if (args is not None)!=(arity>0) or (args is not None and (args!=i or len(children.get(args,[]))!=arity)):
            raise Refused(1,"argument array association")
        if (op=="CALL") != (callee is not None and formal is not None) or (op=="CALL" and len(formals.get(formal,[]))!=arity):
            raise Refused(1,"call formals association")
        if i==0:
            if op!="ENTRY" or occ!="entry" or dest or parent or pos:raise Refused(1,"entry row")
        elif op=="ENTRY":raise Refused(1,"entry occurrence")
        if parent:
            if not i<parent<len(rows) or not pos or children.get(parent,[])[pos-1:pos]!=[i]:
                raise Refused(1,"parent and position")
            if owner!=rows[parent][8]:raise Refused(1,"definition relation")
        elif pos:raise Refused(1,"root position")
        for j,k in enumerate(children.get(args,[]),1):
            if not 0<k<i or rows[k][6:8]!=[i,j]:raise Refused(1,"child relation")
    if set(children)!={i for i,v in enumerate(rows) if v[13] is not None}:raise Refused(1,"unexpected argument table")
    if set(formals)!={v[14] for v in rows if v[14] is not None}:raise Refused(1,"unexpected formal table")
    if len(written)!=len(set(written)) or set(written)!={i for i,v in enumerate(rows) if v[3]=="LITERAL"}:
        raise Refused(1,"literal inventory")
    return {"rows":rows, "children":{str(k):v for k,v in children.items()},
            "formals":{str(k):v for k,v in formals.items()}, "written":written,
            "functions":{str(k):v for k,v in functions.items()}}

def main():
    import argparse
    p=argparse.ArgumentParser(); p.add_argument("text");args=p.parse_args()
    try: print(json.dumps(decode(Path(args.text).read_text()),indent=2))
    except Refused as e: print(e);raise SystemExit(2)
if __name__=="__main__":main()
