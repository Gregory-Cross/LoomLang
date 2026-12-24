// Independent width-layer census. Cost determined by the content set itself.
// Linux flock only for shared resource scheduling; arithmetic unsigned integers.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <thread>
#include <unordered_set>
#include <vector>
#include <fcntl.h>
#include <sys/file.h>
#include <unistd.h>
using namespace std;
using V=vector<uint32_t>;
struct Hash {size_t operator()(V const& v)const noexcept {
 uint64_t h=0x9e3779b97f4a7c15ULL;
 for(uint32_t x:v){h^=x+0x9e3779b97f4a7c15ULL+(h<<6)+(h>>2);}
 return size_t(h);
}};
using Layer=vector<unordered_set<V,Hash>>;
unsigned width(uint32_t z){return z?32-__builtin_clz(z):1;}
int B(int w){return w*(w+1)/2-1;}
void note(map<uint32_t,int>& targets,uint32_t v,int e,int E){
 if(e>E)return;
 auto it=targets.find(v);if(it==targets.end() || e<it->second)targets[v]=e;
}
uint64_t count(Layer const& a){uint64_t n=0;for(auto const& b:a)n+=b.size();return n;}
int main(int argc,char**argv){
 if(argc!=6)return 2;
 int E=atoi(argv[1]),W=atoi(argv[2]),seconds=atoi(argv[3]);
 uint64_t cap=strtoull(argv[4],nullptr,10);
 if(E<0||E>30||W<1||W>30)return 2;
 int fd=open(argv[5],O_RDONLY);if(fd<0){perror("lock open");return 2;}
 auto end=chrono::steady_clock::now()+chrono::seconds(seconds);
 Layer cur(E+1);cur[0].insert(V{1});map<uint32_t,int> targets{{1,0}};
 uint64_t visited=0,peak=0;bool capped=false;int completed=0;
 string reason;
 for(int L=1;L<=W;++L){
   while(flock(fd,LOCK_EX|LOCK_NB)){
    if(chrono::steady_clock::now()>=end){capped=true;reason="lock/deadline";break;}
    this_thread::sleep_for(chrono::milliseconds(50));
   }
   if(capped)break;
   auto start=chrono::steady_clock::now();Layer next(E+1);
   uint64_t here=0,ncur=count(cur),nnext=0;uint32_t threshold=uint32_t(1)<<L;
   for(int e=0;e<=E&&!capped;++e){
    for(V const& s:cur[e]){
     ++here;
     if((here&1023)==0&&chrono::steady_clock::now()>=end){capped=true;reason="deadline";break;}
     // Max-width additions. Two terms each below half threshold cannot cross.
     if(L<W){
      for(int i=int(s.size())-1;i>=0&&2ULL*s[i]>=threshold;--i)
       for(int j=i;j>=0&&uint64_t(s[i])+s[j]>=threshold;--j){
        uint32_t z=s[i]+s[j];V t=s;t.push_back(z);
        if(next[e].insert(move(t)).second){
         ++nnext;note(targets,z,e,E);
         if(nnext>cap){capped=true;reason="next-state cap";break;}
        }
       }
     }
     if(capped)break;
     // Low additions and differences. Filter by remaining excess, then by novelty.
     if(E-e<2)continue;
     uint32_t low=(uint32_t(1)<<min(L,E-e))-1;
     vector<uint32_t> zlist;zlist.reserve(32);
     for(size_t i=0;i<s.size()&&2ULL*s[i]<=low;++i)
      for(size_t j=i;j<s.size()&&uint64_t(s[i])+s[j]<=low;++j)zlist.push_back(s[i]+s[j]);
     for(size_t i=1;i<s.size();++i)
      for(int j=int(i)-1;j>=0&&s[i]-s[j]<=low;--j)zlist.push_back(s[i]-s[j]);
     sort(zlist.begin(),zlist.end());zlist.erase(unique(zlist.begin(),zlist.end()),zlist.end());
     for(uint32_t z:zlist){
      if(z<=1||binary_search(s.begin(),s.end(),z))continue;
      int l=width(z),ee=e+l;
      if(ee>E||l>L)abort();
      V t=s;t.insert(lower_bound(t.begin(),t.end(),z),z);
      if(cur[ee].insert(move(t)).second){
       ++ncur;note(targets,z,B(L)+ee-B(l),E);
       if(ncur>cap){capped=true;reason="current-state cap";break;}
      }
     }
     if(capped)break;
    }
   }
   auto ms=chrono::duration_cast<chrono::milliseconds>(chrono::steady_clock::now()-start).count();
   visited+=here;peak=max(peak,max(ncur,nnext));
   cout<<"LAYER "<<L<<" "<<(capped?"UNKNOWN":"COMPLETE")<<" states "<<ncur<<" next "<<nnext<<" visits "<<here<<" ms "<<ms<<" targets "<<targets.size()<<endl;
   if(!capped){completed=L;cur=move(next);}
   else {cur.clear();next.clear();}
   flock(fd,LOCK_UN);
   if(capped)break;
   this_thread::sleep_for(chrono::milliseconds(100));
 }
 close(fd);
 cout<<(capped?"UNKNOWN":"COMPLETE")<<" E "<<E<<" W "<<W<<" completed "<<completed<<" visited "<<visited<<" peak "<<peak<<" targets "<<targets.size()<<" reason "<<(capped?reason:"none")<<endl;
 // Even in incomplete run, stored targets are achieved upper bounds. Never compare absent target as exact failure unless completed.
 uint64_t even=0,bad=0;
 for(auto [z,e]:targets){
  cout<<"T "<<z<<" "<<e<<"\n";
  if(z%2==0){++even;auto it=targets.find(z/2);if(it==targets.end()||it->second>e){++bad;cout<<"CANDIDATE "<<z<<" "<<e<<" "<<(it==targets.end()?E+1:it->second)<<"\n";}}
 }
 cout<<"SUMMARY even "<<even<<" candidates "<<bad<<" status "<<(capped?"UPPER_ONLY":"EXACT_CLASS")<<endl;
}
