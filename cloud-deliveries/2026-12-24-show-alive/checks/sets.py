import sys,json,lzma,gzip,glob,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/tool")
import alive
E4="e4/compiler/m2/editions/E4/tests/"; E3="e4/compiler/m2/editions/E3/tests/"
def rec(text):
    for n,l in enumerate(text.split("\n")[:-1],1): x=json.loads(l); x["#"]=n; yield x
def corpus():
    st={}
    for l in open(E4+"starts.jsonl","rb"):
        try: x=json.loads(l); st[x["start"]]=x
        except ValueError: pass
    for l in lzma.open(E4+"records.jsonl.xz","rt",encoding="utf-8"):
        n,o,t=json.loads(l)
        if t: yield "E4",n,o,st[n],t
    for l in gzip.open(E3+"records.jsonl.gz","rt",encoding="utf-8"):
        n,o,t=json.loads(l)
        if t: yield "E3",n,o,json.load(open(E3+"documents/"+n+".json",encoding="utf-8")),t
if __name__=="__main__":
    c=collections.Counter(); bad=0
    for ed,n,o,s,t in corpus():
        for last in("keep","go","go-not-first"):
            for un in("keep","drop"):
                try: w=alive.Walk(s,rec(t),last=last,unread=un).run(); c[ed,w.ending.split(":")[0]]+=1
                except alive.Misfit as e:
                    bad+=1
                    if bad<15: print(ed,n,o,last,un,"MISFIT",e)
                except Exception as e:
                    bad+=1
                    if bad<15: print(ed,n,o,last,un,type(e).__name__,e)
    print(c,"bad",bad)
