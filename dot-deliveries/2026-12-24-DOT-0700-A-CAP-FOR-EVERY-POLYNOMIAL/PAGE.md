# How much allowance to give the polynomial checker
A yes is sound (0696). No means evidence not shown, not reducible.
The proposed cap here is a conservative paper envelope: whole-source
numerical kernel proof is not established; do not treat it as an adopted grant.

Read n, p, exponent a, both packed coefficients and all (degree,pack) fields.
Use N=max(2,n), P=max(2,p), e=max(1,a), m=#factors, R=max(raw naturals,m,1).
M=P^e, T=(N+1)M²+1; A=max(1, low N+1 digits of both coefficient packs).
u=2A+1, V=2(u+N)^N, d=floor(N/2).
h(u,V,0)=V; h(u,V,d+1)=(u+1)h(u+1,2V,d)+V.
H=h(u,V,d), D=A(H+1)^N, B=2D+2H+3.
K=max(R+N+m+2,T^(N+2),P^d+1,(P+2)^2,2M+2,N+3);
L=max(K+1,H+1,V+1,u+N+1,(H+1)^N+1,B+1,(M+T+1)(B+1)^(N+1)).
Let b=bits(K), c=bits(L), where bits(0)=1.
Count each helper's calls using FORMULA.md and its written sites; width c
for main/power/height/evaluate/center/group, b otherwise. The companion
formula.py implements these finite sums; arbitrary typed wrong evidence
needs raw packed widths and factor count too, not just decoded A.

Worked x^4+1: p=3,a=13, two degree2 lifted monic factors,
A=1, M=1594323, T=12709329141646,H=427378,B=66724097739502765952521.
On the delivered exact canonical evidence b=262,c=423.
The following ordered (W,C) cap contributions are all from call counts
times written tariff caps (include both branches conservatively).
power 13475232/61056; digits 2366656/21152; max2 11000/20;
maxDig 1733868/14232; subMod 55611264/480096; norm 60/0;
prime 586160/4220; candidate 2621136/22104; remainder 5240736/42588;
trial 1487440/10540; irreduc 2740/524; distinct 17163/1584;
valid 269910/4782; evaluate 6680268/35628; center 21006784/95392;
group 788476/6812; subsets 1077216/12880; heightNat 1130682/7620;
main 1893249/11879. Add entry 1/0, then sum each column separately.
This obtains the proposed sufficient pair; historical paid pair was
633851/24736. The proposed pair is much larger than payment.

The formula is not a physical memory/time promise. No interrupted run
is proof of a bad polynomial; the cap is not exact price or completeness.
