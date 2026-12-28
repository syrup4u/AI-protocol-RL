// Enumerates every permutation-invariant 3-node layer 1 and checks which ones allow a valid layer 2 (all size-3 groups).
// Same fault model as simulator/generator.py with last_round_work=True:
//  R rounds, <=min(R-1,N-1) crashes, a crashing node reaches any subset, own msg never lost,
//  nodes crashing in the last round still decide.
// mode exch: L1 = rounds 1..R-1, round R = exchange of group views -> L2.   mode iso: L1 = R rounds, L2 on own views only.
#include <bits/stdc++.h>
using namespace std;
typedef array<uint32_t,8> Rows; int K=3; // per node: bit k = its value in its k-th group
struct St{Rows v; uint8_t alive; uint8_t forced; bool operator<(const St&o)const{return tie(alive,forced,v)<tie(o.alive,o.forced,o.v);} bool operator==(const St&o)const{return alive==o.alive&&forced==o.forced&&v==o.v;}};
struct H{size_t operator()(const St&s)const{uint64_t h=s.alive*131+s.forced;for(auto x:s.v)h=(h^x)*0x9E3779B97F4A7C15ULL,h^=h>>29;return h;}};
struct L1{ int first[6][5],firstlast[6][5],mid[6][5],last[6][5]; }; // [n1][nLost]
int N; vector<vector<int>> G; int pos[64][6]; map<vector<int>,int> gidx; vector<vector<pair<int,int>>> mine; // node -> (group,member)
void setup(int n){N=n;G.clear();gidx.clear();mine.assign(n,{});for(int m=0;m<(1<<n);m++)if(__builtin_popcount(m)==K){vector<int>v;for(int i=0;i<n;i++)if(m>>i&1)v.push_back(i);int g=G.size();gidx[v]=g;for(int i=0;i<K;i++){pos[g][i]=mine[v[i]].size();mine[v[i]].push_back({g,i});}G.push_back(v);}}
inline int val(const St&s,int g,int i){return (s.v[G[g][i]]>>pos[g][i])&1;}
uint32_t row(const St&s,int r,int S,int D,const int (*T)[5]){ // S crashing now, D subset of S delivered to r
  uint32_t out=0; for(size_t k=0;k<mine[r].size();k++){int g=mine[r][k].first;int n1=0,nl=0;for(int i=0;i<K;i++){int m=G[g][i];bool ok=(s.alive>>m&1)&&(m==r||!(S>>m&1)||(D>>m&1));if(!ok)nl++;else n1+=val(s,g,i);} if(T[n1][nl])out|=1u<<k;} return out;}
St canon(const St&s){ // cheap relabeling: order nodes by signature (sound, not complete)
  vector<pair<vector<int>,int>> sig(N);
  for(int n=0;n<N;n++){auto&x=sig[n].first;if(!(s.alive>>n&1)){x={9};}else{x={0,__builtin_popcount(s.v[n])};vector<int>t;for(auto&p:mine[n]){int c=0,d=0;for(int i=0;i<K;i++){int m=G[p.first][i];if(m==n)continue;if(!(s.alive>>m&1))d++;else c+=val(s,p.first,i);}t.push_back(((s.v[n]>>pos[p.first][p.second])&1)*64+c*8+d);}sort(t.begin(),t.end());x.insert(x.end(),t.begin(),t.end());}sig[n].second=n;}
  sort(sig.begin(),sig.end()); St o;o.v.fill(0);o.alive=0;o.forced=s.forced; // new index j <- old sig[j].second
  for(int j=0;j<N;j++)if(s.alive>>sig[j].second&1)o.alive|=1<<j;
  for(size_t g=0;g<G.size();g++){vector<int>old(K);for(int i=0;i<K;i++)old[i]=sig[G[g][i]].second;auto so=old;sort(so.begin(),so.end());int og=gidx[so];
    for(int i=0;i<K;i++){int oi=find(so.begin(),so.end(),old[i])-so.begin();if((s.alive>>old[i]&1)&&val(s,og,oi))o.v[G[g][i]]|=1u<<pos[g][i];}}
  return o;}
