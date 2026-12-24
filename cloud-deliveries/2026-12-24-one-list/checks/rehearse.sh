. /root/env.sh; D=$REPO/cloud-deliveries/2026-12-24-one-list; cd $S; rm -rf r_*
go(){ python3 -B $D/apply.py $S/src.git $S/r_$1 --rehearse ${2:+--owner $2} > my/r_$1.log 2>&1; echo "$1 exit $? $(grep -c . my/r_$1.log) $(git -C r_$1 rev-parse HEAD^{tree}) $(tail -1 my/r_$1.log | cut -c1-90)"; }
go all all & go none & wait; go one a,i,p,v & go two b,k,s,g,u,r & wait; go three i,q,v,b,t & go four a,n,p,b,l,j & wait
