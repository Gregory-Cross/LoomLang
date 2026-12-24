import sys; tree=sys.argv[1]; sys.argv=["deep.py",tree,sys.argv[2],sys.argv[3]]
exec(open(__import__("pathlib").Path(__file__).with_name("deep.py")).read().split('if __name__')[0])
import hashlib
for p in ("a3b-pair","a4-pair"):
    for n,d in (("endless",forever(p)),("65 frames",chain(p,65)),("64 frames",chain(p,64)),("plan with that word",forever(p,schedule=plan(("f","c"),3,"hold"))),("plan at the limit",forever(p,schedule=plan(("f","c"),63,"hold"))),("plan that comes too late",forever(p,schedule=plan(("f","c"),64,"hold")))):
        for o in ("ordinary","linked-exact"):
            c,out,err=image(d,o); print(p,n,o,"exit",c,str(err).strip()[-40:],json.loads(out.splitlines()[-1])["projection"].get("result") or json.loads(out.splitlines()[-1])["projection"]["stop"],hashlib.sha256(out).hexdigest()[:10])
