// Grid router with rip-up. Reads a text job on stdin, writes tracks and vias. Units mm.
#include <cstdio>
#include <cmath>
#include <vector>
#include <queue>
#include <algorithm>
#include <deque>
#include <cstring>
using namespace std;
struct Pad{int net;int mask;double x,y,hw,hh;int round;int th;};
struct Seg{int net,l;double x1,y1,x2,y2,w;};
struct Via{int net;double x,y;};
struct Conn{int net;int a,b;int plane;int tries=0;vector<Seg>s;vector<Via>v;bool done=false;};
double G=.1,CL,VR,W,H;int NX,NY,NL,plane;vector<Pad>P;vector<double>width;vector<int>only;vector<Conn>C;
vector<unsigned char>hard,vhard;vector<int>soft,vsoft;vector<float>hist;vector<float>D;vector<int>from;
inline int id(int l,int x,int y){return(l*NY+y)*NX+x;}
double rd(const Pad&p,double x,double y){if(p.round)return hypot(x-p.x,y-p.y)-p.hw;double dx=max(0.,fabs(x-p.x)-p.hw),dy=max(0.,fabs(y-p.y)-p.hh);return hypot(dx,dy);}
double sd(const Seg&s,double x,double y){double dx=s.x2-s.x1,dy=s.y2-s.y1,L=dx*dx+dy*dy,t=L?((x-s.x1)*dx+(y-s.y1)*dy)/L:0;t=max(0.,min(1.,t));return hypot(x-s.x1-t*dx,y-s.y1-t*dy)-s.w/2;}
template<class F>void paint(double x0,double y0,double x1,double y1,F f){for(int j=max(0,(int)floor(y0/G));j<=min(NY-1,(int)ceil(y1/G));j++)for(int i=max(0,(int)floor(x0/G));i<=min(NX-1,(int)ceil(x1/G));i++)f(i,j,i*G,j*G);}
void maps(int net){ // what a track or via of this net must avoid
  double hw=width[net]/2;fill(hard.begin(),hard.end(),0);fill(vhard.begin(),vhard.end(),0);fill(soft.begin(),soft.end(),-1);fill(vsoft.begin(),vsoft.end(),-1);
  double e=.3;for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){double x=i*G,y=j*G,d=min(min(x,W-x),min(y,H-y));if(d<e+hw)for(int l=0;l<NL;l++)hard[id(l,i,j)]=1;if(d<e+VR)vhard[j*NX+i]=1;}
  for(auto&p:P){double r=max(p.hw,p.hh)+hw+VR+CL+.3;bool own=p.net==net;paint(p.x-r,p.y-r,p.x+r,p.y+r,[&](int i,int j,double x,double y){double d=rd(p,x,y);
      if(!own&&d<hw+CL-1e-6)for(int l=0;l<NL;l++)if(p.mask>>l&1)hard[id(l,i,j)]=1;
      if(d<VR+(own?(p.th?.1:.08):CL)-1e-6)vhard[j*NX+i]=1;});}
  for(int c=0;c<(int)C.size();c++){Conn&q=C[c];if(!q.done)continue;
    for(auto&s:q.s)if(q.net!=net){double r=s.w/2+hw+VR+CL+.1;paint(min(s.x1,s.x2)-r,min(s.y1,s.y2)-r,max(s.x1,s.x2)+r,max(s.y1,s.y2)+r,[&](int i,int j,double x,double y){double d=sd(s,x,y);if(d<hw+CL-1e-6)soft[id(s.l,i,j)]=c;if(d<VR+CL-1e-6)vsoft[j*NX+i]=c;});}
    for(auto&v:q.v){double r=2*VR+hw+CL+.2;paint(v.x-r,v.y-r,v.x+r,v.y+r,[&](int i,int j,double x,double y){double d=hypot(x-v.x,y-v.y);if(q.net!=net){if(d<VR+hw+CL-1e-6)for(int l=0;l<NL;l++)soft[id(l,i,j)]=c;if(d<2*VR+CL-1e-6)vsoft[j*NX+i]=c;}else if(d>1e-6&&d<.62)vhard[j*NX+i]=1;});}}
}
vector<vector<int>>ripped;
bool route(int c,float pen){Conn&q=C[c];int net=q.net;maps(net);fill(D.begin(),D.end(),1e9f);
  vector<unsigned char>tgt(D.size(),0);double tx0=1e9,ty0=1e9,tx1=-1e9,ty1=-1e9;auto tg=[&](int l,double x,double y){int i=lround(x/G),j=lround(y/G);tgt[id(l,i,j)]=1;tx0=min(tx0,x);ty0=min(ty0,y);tx1=max(tx1,x);ty1=max(ty1,y);};
  typedef pair<float,int>N;priority_queue<N,vector<N>,greater<N>>Q;
  // components already joined to end a, and to end b
  auto comp=[&](int pad,auto add){vector<int>ps={pad};vector<char>sp(P.size(),0),sc(C.size(),0);sp[pad]=1;for(size_t k=0;k<ps.size();k++){int p=ps[k];for(int l=0;l<NL;l++)if(P[p].mask>>l&1)add(l,P[p].x,P[p].y);
      for(int d=0;d<(int)C.size();d++){Conn&o=C[d];if(!o.done||o.plane||d==c||sc[d]||(o.a!=p&&o.b!=p))continue;sc[d]=1;for(auto&s:o.s){int n=max(1,(int)lround(max(fabs(s.x2-s.x1),fabs(s.y2-s.y1))/G));for(int t=0;t<=n;t++)add(s.l,s.x1+(s.x2-s.x1)*t/n,s.y1+(s.y2-s.y1)*t/n);}for(int o2:{o.a,o.b})if(!sp[o2]){sp[o2]=1;ps.push_back(o2);}}}};
  if(q.plane){for(int d=0;d<(int)C.size();d++)if(C[d].done&&C[d].plane&&C[d].net==net)for(auto&v:C[d].v)for(int l=0;l<NL;l++)tgt[id(l,lround(v.x/G),lround(v.y/G))]=1;}
  else comp(q.b,tg);
  auto h=[&](int i,int j)->float{if(q.plane)return 0;double x=i*G,y=j*G,dx=max(0.,max(tx0-x,x-tx1)),dy=max(0.,max(ty0-y,y-ty1));return(max(dx,dy)+.414*min(dx,dy))/G;};
  auto src=[&](int l,double x,double y){int k=id(l,lround(x/G),lround(y/G));if(D[k]>0){D[k]=0;from[k]=-1;Q.push({h(lround(x/G),lround(y/G)),k});}};
  if(q.plane){for(int l=0;l<NL;l++)if(P[q.a].mask>>l&1)src(l,P[q.a].x,P[q.a].y);}else comp(q.a,src);
  int goal=-1;bool gv=false;
  static const int dx[]={1,-1,0,0,1,1,-1,-1},dy[]={0,0,1,-1,1,-1,1,-1};
  while(!Q.empty()){auto[f,k]=Q.top();Q.pop();int l=k/(NX*NY),r=k%(NX*NY),i=r%NX,j=r/NX;if(f>D[k]+h(i,j)+1e-3)continue;
    if(tgt[k]){goal=k;break;}
    if(q.plane&&!vhard[r]&&vsoft[r]<0&&D[k]>0){goal=k;gv=true;break;}
    for(int d=0;d<8;d++){int a=i+dx[d],b=j+dy[d];if(a<0||b<0||a>=NX||b>=NY)continue;int m=id(l,a,b);if(hard[m]&&!tgt[m])continue;
      if(hard[m])continue;float w=(d<4?1:1.4142f)*(1+hist[m]+(soft[m]>=0?pen:0));if(l==1&&NL==3)w*=.98f;if(D[k]+w<D[m]-1e-4){D[m]=D[k]+w;from[m]=k;Q.push({D[m]+h(a,b),m});}}
    if(!only[net]&&!vhard[r])for(int m2=0;m2<NL;m2++)if(m2!=l){int m=id(m2,i,j);if(hard[m])continue;float w=25+(vsoft[r]>=0?pen*8:0)+hist[m]*4;if(D[k]+w<D[m]-1e-4){D[m]=D[k]+w;from[m]=k;Q.push({D[m]+h(i,j),m});}}
  }
  if(goal<0)return false;
  q.s.clear();q.v.clear();vector<int>path;for(int k=goal;k>=0;k=from[k])path.push_back(k);
  auto X=[&](int k){return(k%(NX*NY)%NX)*G;};auto Y=[&](int k){return(k%(NX*NY)/NX)*G;};
  auto cut=[&](int c2){if(c2<0||!C[c2].done)return;for(int d=0;d<(int)C.size();d++){Conn&o=C[d];if(o.net==C[c2].net&&o.done&&(d==c2||!o.plane||o.v.empty()||0)){o.done=false;}}C[c2].done=false;for(auto&o:C)if(!o.done){o.s.clear();o.v.clear();}};
  if(gv)q.v.push_back({net,X(goal),Y(goal)});
  vector<int>rip;for(size_t k=0;k<path.size();k++){int p=path[k],r=p%(NX*NY);if(soft[p]>=0){rip.push_back(soft[p]);hist[p]+=1.5;}if(k+1<path.size()&&path[k+1]/(NX*NY)!=p/(NX*NY)){q.v.push_back({net,X(p),Y(p)});if(vsoft[r]>=0){rip.push_back(vsoft[r]);}}}
  size_t a=0;while(a+1<path.size()){int la=path[a]/(NX*NY);if(path[a+1]/(NX*NY)!=la){a++;continue;}size_t b=a+1;int ddx=lround((X(path[b])-X(path[a]))/G),ddy=lround((Y(path[b])-Y(path[a]))/G);
    while(b+1<path.size()&&path[b+1]/(NX*NY)==la&&lround((X(path[b+1])-X(path[b]))/G)==ddx&&lround((Y(path[b+1])-Y(path[b]))/G)==ddy)b++;
    q.s.push_back({net,la,X(path[a]),Y(path[a]),X(path[b]),Y(path[b]),width[net]});a=b;}
  // exact list of everything the new copper is too close to
  q.done=true;for(int d=0;d<(int)C.size();d++){Conn&o=C[d];if(!o.done||o.net==net)continue;bool bad=false;
    auto ss=[&](const Seg&s,const Seg&t){double n=max(1.,ceil(hypot(s.x2-s.x1,s.y2-s.y1)/.05));for(int k=0;k<=n;k++)if(sd(t,s.x1+(s.x2-s.x1)*k/n,s.y1+(s.y2-s.y1)*k/n)<s.w/2+CL-.012)return true;return false;};
    for(auto&s:q.s){for(auto&t:o.s)if(s.l==t.l&&ss(s,t))bad=true;for(auto&v:o.v)if(sd(s,v.x,v.y)<VR+CL-.012)bad=true;}
    for(auto&v:q.v){for(auto&t:o.s)if(sd(t,v.x,v.y)<VR+CL-.012)bad=true;for(auto&u:o.v)if(hypot(u.x-v.x,u.y-v.y)<2*VR+CL-.012)bad=true;}
    if(bad)cut(d);}
  return true;}
