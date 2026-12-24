// Exact finite decision, standard C++; no heuristic exclusion.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
int bits(uint64_t n){int k=1;while(n>1){n>>=1;++k;}return k;}
int mode, target; // -1,0,1,2: width+k; 3: max operand; 4: no subtraction, width
vector<int> seq;vector<array<int,4>> path;
unordered_map<string,int> failed;
uint64_t nodes;bool capped;
chrono::steady_clock::time_point until;
int charge(int x,int y,int z){return mode==3?bits(max(x,y)):bits(z)+(mode==4?0:mode);}
int mincost(int z){return mode==3?max(1,bits(z)-1):bits(z)+(mode==4?0:mode);}
int lower(int m){
 if(m>=target)return mincost(target);
 int z=target,q=0,s=0;
 while(z>m){s+=mincost(z);z=(z+1)/2;++q;}
 return s;
}
int upper(int n){
 if(n<=1)return 0;
 int a=n/2,z=a+a,c=upper(a)+charge(a,a,z);
 if(n%2)c+=charge(z,1,n);
 return c;
}
bool dfs(int budget){
 if((++nodes&1023)==0 && chrono::steady_clock::now()>=until){capped=true;return false;}
 int m=*max_element(seq.begin(),seq.end());
 if(lower(m)>budget)return false;
 vector<int> ss=seq;sort(ss.begin(),ss.end());
 string key;for(int v:ss)for(int k=0;k<4;k++)key+=char((uint32_t(v)>>(8*k))&255);
 auto mi=failed.find(key);if(mi!=failed.end() && mi->second>=budget)return false;
 unordered_map<int,array<int,4>> opts;
 for(int a:seq)for(int b:seq)for(int op=0;op<(mode==4?1:2);op++){
   if(op && a<b)continue;
   if(!op && a>INT32_MAX-b) {capped=true;return false;}
   int z=op?a-b:a+b;
   if(binary_search(ss.begin(),ss.end(),z))continue;
   int c=charge(a,b,z);
   if(c>budget)continue;
   if(z==target){path.push_back({a,b,op,c});return true;}
   if(c+lower(max(m,z))>budget)continue;
   auto it=opts.find(z);
   if(it==opts.end() || c<it->second[3])opts[z]={a,b,op,c};
 }
 vector<pair<int,array<int,4>>> v(opts.begin(),opts.end());
 sort(v.begin(),v.end(),[](auto a,auto b){auto ka=make_pair(abs((long long)target-a.first),a.first),kb=make_pair(abs((long long)target-b.first),b.first);return ka<kb;});
 for(auto e:v){
   seq.push_back(e.first);path.push_back(e.second);
   if(dfs(budget-e.second[3]))return true;
   seq.pop_back();path.pop_back();
   if(capped)return false;
 }
 failed[key]=max(failed[key],budget);return false;
}
int main(int argc,char**argv){
 if(argc!=5)return 2;
 mode=atoi(argv[1]);int begin=atoi(argv[2]),end=atoi(argv[3]),secs=atoi(argv[4]);
 until=chrono::steady_clock::now()+chrono::milliseconds(secs);
 for(target=begin;target<=end;target++){
   if(target<=1){cout<<mode<<" "<<target<<" EXACT 0 0"<<endl;continue;}
   int lo=lower(1),hi=upper(target);uint64_t all=0;
   for(int b=lo;b<=hi;b++){
     if(chrono::steady_clock::now()>=until){cout<<mode<<" "<<target<<" UNKNOWN "<<b<<" "<<hi<<" "<<all<<endl;return 0;}
     seq={0,1};path.clear();failed.clear();nodes=0;capped=false;
     bool ok=dfs(b);all+=nodes;
     if(capped){cout<<mode<<" "<<target<<" UNKNOWN "<<b<<" "<<hi<<" "<<all<<endl;return 0;}
     if(ok){cout<<mode<<" "<<target<<" EXACT "<<b<<" "<<all;for(auto a:path)cout<<" "<<a[0]<<(a[2]?'-':'+')<<a[1]<<":"<<a[3];cout<<endl;break;}
     if(b==hi)abort();
   }
 }
}
