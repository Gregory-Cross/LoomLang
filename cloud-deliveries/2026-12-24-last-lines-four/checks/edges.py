"""edges.py TREE : edge cases of the refusal rule in the three judges. `due` is written from the page: r = the line of a refusal is there, n = it isn't."""
import sys,os
D=sys.argv[1]+"/compiler/m2/development"; sys.path.insert(0,D); sys.argv=[D+"/broken_off_test.py"]
import broken_off_test as B
C=[("small letters",b"refused: x\n","r"),("no end of line",b"refused: x","r"),("nothing after the colon",b"refused:","r"),("CR LF",b"refused: x\r\n","r"),("no blank after the colon",b"reader:x\n","r"),
("second line",b"note\nrefused: x\n","r"),("second line, CR LF before it",b"note\r\ndocument: x\r\n","r"),("then a crash",b"refused: x\nFatal error: y\n","r"),("bytes that are no text before it",b"\xff\xfe\x00\n\xc3program: x\nprogram: x\n","r"),("no text after it",b"refused: \xff\xfe\n","r"),("a NUL after it",b"refused:\0","r"),("empty lines first",b"\n\n\nreader: x\n","r"),
("capital",b"Refused: x\n","n"),("all capitals",b"REFUSED: x\n","n"),("a blank before",b" refused: x\n","n"),("a tab before",b"\trefused: x\n","n"),("a quote before",b'"refused: x"\n',"n"),("a blank before the colon",b"refused : x\n","n"),("no colon",b"refused\n","n"),
("CR alone before",b"note\rrefused: x\n","n"),("mark U+FEFF before",b"\xef\xbb\xbfrefused: x\n","n"),("UTF-16","refused: x\n".encode("utf-16"),"n"),("UTF-16 without a mark","refused: x\n".encode("utf-16-le"),"n"),("form feed before",b"a\x0crefused: x\n","n"),("vertical tab before",b"a\x0brefused: x\n","n"),("0x85 before",b"a\x85refused: x\n","n"),("U+2028 before","a\u2028refused: x\n".encode(),"n"),("0x1c before",b"a\x1crefused: x\n","n"),("NUL before",b"\0refused: x\n","n"),
("Python: traceback",b"Traceback (most recent call last):\n  File \"x\", line 1\nMemoryError\n","n"),("Python: a wrong option",b"usage: reader [-h]\nreader.py: error: x\n","n"),("Java",b"Exception in thread \"main\" java.lang.OutOfMemoryError: x\n\tat reader: x\n","n"),("Go",b"fatal error: runtime: out of memory\n\ngoroutine 1:\n","n"),("Rust, the third evaluator",b"grounds: 2 independent grounds\n","n"),("the same",b"operand: an analysis is a live operand of the primitive at x\n","n"),
("a C program named program",b"program: out of memory\n","r"),("argparse in a program named reader",b"usage: reader [-h]\nreader: error: unrecognized arguments\n","r")]
bad=0
for what,err,due in C:
    a=B.runner(B.REFUSED,b"",2,err); b=B.compared(B.REFUSED,b"",2,err); c=B.runner(B.NAME,b"",2,err); d=B.compared(B.NAME,b"",2,err); e=B.streamed(B.NAME,b"",2,err)
    ok=(a==(B.RIGHT if due=="r" else B.OPEN)) and (b in ((B.OPEN,B.RIGHT) if due=="r" else (B.OPEN,))) and c==d==e==(B.WRONG if due=="r" else B.OPEN); bad+=not ok
    print("ok  " if ok else "BAD ",due,what,"| due refusal:",a,"/",b,"| due record:",c,"/",d,"/",e)
W=B.WHOLE; two=b"".join(B.LINES[:2]); R=b"refused: x\n"
for what,n,out,code,err,want in (("refusal due, exit 1 with the line",B.REFUSED,b"",1,R,"incomplete"),("refusal due, exit 3 with the line",B.REFUSED,b"",3,R,"incomplete"),("record due, exit 1 with the line",B.NAME,b"",1,R,"incomplete"),("two lines, exit 2, the line",B.NAME,two,2,R,"incomplete"),("whole record, exit 2, the line",B.NAME,W,2,R,"incomplete"),("whole record, exit 0, the line",B.NAME,W,0,R,"agreement"),("two lines, exit 0, the line",B.NAME,two,0,R,"established mismatch")):
    got=[j(n,out,code,err) for j in ((B.runner,B.compared) if n==B.REFUSED else (B.runner,B.compared,B.streamed))]; print(what,"| from the page:",want,"|",got)
print(len(C),"cases,",bad,"wrong"); sys.exit(bool(bad))