struct UF{map<vector<int>,int> id;vector<int>p;vector<int>lab;/*bit0 forced0, bit1 forced1*/int get(const vector<int>&k){auto it=id.find(k);if(it!=id.end())return it->second;int i=p.size();id[k]=i;p.push_back(i);lab.push_back(0);return i;}int f(int x){while(p[x]!=x)x=p[x]=p[p[x]];return x;}void u(int a,int b){a=f(a);b=f(b);if(a!=b){p[a]=b;lab[b]|=lab[a];}}int bad(){int c=0;for(size_t i=0;i<p.size();i++)if(f(i)==(int)i&&lab[i]==3)c++;return c;}};
const int NF=6; const char*FN[NF]={"views(N)","group4(N)","hier(N)","presence01L","presence01","groupPresence"};
void feats(const St&s,int r,int S,int D,vector<int>*o,bool iso,uint32_t isorow){
  if(iso){int M=mine[r].size(),c1=__builtin_popcount(isorow);o[0]=o[1]=o[2]={N,M-c1,c1};o[3]=o[4]=o[5]={c1<M,c1>0};return;}
  int c0=0,c1=0,cl=0;int g4[4]={0};int h[64]={0};
  for(size_t g=0;g<G.size();g++){int a=0,b=0;for(int i=0;i<K;i++){int m=G[g][i];bool ok=(s.alive>>m&1)&&(m==r||!(S>>m&1)||(D>>m&1));if(!ok)cl++;else if(val(s,g,i))b++,c1++;else a++,c0++;}g4[(a?1:0)+(b?2:0)]++;h[a*8+b]++;}
  o[0]={N,c0,c1};o[1]={N,g4[0],g4[1],g4[2],g4[3]};o[2]=vector<int>(h,h+64);o[2].push_back(N);o[3]={c0>0,c1>0,cl>0};o[4]={c0>0,c1>0};o[5]={g4[0]>0,g4[1]>0,g4[2]>0,g4[3]>0};}
