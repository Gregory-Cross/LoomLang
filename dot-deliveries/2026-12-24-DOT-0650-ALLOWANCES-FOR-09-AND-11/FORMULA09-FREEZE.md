PROPOSED candidate source-compositional 09 bound, frozen before new 09 price measurements. It covers public mathematical right-form finite/no-walk/unbounded claims: n>=1, valid question vertices and graph endpoints in 1..n, signed integer edge pairs canonical (one component zero), mask/potential arrays of length n as required by mode, natural indices (not necessarily valid), canonical integer components; negative v natural, may be invalid. Let M be maximum natural field/component of submitted question/evidence (can overstate), p=length path for finite or max three lengths for negative, p=0 for noPath, m=#edges. D=bits(max(6,n,m,p,M,3M,(p+1)M)). Each price is a pair. U=(1,0), Q=(4D+4+4bits(4D+4),2), A=(5D+3+4bits(4D+4),D), S=(5D+2+4bits(4D+4),D), J=(2D+2,0), L=(D+1,D), T=(3D+4,4), F=(D+2,2). bill(u,q,a,s,j,l,t,f)=uU+qQ+aA+sS+jJ+lL+tT+fF. split(k,step,end)=k*step+end.
scalar=5U+Q; vertex=9U+2scalar; natok=3U+scalar; signed=bill(21,0,0,0,2,1,0,0)+3scalar+2natok.
arrEnd=3U+Q;
maskScan(k)=split(k,bill(14,1,1,0,1,0,0,0)+scalar,arrEnd); mask(n)=8U+L+scalar+maskScan(n).
potScan(k)=split(k,bill(13,1,1,0,1,0,0,0)+signed,arrEnd); pot(n)=8U+L+scalar+potScan(n).
edgeValid=bill(19,0,0,0,3,1,0,0)+scalar+2vertex+signed; edgesValid(m)=split(m,bill(15,1,1,0,1,0,0,0)+edgeValid,arrEnd).
forward=backward=bill(11,0,0,2,2,0,0,0)+2scalar;
ineq=bill(13,0,4,0,6,0,0,0)+scalar;
finiteEdge=bill(42,0,0,6,9,0,0,0)+forward+backward+4scalar+ineq;
edgesFinite(m)=split(m,bill(16,1,1,0,1,0,0,0)+finiteEdge,arrEnd);
edgesForward(m)=split(m,bill(17,1,1,0,3,0,0,0)+forward,arrEnd).
walk(k)=split(k,bill(37,1,3,1,7,0,0,0)+vertex+scalar,bill(5,1,0,0,0,0,1,0)).
bounded(k)=14U+L+scalar+walk(k).
finite(n,p)=bill(101,0,2,8,18,2,0,1)+10scalar+2mask(n)+pot(n)+edgesFinite(m)+bounded(p).
noPath(n)=bill(29,0,0,2,3,1,0,0)+3scalar+mask(n)+edgesForward(m).
negative = bill(78,0,0,2,10,5,0,0)+9scalar+vertex+bounded(preLen)+bounded(cycLen)+bounded(postLen) (tentative until branch proof freeze; do not use as a promise).
dispatch(branch)=33U+J+3scalar+branch.
check(branch)=bill(43,0,0,0,5,2,0,0)+2scalar+2vertex+natok+edgesValid(m)+dispatch(branch).
grant = U+check(branch).
Freeze expected this overcounts mutually exclusive branches, likely larger than the previous 0637 candidate, but avoids terminal callback count. All mode numbers and shape requirements stay as bound graph. Any newly discovered necessary correction is a separately frozen amendment before evaluation, and incomplete theorem stays not a command entry.
