// Enumerate all chains whose extra cost above current max-width triangular bound <= D.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
int D,H;uint64_t nodes=0;bool capped=false;
vector<int> seq{0,1};
unordered_map<int,int> best;
unordered_set<string> visited;
chrono::steady_clock::time_point until;
int bits(int v){int w=1;while(v>1){v>>=1;++w;}return w;}
int B(int w){return w*(w+1)/2-1;}
void dfs(int w,int d){
 if(capped)return;
 if((++nodes&4095)==0 && chrono::steady_clock::now()>=until){capped=true;return;}
 vector<int> ss=seq;sort(ss.begin(),ss.end());string key;key.push_back(char(d));
 for(int v:ss)for(int j=0;j<4;++j)key+=char((uint32_t(v)>>(8*j))&255);
 if(!visited.insert(key).second)return;
 // Only the newly made value needs recording: earlier values were reached at lower cost.
 int z=seq.back(),e=d+B(w)-B(bits(z));
 if(e<=D){auto it=best.find(z);if(it==best.end()||e<it->second)best[z]=e;}
 set<int> opts;
 for(int a:seq)for(int b:seq){
   if(a<=INT32_MAX-b)opts.insert(a+b);else {capped=true;return;}
   if(a>=b)opts.insert(a-b);
 }
 for(int x:opts){
   if(binary_search(ss.begin(),ss.end(),x))continue;
   int k=bits(x),nw=max(k,w);
   if(nw>H)continue;
   int nd=d+k-(B(nw)-B(w));
   if(nd>D)continue;
   seq.push_back(x);dfs(nw,nd);seq.pop_back();if(capped)return;
 }
}
int main(int argc,char**argv){
 D=atoi(argv[1]);H=atoi(argv[2]);until=chrono::steady_clock::now()+chrono::seconds(atoi(argv[3]));
 best[0]=best[1]=0;dfs(1,0);
 cout<<(capped?"UNKNOWN":"COMPLETE")<<" D "<<D<<" H "<<H<<" nodes "<<nodes<<" states "<<visited.size()<<" values "<<best.size()<<endl;
 if(capped)return 0;
 int failures=0;vector<pair<int,int>> out(best.begin(),best.end());sort(out.begin(),out.end());
 for(auto [v,d]:out){
   cout<<v<<" "<<d<<"\n";
   if(v>0&&v%2==0 && (!best.count(v/2)||best.at(v/2)>d)){++failures;cerr<<"FAIL "<<v<<" "<<d<<"\n";}
 }
 cerr<<"failures "<<failures<<"\n";
}
