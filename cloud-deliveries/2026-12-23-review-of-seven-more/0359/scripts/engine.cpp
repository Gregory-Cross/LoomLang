// Reviewer's own E3 interpreter, driven by the author's real PROGRAM.json (converted to a flat table by common.py).
// Two uses:
//  concrete: runs one input, returns result and exact (W,C,events) by my reading of price table E3-b;
//  lazy: parts of the input are "holes" (any E3 value whatsoever). A hole is decided only when the program looks at
//        it, by exhaustive case distinction; naturals are intervals [lo,oo). So the leaves cover ALL values, except
//        that a tuple length compared with another undecided length is enumerated up to LCAP ("capped" counts the rest).
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <map>
#include <deque>
#include <iostream>
#include <sstream>
using namespace std; typedef unsigned long long u64; const u64 INF=~0ull;
enum {NAT,TUP,CAS,HOLE,NVAR,TAIL};
struct Val; struct Var; struct Tup{ vector<Val> k; };
struct Val{ int kind=NAT; int nm=0; u64 n=0; void*p=0; };
struct CaseV{ int tag; Val pay; };
struct Var{ int mask=7; u64 lo=0,hi=INF; Var*len=0; map<u64,Var*> ch; };
struct Node{ int op; int a=0,b=0; vector<int> k; vector<pair<int,int>> arms; int slot=0; vector<int> as; int els=-1; };
struct Def{ string name; int np,ns,root; vector<Node> s; };
enum {LOCAL,LIT,LET,CALL,TUPLE,CASE,CASEOF,LENGTH,GET,ADD,SUB,CMP};
vector<Def> D; vector<string> litn; vector<string> cn; vector<Val> litv; int entry;
int nTruth,nOrder,nOption,nPlanar;
deque<Tup> at_; deque<CaseV> ac_; deque<Var> av_; size_t ntup0,ncas0;
Val NONEV; 
int cid(const string&s){ for(size_t i=0;i<cn.size();i++) if(cn[i]==s) return i; cn.push_back(s); return cn.size()-1; }
inline int bits(u64 v){ return v? 64-__builtin_clzll(v):1; }
inline u64 h(const Val&v){ return v.kind==NAT? bits(v.n):1; }
Val nat(u64 n){ Val v; v.n=n; return v; }
Val mkt(vector<Val> k){ at_.push_back(Tup{move(k)}); Val v; v.kind=TUP; v.p=&at_.back(); return v; }
Val ordc[3]; Val mkc(int nm,int tag,Val pay){ ac_.push_back(CaseV{tag,pay}); Val v; v.kind=CAS; v.nm=nm; v.p=&ac_.back(); return v; }
Val hole(){ av_.push_back(Var()); Val v; v.kind=HOLE; v.p=&av_.back(); return v; }
// ---- choices
bool lazy=false, tainted=false; vector<pair<int,int>> tr; size_t tp; u64 capped,unhandled; u64 LCAP=8;
int choose(int n){ if(n<=1) return 0; if(tp<tr.size()){ return tr[tp++].first; } tr.push_back({0,n}); tp++; return 0; }
struct Cap{}; struct Bad{ const char*m; };
bool isk(Var*v,int bit){ if(v->mask==bit) return true; if(!(v->mask&bit)) return false; if(choose(2)==0){ v->mask=bit; return true;} v->mask&=~bit; return false; }
Val nv(Var*v){ v->mask=1; if(v->lo==v->hi) return nat(v->lo); Val r; r.kind=NVAR; r.p=v; r.n=0; return r; }
// forces nat-or-not: returns true if natural and normalises
bool isnat(Val&x){ if(x.kind==NAT) return true; if(x.kind==NVAR){ Var*v=(Var*)x.p; if(v->lo==v->hi) x=nat(v->lo+x.n); return true;} if(x.kind==HOLE){ if(isk((Var*)x.p,1)){ x=nv((Var*)x.p); return true;} return false;} return false; }
Var* tlen(Var*v){ if(!v->len){ av_.push_back(Var()); v->len=&av_.back(); v->len->mask=1;} return v->len; }
u64 conc(Val&x){ if(x.kind==NAT) return x.n; Var*v=(Var*)x.p; u64 span=v->hi-v->lo; if(v->hi==INF||span>100000) throw Bad{"concretise infinite"}; u64 c=v->lo+choose(span+1); v->lo=v->hi=c; x=nat(c+x.n); return x.n; }
void conccap(Val&x){ if(x.kind==NAT) return; Var*v=(Var*)x.p; if(v->hi!=INF){ conc(x); return;} if(v->lo>LCAP){ throw Bad{"lo>LCAP"}; } int c=choose(LCAP-v->lo+2); if(v->lo+c>LCAP){ capped++; throw Cap{}; } v->lo=v->hi=v->lo+c; x=nat(v->lo+x.n); }
int cmpv(Val&x,Val&y,int mode){ // 0 lt,1 eq,2 gt ; mode: grouping of result arms: 0 none, 1 {lt,eq}|gt, 2 lt|{eq,gt}, 3 eq|other
  // (3: 'other' keeps the wider interval, a superset, and marks the leaf tainted; an accepted tainted leaf is reported as unhandled)
  if(x.kind==NAT&&y.kind==NAT) return x.n<y.n?0:x.n==y.n?1:2;
  if(x.kind==NVAR&&y.kind==NVAR){ if(x.p==y.p) return x.n<y.n?0:x.n==y.n?1:2;
    Var*a=(Var*)x.p,*b=(Var*)y.p; u64 sa=a->hi==INF?INF:a->hi-a->lo, sb=b->hi==INF?INF:b->hi-b->lo;
    if(sb<=sa) conccap(y); else conccap(x); return cmpv(x,y,mode); }
  bool sw=false; Val*v=&x; u64 c=y.n; if(x.kind==NAT){ sw=true; v=&y; c=x.n; }
  Var*r=(Var*)v->p; // compare r+off with c
  if(c<v->n) return sw?0:2; c-=v->n; int gm=mode; if(sw&&(mode==1||mode==2)) gm=3-mode;
  // options
  struct O{int res;u64 lo,hi;}; O o[3]; int n=0; u64 lo=r->lo,hi=r->hi;
  auto push=[&](int res,u64 l,u64 hh){ if(l<=hh) o[n++]={res,l,hh}; };
  if(gm==1){ push(0,lo,min(hi,c)); push(2,max(lo,c+1),hi); }
  else if(gm==2){ if(c>0) push(0,lo,min(hi,c-1)); push(2,max(lo,c),hi); }
  else if(gm==3){ push(1,max(lo,c),min(hi,c)); if(!(lo==c&&hi==c)){ o[n++]={0,lo,hi}; } }
  else { if(c>0) push(0,lo,min(hi,c-1)); push(1,max(lo,c),min(hi,c)); push(2,max(lo,c+1),hi); }
  O q=o[choose(n)]; if(gm==3&&q.res==0) tainted=true; r->lo=q.lo; r->hi=q.hi; int res=q.res; return sw?2-res:res; }
