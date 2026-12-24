import sys; sys.path.insert(0,sys.argv[1]+"/compiler/m2"); import a1_compare as c
f=lambda e:c.resource_name(e)
print(f(b"loom limit: quote capacity at d.c visit 1\r\nm1 child: quote capacity\r\n"), f(b"loom limit: quote capacity at d.c visit 1\r\nm1 child: account capacity\r\n"), f(b"loom limit: quote capacity at d.c\r\nassert failed visit 1\r\nm1 child: quote capacity\r\n"), f(b"m1 child: quote capacity\r\n"), [c.diagnostic(b"loom limit: quote capacity at d.c visit 1\r\nm1 child: quote capacity\r\n",k,b"a\nb\n",{})["paired"] for k in (2,3)])
