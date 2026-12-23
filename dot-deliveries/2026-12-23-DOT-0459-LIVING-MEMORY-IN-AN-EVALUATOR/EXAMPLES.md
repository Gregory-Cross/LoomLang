# Twelve hand traces (PROPOSED)
Notation: numbered events as (V,R,g; W,C; A), prior V/R, requested growth and quote, A=V+R+g at successful Commit. Releases show subsequent V+R; structural operations do not pay. Each starts with admitted p=1, pool z=0 and empty tuple; ample W,C,L unless stated. Frame F=1+1+r. Natural h(1)=h(0)=1. These are paper derivations, not actual compiled runs.

1. Return p: r=1,F=3. Entry (0,0,3;1,0;3), local (0,3,0;1,0;3), return releases frame →0. Peak3, paid(2,0).
2. Form empty tuple: F=3. Entry (0,0,3;1,0;3), tuple (0,3,1;1,1;4), return frame release →1. Peak4, paid(2,1).
3. Tuple(p,p): r=2,F=4. Entry (0,0,4;1,0;4), local (0,4,0;1,0;4), local same name (0,4,0;1,0;4), tuple (0,4,3;5,3;7), return →3. Peak7, paid(8,3).
4. Tuple(empty formation,empty formation): F=4. Entry (0,0,4;1,0;4); first empty (0,4,1;1,1;5); second (1,4,1;1,1;6); tuple (2,4,3;5,3;9); return →5. Distinct equal formations, peak9, paid(8,5).
5. let x=empty formation in tuple(x,x): F=5 (r=3). Entry (0,0,5;1,0;5); empty (0,5,1;1,1;6); read (1,5,0;1,0;6); read (1,5,0;1,0;6); tuple (1,5,3;5,3;9); release two reads and binder (alias remains reachable); return →4. Peak9, paid(9,4).
6. get(tuple(p),z): F=4. Entry (0,0,4;1,0;4); read (0,4,0;1,0;4); tuple (0,4,2;3,2;6); literal (2,4,0;1,0;6); get (2,4,0;3,0;6); release tuple →4; return →0. Peak6 paid(9,2).
7. length(tuple(p)): F=3. Entry (0,0,3;1,0;3); read (0,3,0;1,0;3); tuple (0,3,2;3,2;5); length (2,3,1;2,1;6); release tuple →4; return →1. Peak6 paid(7,3).
8. add(p,p): F=4. For a=b=1,m=1,pwidth=4. Entry (0,0,4;1,0;4); two reads each (0,4,0;1,0;4); add (0,4,2;24,2;6); return →2. Peak6 paid(27,2). Same program L=5: last event refused, deficit1, paid(3,0), peak4; no formed name.
9. Same add with W=3,C=0,L=4: first three events as #8; add refuses work before C/live, paid(3,0), peak4. W=27,C=0,L=4 instead refuses construction, no live deficit.
10. Ordinary call f(p)=g(p), g(q)=tuple(q): Ff=3,Fg=3. Entry (0,0,3;1,0;3); read (0,3,0;1,0;3); call (0,3,3;1,0;6); callee read (0,6,0;1,0;6); tuple (0,6,2;3,2;8); callee return →5, caller return →2. Peak8 paid(7,2).
11. analysis(case truth.1(p)) arm1 x→x: r=max(1,1,2)=2,F=4. Entry (0,0,4;1,0;4); read (0,4,0;1,0;4); case (0,4,2;3,2;6); payload transfer releases case →4; arm read (0,4,0;1,0;4); arm release and return →0. Peak6 paid(6,2).
12. f(q) ruled, start immortal truth.1(z); truth.1(x)→f(truth.0(empty)), truth.0()→z. Largest r=1, plus one pattern variable gives F=4. Entry (0,0,4;1,0;4); select first arm; literal empty (0,4,0;1,0;4); case (0,4,2;3,2;6); jump (2,4,0;1,0;6); old parameters/binder release, new argument survives; second head literal z (2,4,0;1,0;6); release new argument/frame →0. Peak6 paid(7,2).
