from notation import *
def n(s): return parse_nested('entry main\ndef main(x) root\n'+s+'\nend\n')
def c(s): return parse_compact('entry main\ndef main(x) root\n'+s+'\nend\n')
gn=n('!add(@u0!read(main.x), !lit(one))')
gc=c('!u0:r:main.x !:v:one !:+')
assert gn['definitions']['main']['root']=='u1'
assert gc['definitions']['main']['root']=='u2'
assert gn['definitions']['main']['sites']['u1']==['prim','add',['u0','u2']]
assert gc['definitions']['main']['sites']['u2']==['prim','add',['u0','u1']]
print('automatic nested and compact names',canon(gn).decode().strip(),canon(gc).decode().strip())
g=n('@s!add(@a!read(main.x), &a)')
assert canon(g)==canon(c('!a:r:main.x &a !s:+'))
assert g['definitions']['main']['sites']['s']==['prim','add',['a','a']]
for x in (gn,gc,g):
 assert canon(parse_nested(emit_nested(x)))==canon(x)
 assert canon(parse_compact(emit_compact(x)))==canon(x)
print('alias and all explicit-id inverse controls pass')
for func,expr in ((n,'@a~read(main.x)'),(c,'~a:r:main.x'),(c,'!s:+')):
 try:func(expr)
 except ValueError as e:print('expected refusal',expr,str(e))
 else:raise AssertionError(expr)
