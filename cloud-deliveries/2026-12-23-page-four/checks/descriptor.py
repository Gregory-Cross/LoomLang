"""descriptor.py OUT : writes the descriptor of edition 4, sorted keys, no spaces, one LF."""
import json,sys
W="h(x)+h(y)+1"; OPS=["mul","divmod","shl","shr","and","or","xor"]
num="two numbers"
rows={
"mul.natural":dict(steps="sized",when=num,R="a+b",p="bits(2*(a+b+2))",T="8*p",gamma="2*(a*b+R)",c="bits(x*y)"),
"divmod.zero":dict(steps="paired",when="two numbers, y = 0 by the zero mark",R="3",p="bits(2*(a+b+2))",T="0",gamma="1",c="3"),
"divmod.short":dict(steps="paired",when="two numbers, y > 0, a < b",R="a+4",p="bits(2*(a+b+2))",T="8*p",gamma="2*R",c="a+4"),
"divmod.funded":dict(steps="sized",when="two numbers, y > 0, a >= b",R="a+4",p="bits(2*(a+b+2))",T="b+1+8*p",gamma="2*(b+1)+2*(a-b+1)*(3*(b+1)+1)+2*b+3",c="3+bits(x//y)+bits(x%y)"),
"shl.natural":dict(steps="sized",when=num,R="a+u",p="bits(2*(R+2))",T="4*p",gamma="b+1+R",c="a+y if x>0 else 1",certified="b >= bits(W)+2"),
"shr.natural":dict(steps="sized",when=num,R="max(1,a-l) if b<=bits(a) else 1",p="bits(2*(a+2))",T="4*p",gamma="(b if b<=bits(a) else 0)+R",c="max(1,a-y)",size_from_headers="b > bits(a)"),
"and.natural":dict(steps="sized",when=num,R="min(a,b)",p="bits(2*(a+b+2))",T="4*p",gamma="R+1",c="bits(x&y)"),
"or.natural":dict(steps="sized",when=num,R="m",p="bits(2*(a+b+2))",T="4*p",gamma="R+1",c="bits(x|y)"),
"xor.natural":dict(steps="sized",when=num,R="m",p="bits(2*(a+b+2))",T="4*p",gamma="R+1",c="bits(x^y)"),
}
for r in rows.values(): r.update(kind="event",work="a+b+R+T+gamma")
for o in OPS: rows[o+".wrong-kind"]=dict(kind="event",steps="work only",when="an operand is a tuple or a case",work=W,c="0")
rng=lambda *a:[dict(zip(("position","first","last","sweep","if"),x)) for x in a]
S={
"add.natural":[["a=b>=2","set","a+1"],["else","set","m","m+1"]],
"sub.natural":[["a<b","interval","1","1"],["a=b","interval","1","max(1,a-1)"],["a=b+1","interval","1","a"],["else","set","a-1","a"]],
"mul.natural":[["min(a,b)=1","set","1","m"],["else","set","a+b-1","a+b"]],
"divmod.funded":[["b=1","interval","a+4","a+4"],["else","interval","5","R"]],
"shl.natural":[["a>=2","interval","a+l","a+u"],["b=1","interval","1","2"],["else","point-interval","1","1+l","1+u"]],
"shr.natural":[["b<=bits(a)","interval","max(1,a-u)","max(1,a-l)"],["else","interval","1","1"]],
"and.natural":[["a=b","set","a"],["else","interval","1","min(a,b)"]],
"or.natural":[["always","set","m"]],
"xor.natural":[["a!=b","set","m"],["else","interval","1","max(1,a-1)"]],
}
bits_size=rng((1,"min(t,a)-1","c-1","column","min(t,a)>=c"),(2,"min(t,b)-1","c-1","column","min(t,b)>=c")); bits_stage=rng((1,"0","min(c,a)-1","column"),(2,"0","min(c,b)-1","column"))
col=rng((1,"0","a-1","column"),(2,"0","b-1","column")); div=rng((1,"a-1","0","dividend"),(2,"b-1","0","compare"),(2,"0","b-1","subtract","x//y>0"))
amt=rng((2,"b-1","0","amount"))
ranges={
"add.natural":[col,col],"sub.natural":[col,col],
"mul.natural":[col,rng((1,"0","min(a,c)-1","column"),(2,"0","min(b,c)-1","column"))],
"divmod.funded":[div,div],"divmod.short":[None,rng((1,"a-1","0","remainder-emission"))],
"shl.natural":[amt+rng((1,"0","0","zero-test","a=1")),rng((1,"0","a-1","copy","x>0"))],
"shr.natural":[[dict(amt[0],**{"if":"b<=bits(a)"})],rng((1,"y","a-1","copy","y<a"))],
"compare.same-width":[None,rng((1,"a-1","f","compare"),(2,"a-1","f","compare"))],"compare.different-width":[None,[]],
}
for o in("and","or","xor"): ranges[o+".natural"]=[bits_size,bits_stage]
E3="2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17"
d={"edition":"E4","standing":"see EDITION.md of this edition","base":{"file":"compiler/m2/editions/E3/descriptor.json","sha256":E3,"profile":"a3b-pair","holds":"every member of the base for a3b-pair holds for a4-pair, where this file and the page of edition 4 say nothing else"},
"profile":"a4-pair","forms":["add","call","entry","get","length","let","literal","local","sub","tuple","case","compare","analysis","rule-selection"]+OPS,
"meaning_manifest":True,"row_count":41,
"prerequisites":{o:[k for k in rows if k.split(".")[0]==o] for o in OPS},
"rows":rows,
"letters":{"x":"left operand","y":"right operand","a":"bits(x)","b":"bits(y)","m":"max(a,b)","u":"2^b-1","l":"2^(b-1), but 0 if b = 1","t":"min(a,b) for and, m for or and xor","c":"the construction","f":"the highest place at which x and y differ, or 0 if they are equal","bits":"binary digits with bits(0)=1","h":"width of a number, 1 for a tuple or a case","//":"quotient rounded down","%":"remainder","W":"work left when the event is reached"},
"widths":{"S":S,"encoding":"the first case that fits: condition, kind, then the members of a set, the ends of an interval, or the point and the ends","image":"max(0,s-C)"},
"digit_ranges":{k:{"size":v[0],"stage":v[1]} for k,v in ranges.items()},
"names":{"division":["quotient","remainder","tuple"],"zero_of_a_division_by_zero":["canonical","natural-zero"],"counter":"each formed value takes one number"},
"syntax":{"prim":["add","sub","compare"]+OPS,"unsupported":["loop","guards","nullary call","reading","top-level member divmod"]}}
open(sys.argv[1],"wb").write(json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()+b"\n")
