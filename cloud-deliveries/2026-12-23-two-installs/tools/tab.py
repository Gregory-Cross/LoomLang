import sys,runpy,json,threading; S=sys.argv[1]; sys.argv=["x","0/examples","e","0"]
sys.setrecursionlimit(10**6); threading.stack_size(1<<29)
import importlib.util
sys.path.insert(0,S+"/p1/tools"); import table
src=open(S+"/w/p14.py").read().replace('shelf, exe, N = sys.argv[1], sys.argv[2], int(sys.argv[3]);','').split("R = runpy")[0]+src2 if False else None
code=open(S+"/w/p14.py").read(); a=code.index("bits = lambda"); b=code.index("def draw"); ns={}; exec(code[a:b],ns)
def main():
    for b in (2,4,8):
        for n in (4,16,64,256,1024):
            d=table.mine(b,n); print(b,n,*ns["own"](d)[1],flush=True)
    a=table.program(4)["program"]["definitions"]; q=json.load(open(S+"/one/examples/14-changing-table/program.json"))["program"]["definitions"]; print("the generator's four-branch program is the installed one:",a==q)
t=threading.Thread(target=main); t.start(); t.join()
