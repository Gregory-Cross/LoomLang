# Frozen blind reader prompt
SOURCE 0412 programs/fib-E3.json, task fib, input 5, expected [5,8].
Read this transcription of its resolved recursive graph (not executable syntax):
step(x,i,carry) = pair(get(carry,1),add(get(carry,0),get(carry,1)))
go(x,i,n,carry) = choose(compare(i,n), LESS: go(x,add(i,1),n,step(x,i,carry)), otherwise: carry)
main(x) = go(x,0,x,pair(0,1))
Candidate first wish: one bounded counted-loop/fold with a single body, carried immutable value, index, count obtained once, final-value mode. No early exit, no hidden work, no new observable result except final carried value. Each turn is explicitly priced; call/read order must be specified. Do not see the author's rewritten version or ranking before giving your own rewrite. Does it make the program clearer? What proof/price/record obligation remains? This is a simulated independent reader, not native execution.