int main(){int np,nn;if(scanf("%lf%lf%d%lf%lf%d%d",&W,&H,&NL,&CL,&VR,&nn,&np)!=7)return 1;NX=lround(W/G)+1;NY=lround(H/G)+1;width.resize(nn);only.resize(nn);vector<int>pl(nn);for(int i=0;i<nn;i++)scanf("%lf%d%d",&width[i],&only[i],&pl[i]);
  P.resize(np);for(auto&p:P)scanf("%d%d%lf%lf%lf%lf%d%d",&p.net,&p.mask,&p.x,&p.y,&p.hw,&p.hh,&p.round,&p.th);
  size_t n=(size_t)NX*NY*NL;hard.resize(n);soft.resize(n);hist.assign(n,0);D.resize(n);from.resize(n);vhard.resize(NX*NY);vsoft.resize(NX*NY);
  for(int e=0;e<nn;e++){vector<int>m;for(int i=0;i<np;i++)if(P[i].net==e)m.push_back(i);if(pl[e]){for(int i:m)if(!P[i].th)C.push_back({e,i,i,1});continue;}if(m.size()<2)continue;
    vector<char>in(m.size(),0);in[0]=1;for(size_t k=1;k<m.size();k++){double bd=1e9;int ba=0,bb=0;for(size_t i=0;i<m.size();i++)if(in[i])for(size_t j=0;j<m.size();j++)if(!in[j]){double d=hypot(P[m[i]].x-P[m[j]].x,P[m[i]].y-P[m[j]].y);if(d<bd){bd=d;ba=i;bb=j;}}in[bb]=1;C.push_back({e,m[ba],m[bb],0});}}
  auto len=[&](const Conn&c){return c.plane?(-1.):hypot(P[c.a].x-P[c.b].x,P[c.a].y-P[c.b].y);};
  int it=0,cap=C.size()*40;for(;it<cap;it++){int best=-1;for(int c=0;c<(int)C.size();c++)if(!C[c].done&&(best<0||C[c].tries<C[best].tries||(C[c].tries==C[best].tries&&len(C[c])<len(C[best]))))best=c;if(best<0)break;
    C[best].tries++;if(!route(best,4+2.f*C[best].tries)){fprintf(stderr,"stuck net %d pads %d %d\n",C[best].net,C[best].a,C[best].b);if(C[best].tries>30)break;}}
  int left=0;for(auto&c:C)left+=!c.done;fprintf(stderr,"connections %zu, steps %d, unrouted %d\n",C.size(),it,left);
  for(auto&c:C){for(auto&s:c.s)printf("S %d %d %.3f %.3f %.3f %.3f %.3f\n",s.net,s.l,s.x1,s.y1,s.x2,s.y2,s.w);for(auto&v:c.v)printf("V %d %.3f %.3f\n",v.net,v.x,v.y);}
  return left!=0;}