// ---- machine
u64 W,C,E; u64 SL=2000000000ull; u64 WL=INF; bool stopped; struct Stop{};
struct Args{ int d; Val a[16]; };
bool cover=false; vector<vector<u64>> cov; // counts per site
inline void ch(u64 w,u64 c){ if(W+w>WL) throw Stop{}; W+=w; C+=c; if(++E>SL) throw Bad{"step limit"}; }
int mutD=-1,mutS=-1,mutK=0; // mutate: site replaced (kind 1: case_of -> arm 'true' ; kind 2: -> arm false)
vector<Val> stk; vector<char> ovr; 
Val ev(int d,int s,size_t base,bool tail,Args&ta);
Val invoke(int d,Val*args){ Args ta; Val*src=args; size_t base=stk.size(); while(true){ Def&f=D[d]; stk.resize(base+f.ns); for(int i=0;i<f.np;i++) stk[base+i]=src[i]; Val r=ev(d,f.root,base,true,ta); if(r.kind==TAIL){ d=ta.d; src=ta.a;} else { stk.resize(base); return r; } } }
int armkey(int d,int s){ Node&n=D[d].s[s]; return n.op==LIT? n.a: -1-s; }
int litkey(int op,int a){ return a; }
Val getv(Val x,Val y){ // values
  bool t; if(x.kind==HOLE) t=isk((Var*)x.p,2); else t=x.kind==TUP;
  bool yn=isnat(y);
  if(!t||!yn){ ch(h(x)+h(y)+1,0); return NONEV; }
  if(x.kind==TUP){ Tup*tp_=(Tup*)x.p; size_t sz=tp_->k.size(); if(y.kind==NVAR){ Val b=nat(sz); if(cmpv(y,b,2)!=0){ ch(0,0); return NONEV;} conc(y);} 
    if(y.n>=sz){ ch(h(x)+h(y)+1,0); return NONEV; } ch(2+bits(y.n),0); return tp_->k[y.n]; }
  Var*v=(Var*)x.p; if(y.kind==NVAR) conc(y); Val L=nv(tlen(v)); Val q=y; if(cmpv(q,L,2)!=0){ ch(0,0); return NONEV; } ch(0,0);
  Var*&c=v->ch[y.n]; if(!c){ av_.push_back(Var()); c=&av_.back(); } Val r; r.kind=HOLE; r.p=c; return r; }