struct Res{int bad[NF];long f0,f1;};
Res ev(const L1&T,int n,int R,int F,bool iso,bool ac){ UF uf[NF]; if(N!=n)setup(n);
    unordered_set<St,H> cur;
    for(int k=0;k<=n;k++){St s;s.v.fill(0);s.alive=(1<<n)-1;for(int i=0;i<k;i++)s.v[i]=(1u<<mine[i].size())-1;if(ac)s.forced=k<n?0:1;else s.forced=k==0?0:k==n?1:2;cur.insert(canon(s));}
    int L=iso?R:R-1; size_t expl=cur.size(); 
    for(int r=0;r<(iso?L-1:L);r++){const int(*t)[5]=r==0?(L==1?T.firstlast:T.first):(r==L-1?T.last:T.mid);unordered_set<St,H> nx;
      for(auto&s:cur){int al=s.alive,used=n-__builtin_popcount(al);for(int S=al;;S=(S-1)&al){int cs=__builtin_popcount(S);if(used+cs<=F){
          St z;z.v.fill(0);z.alive=al&~S;z.forced=(ac&&s.forced==1&&S)?2:s.forced;vector<int>rc;vector<vector<uint32_t>>opt;for(int i=0;i<n;i++)if(z.alive>>i&1){set<uint32_t>o;for(int D=S;;D=(D-1)&S){o.insert(row(s,i,S,D,t));if(!D)break;}rc.push_back(i);opt.emplace_back(o.begin(),o.end());}
          vector<size_t>ix(rc.size(),0);while(1){for(size_t j=0;j<rc.size();j++)z.v[rc[j]]=opt[j][ix[j]];nx.insert(canon(z));size_t j=0;while(j<rc.size()&&++ix[j]==opt[j].size())ix[j++]=0;if(j==rc.size())break;}}
          if(!S)break;}}
      cur.swap(nx);expl+=cur.size();}
    // last round
    set<pair<set<vector<int>>,int>> classes; set<vector<int>> inputs; long runs=0; long nconf=0,fail0=0,fail1=0,failm=0,failgm=0; double min0=1,min1=1;
    for(auto&s:cur){int al=s.alive,used=n-__builtin_popcount(al);for(int S=al;;S=(S-1)&al){int cs=__builtin_popcount(S);if(used+cs<=F){runs++;int forced=(ac&&s.forced==1&&S)?2:s.forced;set<vector<int>>ks[NF];
        int d0=0,d1=0,dm=0,dg=0;
        for(int i=0;i<n;i++)if(al>>i&1){int SS=S&~(1<<i);for(int D=SS;;D=(D-1)&SS){vector<int>o[NF];uint32_t rw=0;if(iso){const int(*t)[5]=L==1?T.firstlast:T.last;rw=row(s,i,S,D,t);}feats(s,i,S,D,o,iso,rw);for(int f=0;f<NF;f++)ks[f].insert(o[f]);
            int c0=o[0][1],c1=o[0][2];d0|=1<<(c0>0?0:1);d1|=1<<(c1>0?1:0);dm|=1<<(c1>c0);if(!iso)nconf+=o[1][4]>0;if(!iso)dg|=1<<(o[1][3]>o[1][2]);
            int M=iso?mine[0].size():K*G.size();if(c0)min0=min(min0,double(c0)/M);if(c1)min1=min(min1,double(c1)/M);if(!D)break;}}
        auto ok=[&](int d){return d!=3&&(forced==2||d==(1<<forced));};fail0+=!ok(d0);fail1+=!ok(d1);failm+=!ok(dm);failgm+=!iso&&!ok(dg);
        for(int f=0;f<NF;f++){int fst=-1;for(auto&k:ks[f]){int id=uf[f].get(k);if(fst<0)fst=id;else uf[f].u(fst,id);}if(forced<2)uf[f].lab[uf[f].f(fst)]|=1<<forced;}
        inputs.insert(ks[0].begin(),ks[0].end());classes.insert({ks[0],forced});}
        if(!S)break;}}
    Res q;q.f0=fail0;q.f1=fail1;for(int f=0;f<NF;f++)q.bad[f]=uf[f].bad();return q;}

void ft(int(*t)[5],int bits){int k=0;for(int nl=0;nl<3;nl++)for(int n1=0;n1<=3-nl;n1++)t[n1][nl]=bits>>(8-k++)&1;}
// fast standalone 3-node correctness: enumerate reachable value triples
int main(int c,char**a){ bool ac=string(a[1])=="ac";int Rl=atoi(a[2]);int sh=atoi(a[3]),ns=atoi(a[4]);
 long corr=0,ok1=0,ok2=0,okH=0,tot=0; 
 for(int f=sh;f<512;f+=ns)for(int m=0;m<(Rl==2?1:512);m++){
  for(int l=0;l<512;l++){ L1 T;memset(&T,0,sizeof T);ft(T.first,f);ft(T.mid,m);ft(T.last,l);ft(T.firstlast,l);
   // quick necessary filters: failure-free runs
   auto app=[&](const int(*t)[5],int n1,int nl){return t[n1][nl];};
   bool ok=true; for(int k=0;k<=3&&ok;k++){int v=app(T.first,k,0);if(Rl==3)v=app(T.mid,v*3,0);int d=app(T.last,v*3,0);int fo=ac?(k<3?0:1):(k==0?0:k==3?1:2);if(fo<2&&d!=fo)ok=false;}
   tot++; if(!ok)continue;
   N=0; Res r=ev(T,3,Rl,Rl-1,true,ac); if(r.f0)continue; corr++;
   Res x=ev(T,4,Rl+1,Rl,false,ac); bool b1=!x.bad[0],bh=!x.bad[2]; ok1+=b1;okH+=bh; bool b2=false;
   if(bh){Res y=ev(T,5,Rl+1,Rl,false,ac);b2=!y.bad[2];ok2+=b2;}
   if(bh&&Rl==3)printf("FOUND %d %d %d 5N=%d\n",f,m,l,b2);
  }}
 printf("SUM %ld %ld %ld %ld %ld\n",tot,corr,ok1,okH,ok2);}
