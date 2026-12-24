import sys; sys.path.insert(0,sys.argv[1]); sys.argv=sys.argv[:1]; sys.dont_write_bytecode=True
import broken_off_test as B
W=b"m1 child: stack guard\r\n"
bad=B.FULL.replace(b'"visit":1', b'"visit":7', 1)
cut=B.FULL[:-30]; nothing=b""; whole=B.RECORDS[B.CALLS]
for what,out,code,err in (("full",B.FULL,3,W),("wrong line before",bad,3,W),("cut",cut,3,W),("nothing",nothing,3,W),("whole record",whole,3,W),("full, exit 4",B.FULL,4,W),("full, exit 2",B.FULL,2,W),("full, exit 1",B.FULL,1,W),("full, transport words",B.FULL,3,B.OUTPUT),("full less last line, transport",B.FULL[:B.FULL[:-1].rfind(b"\n")+1],3,B.OUTPUT)):
    r=[]
    for prof in ("a4-pair","a3b-pair"):
        try: r.append([B.compared(B.CALLS,out,code,err,prof,part=p) for p in ("conclusion","comparison","invalid_capture","reason")])
        except Exception as e: r.append(repr(e)[:90])
    try: s=[B.runner(B.CALLS,out,code,err),B.streamed(B.CALLS,out,code,err)]
    except Exception as e: s=repr(e)[:90]
    print(what,"|",r[0],"|",r[1],"|",s)
