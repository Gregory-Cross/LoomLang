import graph,sys,json
# python -B make-start.py CARD cert.json out.json [W C]
c=json.load(open(sys.argv[2]));w=int(sys.argv[4]) if len(sys.argv)>4 else 10_000_000;cc=int(sys.argv[5]) if len(sys.argv)>5 else 10_000_000
x=graph.start(c,'check',w,cc)
with open(sys.argv[3],'x',encoding='utf8') as f:json.dump(x,f,separators=(',',':'),ensure_ascii=False);f.write('\n')
