// vizatues i thjeshtë me z-buffer: lexon trekëndësha (3x pos,nrm,uv + material) dhe tekstura RGB; shkruan PPM
#include <cstdio>
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
using namespace std; struct V{float p[3],n[3],t[2];}; struct Tx{int w,h;vector<uint8_t>d;};
struct M{int a,e,c,mask,dbl;float f[3],ef[3],ro;}; static void rd(void*p,size_t n,FILE*f){if(fread(p,1,n,f)!=n)exit(3);}
static void smp(const Tx&t,float u,float v,float lod,float*o){u-=floor(u);v-=floor(v);int s=max(1,(int)lod);float r[4]={0};int k=min(s,4);for(int i=0;i<k;i++)for(int j=0;j<k;j++){int x=(int)(u*t.w+(i-(k-1)/2.f)*s/k),y=(int)(v*t.h+(j-(k-1)/2.f)*s/k);x=((x%t.w)+t.w)%t.w;y=((y%t.h)+t.h)%t.h;const uint8_t*q=&t.d[4*(y*(size_t)t.w+x)];for(int c=0;c<4;c++)r[c]+=c<3?powf(q[c]/255.f,2.2f):q[c]/255.f;}for(int c=0;c<4;c++)o[c]=r[c]/(k*k);}
int main(int c,char**a){FILE*f=fopen(a[1],"rb");int nt,nx,nm;rd(&nt,4,f);rd(&nx,4,f);rd(&nm,4,f);float cam[16];rd(cam,64,f);int W,H;rd(&W,4,f);rd(&H,4,f);float L[8];rd(L,32,f);
vector<Tx>X(nx);for(auto&x:X){rd(&x.w,4,f);rd(&x.h,4,f);x.d.resize(4ull*x.w*x.h);rd(x.d.data(),x.d.size(),f);}vector<M>m(nm);rd(m.data(),nm*sizeof(M),f);vector<V>v(3ull*nt);rd(v.data(),v.size()*sizeof(V),f);vector<int>mi(nt);rd(mi.data(),4ull*nt,f);
vector<float>Z(W*H,1e9),I(3ull*W*H,.02f);float fo=cam[12];
for(int q=0;q<nt;q++){const M&mm=m[mi[q]];V*t=&v[3ull*q];float C[4][8];/*x y z(depth) + attribs*/ struct P{float x,y,z,n[3],u,v,w[3];};P s[3];for(int i=0;i<3;i++){float d[3]={t[i].p[0]-cam[0],t[i].p[1]-cam[1],t[i].p[2]-cam[2]};s[i].x=d[0]*cam[3]+d[1]*cam[4]+d[2]*cam[5];s[i].y=d[0]*cam[6]+d[1]*cam[7]+d[2]*cam[8];s[i].z=d[0]*cam[9]+d[1]*cam[10]+d[2]*cam[11];for(int k=0;k<3;k++)s[i].n[k]=t[i].n[k],s[i].w[k]=t[i].p[k];s[i].u=t[i].t[0];s[i].v=t[i].t[1];}(void)C;
 vector<P>g;const float N=.03f;for(int i=0;i<3;i++){P&A=s[i],&B=s[(i+1)%3];if(A.z>N)g.push_back(A);if((A.z>N)!=(B.z>N)){float k=(N-A.z)/(B.z-A.z);P R;float*r=(float*)&R,*x=(float*)&A,*y=(float*)&B;for(size_t j=0;j<sizeof(P)/4;j++)r[j]=x[j]+k*(y[j]-x[j]);g.push_back(R);}}
 for(size_t h=2;h<g.size();h++){P e[3]={g[0],g[h-1],g[h]};float sx[3],sy[3];for(int i=0;i<3;i++){sx[i]=W/2.f+fo*W/2*e[i].x/e[i].z;sy[i]=H/2.f-fo*W/2*e[i].y/e[i].z;}float ar=(sx[1]-sx[0])*(sy[2]-sy[0])-(sx[2]-sx[0])*(sy[1]-sy[0]);if(fabs(ar)<1e-6)continue;if(ar>0&&!mm.dbl)continue;
 float ua=0;if(mm.a>=0){float du=(e[1].u-e[0].u)*(e[2].v-e[0].v)-(e[2].u-e[0].u)*(e[1].v-e[0].v);ua=sqrt(fabs(du)*X[mm.a].w*(float)X[mm.a].h/fabs(ar));}
 int x0=max(0,(int)floor(min({sx[0],sx[1],sx[2]}))),x1=min(W-1,(int)ceil(max({sx[0],sx[1],sx[2]}))),y0=max(0,(int)floor(min({sy[0],sy[1],sy[2]}))),y1=min(H-1,(int)ceil(max({sy[0],sy[1],sy[2]})));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f,b1=((px-sx[0])*(sy[2]-sy[0])-(sx[2]-sx[0])*(py-sy[0]))/ar,b2=((sx[1]-sx[0])*(py-sy[0])-(px-sx[0])*(sy[1]-sy[0]))/ar,b0=1-b1-b2;if(b0<0||b1<0||b2<0)continue;float iz=b0/e[0].z+b1/e[1].z+b2/e[2].z,z=1/iz;float&zb=Z[y*W+x];if(z>=zb)continue;float w0=b0/e[0].z*z,w1=b1/e[1].z*z,w2=b2/e[2].z*z;
 float u=w0*e[0].u+w1*e[1].u+w2*e[2].u,vv=w0*e[0].v+w1*e[1].v+w2*e[2].v,al[4]={1,1,1,1},em[4]={1,1,1,1},co[4]={1,1,1,1};if(mm.a>=0)smp(X[mm.a],u,vv,ua,al);if(mm.mask&&al[3]<.5)continue;if(mm.e>=0)smp(X[mm.e],u,vv,ua,em);if(mm.c>=0)smp(X[mm.c],u,vv,ua,co);zb=z;
 float n[3],wp[3],l=0;for(int k=0;k<3;k++){n[k]=w0*e[0].n[k]+w1*e[1].n[k]+w2*e[2].n[k];wp[k]=w0*e[0].w[k]+w1*e[1].w[k]+w2*e[2].w[k];l+=n[k]*n[k];}l=1/sqrt(l+1e-9f);if(ar>0)l=-l;for(int k=0;k<3;k++)n[k]*=l;
 float ao=mm.c>=0?powf(co[0],1/2.2f):1,ro=mm.ro*(mm.c>=0?powf(co[1],1/2.2f):1);float d=max(0.f,n[0]*L[0]+n[1]*L[1]+n[2]*L[2]),amb=L[4]*(.65f+.35f*n[1])*ao;float vd[3],r=0;for(int k=0;k<3;k++){vd[k]=cam[k]-wp[k];r+=vd[k]*vd[k];}r=1/sqrt(r);float hh[3],hl=0;for(int k=0;k<3;k++){hh[k]=vd[k]*r+L[k];hl+=hh[k]*hh[k];}hl=1/sqrt(hl);float nh=max(0.f,(n[0]*hh[0]+n[1]*hh[1]+n[2]*hh[2])*hl),sp=max(8.f,2/max(.02f,ro*ro*ro*ro));float ks=.04f*(sp+8)/8*powf(nh,sp)*L[3];
 for(int k=0;k<3;k++)I[3*(y*W+x)+k]=al[k]*mm.f[k]*(amb+d*L[3])+ks+em[k]*mm.ef[k]*L[5];}}}
FILE*o=fopen(a[2],"wb");int w=W/2,h=H/2;fprintf(o,"P6\n%d %d\n255\n",w,h);for(int y=0;y<h;y++)for(int x=0;x<w;x++)for(int k=0;k<3;k++){float s=0;for(int i=0;i<4;i++){float q=I[3*((2*y+i/2)*W+2*x+i%2)+k];s+=q/(1+.25f*q);}s/=4;fputc((int)min(255.f,255*powf(max(0.f,s),1/2.2f)),o);}fclose(o);}