Val ev(int d,int s,size_t base,bool tail,Args&ta){
 while(true){ Node&n=D[d].s[s]; if(cover) cov[d][s]++;
  if(d==mutD&&s==mutS){ for(size_t i=0;i<n.arms.size();i++) if(n.arms[i].first==mutK){ s=n.arms[i].second; goto next; } }
  switch(n.op){
  case LOCAL: ch(1,0); return stk[base+n.slot];
  case LIT: ch(1,0); return litv[n.a];
  case LET: { Val x=ev(d,n.a,base,false,ta); stk[base+n.slot]=x; s=n.b; goto next; }
  case CALL: { Val a[16]; int j=0; for(int k:n.k) a[j++]=ev(d,k,base,false,ta); ch(1,0); if(tail){ ta.d=n.a; for(int i=0;i<j;i++) ta.a[i]=a[i]; Val r; r.kind=TAIL; return r;} return invoke(n.a,a); }
  case TUPLE: { vector<Val> a; u64 w=0; for(int k:n.k){ a.push_back(ev(d,k,base,false,ta)); w+=h(a.back()); } ch(w+a.size()+1,a.size()+1); return mkt(a); }
  case CASE: { Val x=ev(d,n.k[0],base,false,ta); ch(h(x)+2,2); return mkc(n.a,n.b,x); }
  case CASEOF: { Val x; Node&q=D[d].s[n.k[0]];
     if(lazy&&q.op==CMP&&n.arms.size()==3){ Val a=ev(d,q.k[0],base,false,ta),b=ev(d,q.k[1],base,false,ta); bool na=isnat(a),nb=isnat(b); if(!na||!nb){ ch(0,0); x=NONEV;} else { int k0=armkey(d,n.arms[0].second),k1=armkey(d,n.arms[1].second),k2=armkey(d,n.arms[2].second); int m=k0==k1?1:k1==k2?2:0; /* mode 3 unused, loses precision */ int r=cmpv(a,b,m); ch(0,0); x=ordc[r]; } }
     else x=ev(d,n.k[0],base,false,ta);
     if(x.kind==HOLE||x.kind==NVAR) throw Bad{"case_of on hole"};
     if(x.kind!=CAS||x.nm!=n.a) return NONEV; CaseV*c=(CaseV*)x.p; bool f=false;
     for(size_t i=0;i<n.arms.size();i++) if(n.arms[i].first==c->tag){ stk[base+n.as[i]]=c->pay; s=n.arms[i].second; f=true; break; }
     if(!f) throw Bad{"uncovered"}; goto next; }
  case LENGTH: { Val x=ev(d,n.k[0],base,false,ta); if(x.kind==HOLE&&isk((Var*)x.p,2)){ ch(0,0); return nv(tlen((Var*)x.p)); }
     if(x.kind!=TUP){ ch(h(x)+1,0); return NONEV; } u64 j=((Tup*)x.p)->k.size(); ch(1+bits(j),bits(j)); return nat(j); }
  case GET: { Val x=ev(d,n.k[0],base,false,ta); Val y=ev(d,n.k[1],base,false,ta); return getv(x,y); }
  default: { Val x=ev(d,n.k[0],base,false,ta),y=ev(d,n.k[1],base,false,ta); bool a=isnat(x),b=isnat(y); if(!a||!b){ ch(h(x)+h(y)+1,0); return NONEV; }
     if(n.op==CMP){ if(lazy){ int r=cmpv(x,y,0); ch(0,0); return ordc[r]; } int u=bits(x.n),t=bits(y.n),m=max(u,t),p=bits(2*(u+t+2)); ch(u+t+4+4*p+(u==t?2*m:0),2); return ordc[x.n<y.n?0:x.n==y.n?1:2]; }
     if(x.kind==NVAR&&y.kind==NAT&&n.op==ADD){ ch(0,0); x.n+=y.n; return x; }
     if(x.kind==NVAR) conc(x); if(y.kind==NVAR) conc(y);
     int u=bits(x.n),t=bits(y.n),m=max(u,t),p=bits(2*(u+t+2));
     if(n.op==ADD){ u64 r=x.n+y.n; if(r<x.n) throw Bad{"overflow"}; ch(u+t+3*(m+1)+4*p,bits(r)); return nat(r);} 
     u64 r=x.n>y.n?x.n-y.n:0; ch(u+t+u+4*p+2*(m+1),bits(r)); return nat(r); }
  }
  next:; } }
