#!/bin/sh
# Plants one fault at a time in steps.c and shows that the machine notices it. usage: faults.sh WORKDIR
W=$1; here=$(dirname "$0"); n=0; bad=0
try(){ n=$((n+1)); sed "$2" "$here/steps.c" > "$W/f.c"; cmp -s "$W/f.c" "$here/steps.c" && { echo "$n NOT PLANTED $1"; bad=1; return; }
 gcc -O1 -w -o "$W/f" "$W/f.c" && if timeout 60 "$W/f" all 4 > "$W/o" 2>&1; then echo "$n MISSED  $1"; bad=1; else echo "$n seen    $1: $(tail -1 "$W/o")"; fi; }
try "one digit too few in the buffer"            's/B=b+1; K=a-b+1;/B=b; K=a-b+1;/g'
try "carry not set when subtracting"             's/carry=!neg; /carry=0; /'
try "sign ignored: always subtract"              's/(D(i)^!neg)+carry/(D(i)^1)+carry/'
try "no correction at the end (ours)"            's/v= neg?D(i):0/v=0/'
try "no correction at the end (reader)"          's/if(kind==1){ if(neg)/if(kind==1){ if(0)/'
try "the digit of the next place taken"          's/P(i,t&1); prev=old;/P(i,t\&1); prev=i+1<B?buf[i+1]:0;/'
try "a sweep that reads two buffer places"       's/int old=G(i); small=(neg/int old=G(i); G((i+1)%B); small=(neg/'
try "two digits of d in one action"              's/int old=G(i); small=(neg/D(0);D(0); int old=G(i); small=(neg/'
try "one round too few"                          's/for(int k=K-1;k>=0;--k){/for(int k=K-1;k>=(K>2);--k){/'
try "width of the remainder one too small"       's/if(size&&((t&1)||!i)) \*wr=i+1/if(size\&\&((t\&1)||!i)) *wr=i?i:1/'
try "count: a skipped round costs nothing"       's/begin();                                                                                \/\* quotient/if(!x) --acts; begin(); \/* quotient/'
try "a cell formed in the size pass"             's/if(emit && k<\*wq) cell(q,k,x)/if(k<*wq) cell(q,k,x)/'
exit $bad
