// box.cpp: exhaustive boxes over the real program graphs. Truth by own bit-mask enumeration; each box also checks "accepted iff the
// written specification holds" (completeness), specification evaluated on masks. usage: box p.txt x.txt [A|B|C|D|E ...]
#include "e3.hpp"
#include <algorithm>
#include <set>
using namespace std;typedef vector<int> VI;
static Prog P,X;static vector<V*> keep;static Arena T;
static V mk(const vector<V>&t){V*q=T.get(t.size()+1);for(size_t i=0;i<t.size();i++)q[i]=t[i];return tup(q,t.size());}
static V vec(int x,int n){vector<V>t;for(int i=0;i<n;i++)t.push_back(nat(x>>i&1));return mk(t);}
static V mat(const VI&M,int n){vector<V>t;for(int g:M)t.push_back(vec(g,n));return mk(t);}
#define wt __builtin_popcount
static VI span(const VI&G){VI s{0};for(int g:G){size_t k=s.size();for(size_t i=0;i<k;i++)s.push_back(s[i]^g);}return s;}
static int mind(const VI&s){int d=0;for(int x:s)if(x&&(!d||wt(x)<d))d=wt(x);return d;} // 0 = one-word code
struct Cnt{u64 run=0,acc[5]={0},fals=0,stop=0,miss=0,extra=0,none=0,f0=0;}K;
static void rep(const char*w,const V&in,int c,bool sp){if(K.fals+K.miss+K.extra+K.stop<6)printf("  %s claim=%d spec=%d %s\n",w,c,sp,show(in).c_str());}
static void one(Prog&p,const V&in,int d,int dm,bool spec){K.run++;V o;int r=p.run(in,o),c;if(r){K.stop++;rep("STOP",in,-r,spec);return;}
 c=(o.k==CASE&&o.ch==CODE&&o.p->k==TUP&&!o.p->len)?o.j:-1;if(c<0){if(o.k==CASE&&o.ch==TRUTH&&!o.j)K.f0++;else if(o.k==CASE&&o.ch==OPTION)K.none++;else{K.stop++;rep("ODD",in,c,spec);}}
 bool tr=c<0||(c==1?dm>0&&dm<d:c==3?dm==0:dm==d&&d>0);if(c>=0)K.acc[c]++;if(!tr){K.fals++;rep("FALSE CLAIM",in,c,spec);}
 if(spec&&c<0){K.miss++;rep("HONEST REFUSED",in,c,spec);}if(!spec&&c>=0){K.extra++;rep("ACCEPTED OUTSIDE SPEC",in,c,spec);}}
static void done(const string&s){printf("%s: runs %llu; accepted code.0/1/2/3/4 = %llu/%llu/%llu/%llu/%llu; truth.0 %llu, none %llu; stops/other %llu; FALSE ACCEPTED %llu; honest refused %llu; accepted outside spec %llu\n",s.c_str(),(unsigned long long)K.run,(unsigned long long)K.acc[0],(unsigned long long)K.acc[1],(unsigned long long)K.acc[2],(unsigned long long)K.acc[3],(unsigned long long)K.acc[4],(unsigned long long)K.f0,(unsigned long long)K.none,(unsigned long long)K.stop,(unsigned long long)K.fals,(unsigned long long)K.miss,(unsigned long long)K.extra);fflush(stdout);K=Cnt();}
template<class F>static void allM(int m,int n,F f){for(u64 z=0;z<(1ull<<(m*n));z++){VI M;for(int i=0;i<m;i++)M.push_back(z>>(i*n)&((1<<n)-1));f(M);}}
static vector<VI> subs(int n,int t){vector<VI>r;for(int l=0;l<=t;l++){VI c(l);for(int i=0;i<l;i++)c[i]=i;if(l>n)break;for(;;){r.push_back(c);int i=l-1;while(i>=0&&c[i]==n-l+i)i--;if(i<0)break;c[i]++;for(int k=i+1;k<l;k++)c[k]=c[k-1]+1;}}return r;}
static int syn(const VI&H,const VI&I){int a=0;for(int h:H){int p=0;for(int i:I)p^=h>>i&1;a=2*a+p;}return a;}
struct Row{VI I;int sy,pos;};
static void order(vector<Row>&S,VI&R){R.resize(S.size());for(size_t i=0;i<R.size();i++)R[i]=i;stable_sort(R.begin(),R.end(),[&](int a,int b){return S[a].sy<S[b].sy;});for(size_t i=0;i<R.size();i++)S[R[i]].pos=i;}
static V evid(const VI&H,int n,int q,int t,const vector<Row>&S,const VI&R){vector<V>s,r;for(auto&x:S){vector<V>I;for(int i:x.I)I.push_back(nat(i));s.push_back(mk({mk(I),nat(x.sy),nat(x.pos)}));}for(int i:R)r.push_back(nat(i));return mk({mat(H,n),nat(q),nat(t),mk(s),mk(r)});}
static bool low(const VI&G,int n,int d,const VI&H,int q,int t){if(!(q==1||q==2||q==4)||t>n||2*t+q!=d)return false;for(int g:G)for(int h:H)if(wt(g&h)&1)return false;for(int g:G)if(wt(g)%q)return false;if(q==4)for(int a:G)for(int b:G)if(wt(a&b)&1)return false;
 set<int>s;for(auto&I:subs(n,t))if(!s.insert(syn(H,I)).second)return false;return true;}