// ---- text
void show(ostream&o,const Val&v){ if(v.kind==NAT) o<<v.n; else if(v.kind==TUP){ o<<"("; for(auto&k:((Tup*)v.p)->k){ o<<" "; show(o,k);} o<<" )"; } else if(v.kind==CAS){ o<<"{ "<<cn[v.nm]<<" "<<((CaseV*)v.p)->tag<<" "; show(o,((CaseV*)v.p)->pay); o<<" }"; } else if(v.kind==HOLE){ Var*x=(Var*)v.p; if(x->mask==1){ if(x->lo==x->hi) o<<x->lo; else o<<"["<<x->lo<<".."<<(x->hi==INF?string("oo"):to_string(x->hi))<<"]"; } else if(x->mask==2){ Var*l=tlen(x); if(l->lo==l->hi){ o<<"("; for(u64 i=0;i<l->lo;i++){ o<<" "; auto it=x->ch.find(i); if(it==x->ch.end()) o<<"?"; else { Val c; c.kind=HOLE; c.p=it->second; show(o,c);} } o<<" )"; } else o<<"(len["<<l->lo<<".."<<(l->hi==INF?string("oo"):to_string(l->hi))<<"])"; } else o<<"?"<<x->mask; } else { Val y=v; isnat(y); if(y.kind==NAT) o<<y.n; else o<<"nvar"; } }
bool parse(istream&in,Val&v){ string t; if(!(in>>t)) return false; if(t=="("){ vector<Val> k; while(true){ in>>ws; if(in.peek()==')'){ in>>t; break;} Val c; if(!parse(in,c)) return false; k.push_back(c);} v=mkt(k); return true; }
  if(t=="{"){ string nm; int tag; in>>nm>>tag; Val c; parse(in,c); in>>t; v=mkc(cid(nm),tag,c); return true; }
  if(t=="?"){ v=hole(); return true; } if(t=="n?"){ // natural interval lo hi
    u64 lo,hi; in>>lo>>hi; v=hole(); Var*x=(Var*)v.p; x->mask=1; x->lo=lo; x->hi=hi; return true; }
  if(t[0]>='0'&&t[0]<='9'){ v=nat(strtoull(t.c_str(),0,10)); return true; } return false; }
