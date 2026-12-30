// pjek <hyrje> <dalje>: AO dhe ndriçim i mbledhur me rreze për çdo teksel. Hyrja: int nS,nT,W,H,rreze; float dAO; skena nS*(9f pozicione + 1f rrezatim); objektivi nT*(9f poz + 9f normale + 6f uv)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
#include <cstring>
using namespace std; struct V{float x,y,z;}; static V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static V operator*(V a,float k){return{a.x*k,a.y*k,a.z*k};}
static float D(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static V X(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static V U(V a){float l=sqrtf(D(a,a));return l>0?a*(1/l):V{0,1,0};}
struct T{V a,e,f;float L;}; struct N{float lo[3],hi[3];int a,n;}; vector<T> S; vector<N> B; vector<V> C;
int ndert(int a,int n){ int i=B.size(); B.push_back({}); float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};
 for(int k=a;k<a+n;k++) for(int j=0;j<3;j++){ V p=j==0?S[k].a:j==1?S[k].a+S[k].e:S[k].a+S[k].f; float q[3]={p.x,p.y,p.z}; for(int c=0;c<3;c++){lo[c]=min(lo[c],q[c]);hi[c]=max(hi[c],q[c]);} }
 memcpy(B[i].lo,lo,12); memcpy(B[i].hi,hi,12); if(n<=4){B[i].a=a;B[i].n=n;return i;}
 int c=0; for(int k=1;k<3;k++) if(hi[k]-lo[k]>hi[c]-lo[c]) c=k; auto q=[&](const T&t){V m=t.a+(t.e+t.f)*(1/3.f); return c==0?m.x:c==1?m.y:m.z;};
 nth_element(S.begin()+a,S.begin()+a+n/2,S.begin()+a+n,[&](const T&x,const T&y){return q(x)<q(y);}); ndert(a,n/2); int r=ndert(a+n/2,n-n/2); B[i].a=r; B[i].n=0; return i; }
bool godit(V o,V d,float&t,float&L){ int st[64],s=0; st[s++]=0; bool h=false; float i[3]={1/d.x,1/d.y,1/d.z},O[3]={o.x,o.y,o.z};
 while(s){ int k=st[--s]; N&b=B[k]; float t0=0,t1=t; for(int c=0;c<3;c++){float x=(b.lo[c]-O[c])*i[c],y=(b.hi[c]-O[c])*i[c]; if(x>y)swap(x,y); t0=max(t0,x);t1=min(t1,y);} if(t0>t1) continue;
  if(!b.n){st[s++]=b.a;st[s++]=k+1;continue;} for(int j=b.a;j<b.a+b.n;j++){ T&q=S[j]; V p=X(d,q.f); float e=D(q.e,p); if(fabsf(e)<1e-12f)continue; float v=1/e; V w=o-q.a; float u=D(w,p)*v; if(u<0||u>1)continue; V r=X(w,q.e); float g=D(d,r)*v; if(g<0||u+g>1)continue; float h_=D(q.f,r)*v; if(h_>1e-4f&&h_<t){t=h_;L=q.L;h=true;} } } return h; }
int main(int c,char**v){ FILE*f=fopen(v[1],"rb"); int h[5]; float dm; if(fread(h,4,5,f)!=5||fread(&dm,4,1,f)!=1) return 1; int nS=h[0],nT=h[1],W=h[2],H=h[3],R=h[4]; vector<float> s(nS*10),t(nT*24); if(fread(s.data(),4,s.size(),f)!=s.size()||fread(t.data(),4,t.size(),f)!=t.size()) return 2; fclose(f);
 for(int i=0;i<nS;i++){float*q=&s[i*10]; V a{q[0],q[1],q[2]},b{q[3],q[4],q[5]},d{q[6],q[7],q[8]}; S.push_back({a,b-a,d-a,q[9]});} B.reserve(nS*2+2); ndert(0,nS);
 vector<int> id(W*H,-1); vector<float> o(W*H*2,-1.f);
 for(int i=0;i<nT;i++){float*q=&t[i*24]; float x[3],y[3]; for(int k=0;k<3;k++){x[k]=q[18+2*k]*W-.5f;y[k]=q[19+2*k]*H-.5f;} float A=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]); if(fabsf(A)<1e-9f)continue;
  for(int py=max(0,(int)floorf(min({y[0],y[1],y[2]})-1));py<=min(H-1,(int)ceilf(max({y[0],y[1],y[2]})+1));py++) for(int px=max(0,(int)floorf(min({x[0],x[1],x[2]})-1));px<=min(W-1,(int)ceilf(max({x[0],x[1],x[2]})+1));px++){ float a=((x[1]-px)*(y[2]-py)-(x[2]-px)*(y[1]-py))/A,b=((x[2]-px)*(y[0]-py)-(x[0]-px)*(y[2]-py))/A,g=1-a-b; if(a>-.02f&&b>-.02f&&g>-.02f) id[py*W+px]=i; } }
 #pragma omp parallel for schedule(dynamic,8) num_threads(8)
 for(int py=0;py<H;py++) for(int px=0;px<W;px++){ int i=id[py*W+px]; if(i<0)continue; float*q=&t[i*24]; float x[3],y[3]; for(int k=0;k<3;k++){x[k]=q[18+2*k]*W-.5f;y[k]=q[19+2*k]*H-.5f;} float A=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]); float w[3]; w[0]=((x[1]-px)*(y[2]-py)-(x[2]-px)*(y[1]-py))/A; w[1]=((x[2]-px)*(y[0]-py)-(x[0]-px)*(y[2]-py))/A; w[2]=1-w[0]-w[1];
  V p{0,0,0},n{0,0,0}; for(int k=0;k<3;k++){p=p+V{q[k*3],q[k*3+1],q[k*3+2]}*w[k]; n=n+V{q[9+k*3],q[10+k*3],q[11+k*3]}*w[k];} n=U(n); V a=U(X(fabsf(n.y)<.9f?V{0,1,0}:V{1,0,0},n)),b=X(n,a); p=p+n*.002f; uint32_t r=(px*73856093u)^(py*19349663u); float j=(r%1024)/1024.f, ao=0,ir=0;
  for(int k=0;k<R;k++){ float u=(k+.5f)/R,ph=6.2831853f*(k*.61803399f+j),sr=sqrtf(u),cz=sqrtf(1-u); V d=a*(sr*cosf(ph))+b*(sr*sinf(ph))+n*cz; float T_=50,L=.5f; if(godit(p,d,T_,L)) ao+=T_<dm?1-T_/dm:0; else L=.5f; ir+=L; } o[(py*W+px)*2]=1-ao/R; o[(py*W+px)*2+1]=ir/R; }
 f=fopen(v[2],"wb"); fwrite(o.data(),4,o.size(),f); fclose(f); }