int main(int c,char**v){P.load(v[1]);X.load(v[2]);P.ecap=X.ecap=50000000;string w=c>3?v[3]:"ABCDE";
 if(w.find('A')!=string::npos)for(int m=0;m<=3;m++)for(int n=0;n<=4;n++){ // all G, d<=n+2, modes 0..4, all coefficient words x all words, evidence () or full table; and witness ()
  allM(m,n,[&](const VI&G){T.reset();V g=mat(G,n);VI s=span(G);int dm=mind(s);vector<V>t;for(int x:s)t.push_back(vec(x,n));V ev[2]={EMPTY,mk(t)};
   vector<V>co,wo;for(int a=0;a<1<<m;a++)co.push_back(vec(a,m));for(int x=0;x<1<<n;x++)wo.push_back(vec(x,n));bool z=dm==0;
   for(int d=0;d<=n+2;d++)for(int md=0;md<5;md++)for(int e=0;e<2;e++){for(int a=-1;a<1<<m;a++)for(int x=0;x<(a<0?1:1<<n);x++){V wi=a<0?EMPTY:mk({co[a],wo[x]});V f[6]={nat(n),g,nat(d),nat(md),wi,ev[e]};
     bool ok=a>=0&&s[a]==x&&x,sp=md==0?ok&&e==1&&wt(x)==d&&d==dm:md==1?ok&&e==0&&wt(x)<d:md==3?d==0&&a<0&&e==0&&z:false;one(P,tup(f,6),d,dm,sp);}}});
  done("A m="+to_string(m)+" n="+to_string(n));}
 if(w.find('B')!=string::npos)for(int m=0;m<=2;m++)for(int n=1;n<=3;n++){ // every binary table of 2^m rows, all G, d<=n+1, each coefficient word with its right word
  allM(m,n,[&](const VI&G){VI s=span(G);int dm=mind(s);allM(1<<m,n,[&](const VI&W){T.reset();V g=mat(G,n),t=mat(W,n);for(int a=0;a<1<<m;a++){V wi=mk({vec(a,m),vec(s[a],n)});for(int d=0;d<=n+1;d++){V f[6]={nat(n),g,nat(d),nat(0),wi,t};one(P,tup(f,6),d,dm,W==s&&wt(s[a])==d&&d&&d==dm);}}});});
  done("B m="+to_string(m)+" n="+to_string(n));}
 int cs[][3]={{0,2,2},{1,1,2},{1,2,2},{1,3,2},{1,4,2},{1,5,1},{2,1,2},{2,2,2},{2,3,2},{2,4,2},{1,3,3},{2,3,3},{3,3,2}};
 int from=c>4?atoi(v[4]):0,no=0; // 4th argument: first case number of box C
 if(w.find('C')!=string::npos)for(auto&k:cs){if(no++<from)continue;int m=k[0],n=k[1]; // strong arm: all G, all H up to r rows, q 0..5, t 0..n+1, d<=n+2, each coefficient word; table and order computed from H
  allM(m,n,[&](const VI&G){VI s=span(G);int dm=mind(s);for(int r=0;r<=k[2];r++)allM(r,n,[&](const VI&H){for(int t=0;t<=n+1;t++){T.reset();vector<Row>S;for(auto&I:subs(n,t))S.push_back({I,syn(H,I),0});VI R;order(S,R);V g=mat(G,n);vector<V>wi;for(int a=0;a<1<<m;a++)wi.push_back(mk({vec(a,m),vec(s[a],n)}));
    for(int q=0;q<6;q++){V e=evid(H,n,q,t,S,R);for(int d=0;d<=n+2;d++){bool l=low(G,n,d,H,q,t);for(int a=0;a<1<<m;a++){V f[6]={nat(n),g,nat(d),nat(2),wi[a],e};one(P,tup(f,6),d,dm,l&&d&&wt(s[a])==d);}}}}});});
  done("C m="+to_string(m)+" n="+to_string(n)+" r<="+to_string(k[2]));}
 if(w.find('D')!=string::npos)for(int n=3;n<=4;n++)for(int m=1;m<=(n==4?2:1);m++){ // forged syndrome tables, t=1,q=1,d=3: every change of <=2 rows to any (index list, syndrome 0..3, position), order list honest / re-sorted / one entry changed
  VI Ls;vector<VI>IL={{}};for(int i=0;i<=n;i++)IL.push_back({i});IL.push_back({0,1});IL.push_back({0,0});
  allM(m,n,[&](const VI&G){VI s=span(G);int dm=mind(s);int a=-1;for(size_t i=0;i<s.size();i++)if(wt(s[i])==3)a=i;if(a<0)return;
   allM(2,n,[&](const VI&H){for(int g:G)for(int h:H)if(wt(g&h)&1)return;vector<Row>S0;for(auto&I:subs(n,1))S0.push_back({I,syn(H,I),0});VI R0;order(S0,R0);bool l=low(G,n,3,H,1,1);int N=S0.size();
    vector<Row>al;for(auto&I:IL)for(int y=0;y<4;y++)for(int p=0;p<N;p++)al.push_back({I,y,p});
    auto tryS=[&](const vector<Row>&S,const VI&R){T.reset();V f[6]={nat(n),mat(G,n),nat(3),nat(2),mk({vec(a,m),vec(s[a],n)}),evid(H,n,1,1,S,R)};bool same=R==R0;for(int i=0;i<N&&same;i++)same=S[i].I==S0[i].I&&S[i].sy==S0[i].sy&&S[i].pos==S0[i].pos;one(P,tup(f,6),3,dm,same&&l);};
    auto vars=[&](vector<Row>S,bool full){tryS(S,R0);auto S1=S;VI R;order(S1,R);tryS(S1,R);tryS(S,R);if(full)for(int i=0;i<N;i++)for(int y=0;y<=N;y++){VI Q=R0;Q[i]=y;tryS(S,Q);}};
    vars(S0,true);for(int i=0;i<N;i++)for(auto&x:al){auto S=S0;S[i]=x;vars(S,true);if(m==1||(H[0]<=H[1]&&G[0]<=G[1]))for(int j=i+1;j<N;j++)for(auto&y:al){auto S2=S;S2[j]=y;vars(S2,false);}}
    for(int i=0;i<N;i++){auto S=S0;S.erase(S.begin()+i);VI R;order(S,R);tryS(S,R);S=S0;S.insert(S.begin()+i,S0[i]);order(S,R);tryS(S,R);} });});
  done("D m="+to_string(m)+" n="+to_string(n));}
 int es[][4]={{0,2,2,1},{1,1,2,1},{1,2,2,1},{1,3,2,1},{2,1,2,1},{2,2,1,1},{1,4,2,0},{2,2,2,0},{2,3,2,0},{2,4,1,0},{3,3,1,0}};
 if(w.find('E')!=string::npos)for(auto&k:es){int m=k[0],n=k[1]; // extension arm: all G, X = every m x (n+1) matrix (k[3]) or the right one, all H (n+1 columns), q 1,2,4, t<=2, d<=n+2, modes 4 (and 0..3,5 for the right X with r=0)
  allM(m,n,[&](const VI&G){VI s=span(G),E;int dm=mind(s);for(int g:G)E.push_back(g|(wt(g)&1)<<n);auto go=[&](const VI&Y){for(int r=0;r<=k[2];r++)allM(r,n+1,[&](const VI&H){for(int t=0;t<=2;t++){T.reset();vector<Row>S;for(auto&I:subs(n+1,t))S.push_back({I,syn(H,I),0});VI R;order(S,R);V g=mat(G,n),x=mat(Y,n+1);vector<V>wi;for(int a=0;a<1<<m;a++)wi.push_back(mk({vec(a,m),vec(s[a],n)}));
     for(int q:{1,2,4}){V e=mk({x,evid(H,n+1,q,t,S,R)});for(int d=0;d<=n+2;d++){bool l=Y==E&&low(Y,n+1,d+1,H,q,t);for(int a=0;a<1<<m;a++)for(int md=(r==0&&Y==E?0:4);md<=(r==0&&Y==E?5:4);md++){V f[6]={nat(n),g,nat(d),nat(md),wi[a],e};one(X,tup(f,6),d,dm,md==4&&l&&d&&wt(s[a])==d);if(l&&d&&wt(s[a])==d&&d%2==0&&md==4)printf("EVEN d accepted by code.4\n");}}}}});};
   if(k[3])allM(m,n+1,go);else go(E);});
  done("E m="+to_string(m)+" n="+to_string(n)+" r<="+to_string(k[2])+(k[3]?" all X":" right X"));}
}