void loadp(const char*fn){ FILE*f=fopen(fn,"r"); if(!f){ perror(fn); exit(2);} char buf[100000]; auto rd=[&](){ string s; int c; while((c=fgetc(f))!=EOF&&c<=32); while(c!=EOF&&c>32){ s+=c; c=fgetc(f);} return s; }; auto ri=[&](){ return atoi(rd().c_str()); };
 int nl=ri(); for(int i=0;i<nl;i++){ string nm=rd(); int nt=ri(); string s; for(int j=0;j<nt;j++) s+=rd()+" "; istringstream is(s); Val v; parse(is,v); litv.push_back(v); litn.push_back(nm); }
 int nd=ri(); entry=ri(); D.resize(nd); for(int i=0;i<nd;i++){ Def&d=D[i]; d.name=rd(); d.np=ri(); d.ns=ri(); d.root=ri(); int m=ri(); d.s.resize(m); for(int j=0;j<m;j++){ Node&n=d.s[j]; n.op=ri(); if(n.op==CASEOF||n.op==CASE) n.a=cid(rd()); else n.a=ri(); n.b=ri(); n.slot=ri(); int k=ri(); while(k--) n.k.push_back(ri()); k=ri(); while(k--){ int t=ri(),s=ri(),sl=ri(); n.arms.push_back({t,s}); n.as.push_back(sl);} } } fclose(f); (void)buf; }
int main(int c,char**v){ // engine table  ; reads commands from stdin
 cid("option"); cid("truth"); cid("order"); cid("planar"); nOption=0;nTruth=1;nOrder=2;nPlanar=3; loadp(v[1]); // litv[0] must be the empty tuple
 NONEV=mkc(nOption,0,litv[0]); for(int i=0;i<3;i++) ordc[i]=mkc(nOrder,i,litv[0]); size_t t0=at_.size(),c0=ac_.size(); stk.reserve(1<<20); cov.resize(D.size()); for(size_t i=0;i<D.size();i++) cov[i].assign(D[i].s.size(),0);
 string line; while(getline(cin,line)){ if(line.empty()) continue; istringstream is(line); string cmd; is>>cmd;
  if(cmd=="mut"){ is>>mutD>>mutS>>mutK; continue; } if(cmd=="wl"){ long long x; is>>x; WL=x<0?INF:x; continue; } if(cmd=="lcap"){ is>>LCAP; continue; } if(cmd=="cover"){ is>>cover; continue; } if(cmd=="steps"){ is>>SL; continue; }
  if(cmd=="covdump"){ for(size_t i=0;i<D.size();i++) for(size_t j=0;j<D[i].s.size();j++) cout<<"cov "<<i<<" "<<j<<" "<<cov[i][j]<<"\n"; cout<<"end\n"<<flush; continue; }
  if(cmd=="run"){ lazy=false; Val x; if(!parse(is,x)){ cout<<"parse-error\n"<<flush; continue; } W=C=E=0; string st="ok"; Val r; try{ stk.clear(); ch(1,0); r=invoke(entry,&x);}catch(Stop&){ st="stop"; }catch(Bad&b){ st=string("bad:")+b.m; } cout<<st<<" "<<W<<" "<<C<<" "<<E<<" "; if(st=="ok") show(cout,r); cout<<"\n"<<flush; while(at_.size()>t0) at_.pop_back(); while(ac_.size()>c0) ac_.pop_back(); continue; }
  if(cmd=="iso"||cmd=="path"||cmd=="cycle"||cmd=="pathmid"){ lazy=false; long lo,hi; is>>lo>>hi; for(long n=lo;n<=hi;n++){ // scale families
     long m=cmd=="iso"?0:cmd=="cycle"?n:n-1; vector<Val> G; vector<vector<u64>> R(n); for(long i=0;i<m;i++){ long a=i,b=(i+1)%n; G.push_back(mkt({nat(a),nat(b)})); R[a].push_back(2*i); R[b].push_back(2*i+1);} 
     vector<u64> tl(2*m),jp(2*m),fh(2*m),fp(2*m); vector<char> seen(2*m,0); vector<Val> RV,H; for(long u=0;u<n;u++){ vector<Val> r; for(size_t j=0;j<R[u].size();j++){ r.push_back(nat(R[u][j])); tl[R[u][j]]=u; jp[R[u][j]]=j;} RV.push_back(mkt(r)); }
     for(long d=0;d<2*m;d++) if(!seen[d]){ vector<Val> f; long e=d; do{ seen[e]=1; fh[e]=H.size(); fp[e]=f.size(); f.push_back(nat(e)); long t=e^1; auto&r=R[tl[t]]; e=r[(jp[t]+1)%r.size()]; }while(e!=d); H.push_back(mkt(f)); }
     vector<Val> DV; for(long d=0;d<2*m;d++) DV.push_back(mkt({nat(tl[d]),nat(jp[d]),nat(fh[d]),nat(fp[d]),nat(d^1)}));
     vector<Val> A; for(long u=0;u<n;u++){ if(cmd=="iso") A.push_back(mkt({nat(u),nat(0),nat(0)})); else if(cmd=="path") A.push_back(mkt({nat(0),nat(u),nat(u?u-1:m)})); else if(cmd=="pathmid"){ long r=n/2; A.push_back(mkt({nat(r),nat(labs(u-r)),nat(u==r?m:u<r?u:u-1)})); } else { long a=u,b=n-u; if(u==0) A.push_back(mkt({nat(0),nat(0),nat(m)})); else if(a<=b) A.push_back(mkt({nat(0),nat(a),nat(u-1)})); else A.push_back(mkt({nat(0),nat(b),nat(u)})); } }
     Val x=mkt({nat(n),mkt(G),nat(0),mkt({mkt(RV),mkt(DV),mkt(H),mkt(A)})}); W=C=E=0; string st="ok"; Val r; try{ stk.clear(); ch(1,0); r=invoke(entry,&x);}catch(Stop&){ st="stop"; }catch(Bad&b){ st=string("bad:")+b.m; } cout<<cmd<<" "<<n<<" "<<st<<" "<<W<<" "<<C<<" "<<E<<" "; if(st=="ok") show(cout,r); cout<<"\n"<<flush; while(at_.size()>t0) at_.pop_back(); while(ac_.size()>c0) ac_.pop_back(); } continue; }
  if(cmd=="lazy"){ // lazy <maxprint> <maxleaves> value
     lazy=true; long mp; u64 ml; is>>mp>>ml; string rest; getline(is,rest); tr.clear(); capped=unhandled=0; u64 leaves=0,acc=0,ref=0,slack=0; map<string,u64> res; string bad; bool hitcap=false; vector<string> pr;
     // optional range split: handled by caller through the input
     Val x0; size_t tb=t0,cb=c0; vector<Var> hv; while(at_.size()>t0) at_.pop_back(); while(ac_.size()>c0) ac_.pop_back(); // the input is parsed once; holes are reset per leaf
     while(true){ if(leaves>=ml){ hitcap=true; break; } while(at_.size()>tb) at_.pop_back(); while(ac_.size()>cb) ac_.pop_back(); tp=0; if(!leaves){ av_.clear(); istringstream iv(rest); if(!parse(iv,x0)){ bad="parse"; break; } tb=at_.size(); cb=ac_.size(); for(auto&q:av_) hv.push_back(q); }
        while(av_.size()>hv.size()) av_.pop_back(); for(size_t i=0;i<hv.size();i++) av_[i]=hv[i]; Val x=x0; W=C=E=0; tainted=false; stk.clear(); Val r; string st; try{ ch(1,0); r=invoke(entry,&x); if(r.kind==CAS&&r.nm==nPlanar){ st="planar."+to_string(((CaseV*)r.p)->tag);} else { ostringstream o; show(o,r); st=o.str(); } }catch(Cap&){ st="CAPPED"; }catch(Bad&b){ st=string("BAD:")+b.m; unhandled++; }
        leaves++; res[st]++; if(st[0]=='p'){ if(tainted) unhandled++; ostringstream o; show(o,x); string s=o.str(); bool sl=s.find('?')!=string::npos||s.find("oo")!=string::npos||s.find("len[")!=string::npos||s.find("..")!=string::npos||s.find("nvar")!=string::npos; if(sl) slack++; if((long)pr.size()<mp) pr.push_back(st+(sl?" SLACK ":" exact ")+s); }
        while(!tr.empty()&&tr.back().first+1>=tr.back().second) tr.pop_back(); if(tr.empty()) break; tr.back().first++; }
     for(auto&s:pr) cout<<"acc "<<s<<"\n"; cout<<"leaves "<<leaves<<" capped "<<capped<<" unhandled "<<unhandled<<" slack "<<slack<<" limit "<<hitcap<<" ;"; for(auto&k:res) cout<<" ["<<k.first<<"]="<<k.second; cout<<" "<<bad<<"\nend\n"<<flush; continue; }
  cout<<"unknown "<<cmd<<"\n"<<flush; } }
