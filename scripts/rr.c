#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct{int w,h,n;const uint8_t*lv[14];float amb,dif;int blend,at;}Tex;
static Tex tx[4096];static int A2C=0,BIAS=0;__declspec(dllexport) void bias(int v){BIAS=v;}__declspec(dllexport) void a2c(int v){A2C=v;}
__declspec(dllexport) void settex(int i,int l,int w,int h,int n,const uint8_t*p,float a,float d,int bl,int at){if(l==0){tx[i].w=w;tx[i].h=h;tx[i].n=n;tx[i].amb=a;tx[i].dif=d;tx[i].blend=bl;tx[i].at=at;}tx[i].lv[l]=p;}
static inline void samp(const Tex*t,float u,float v,int l,float*o){int w=t->w>>l,h=t->h>>l;if(w<1)w=1;if(h<1)h=1;u-=floorf(u);v-=floorf(v);float x=u*w-.5f,y=v*h-.5f;int x0=(int)floorf(x),y0=(int)floorf(y);float fx=x-x0,fy=y-y0;int xa=(x0+w)%w,xb=(x0+1)%w,ya=(y0+h)%h,yb=(y0+1)%h;const uint8_t*p=t->lv[l];for(int c=0;c<4;c++)o[c]=((1-fy)*((1-fx)*p[(ya*w+xa)*4+c]+fx*p[(ya*w+xb)*4+c])+fy*((1-fx)*p[(yb*w+xa)*4+c]+fx*p[(yb*w+xb)*4+c]))/255.f;}
/* eye, basis rows r,u,f ; F focal px ; sun dir L (towards sun) */
__declspec(dllexport) void render(int nm,const float**VV,const uint16_t**II,const int*nt,const int*mt,const int*cast,const float*eye,const float*B,float F,const float*L,int W,int H,float*img,float*Z,int SM,float SR,float*sm,float fogd,int cull){
 float sx[3],sy[3];{float a[3]={0,1,0};sx[0]=a[1]*L[2]-a[2]*L[1];sx[1]=a[2]*L[0]-a[0]*L[2];sx[2]=a[0]*L[1]-a[1]*L[0];float n=sqrtf(sx[0]*sx[0]+sx[1]*sx[1]+sx[2]*sx[2]);for(int i=0;i<3;i++)sx[i]/=n;sy[0]=L[1]*sx[2]-L[2]*sx[1];sy[1]=L[2]*sx[0]-L[0]*sx[2];sy[2]=L[0]*sx[1]-L[1]*sx[0];}
 float c0[3];for(int i=0;i<3;i++)c0[i]=eye[i]+B[6+i]*SR*.6f;
 for(int i=0;i<SM*SM;i++)sm[i]=-1e9f;
 #pragma omp parallel for schedule(dynamic,1)
 for(int band=0;band<24;band++){int by0=SM*band/24,by1=SM*(band+1)/24;
 for(int m=0;m<nm;m++){if(!cast[m])continue;const Tex*t=&tx[mt[m]];const float*V=VV[m];const uint16_t*I=II[m];int l=t->n>3?2:0;
  for(int q=0;q<nt[m];q++){float X[3],Y[3],D[3],U[3],Q[3];for(int k=0;k<3;k++){const float*p=V+11*I[q*3+k];float d[3]={p[0]-c0[0],p[1]-c0[1],p[2]-c0[2]};X[k]=((d[0]*sx[0]+d[1]*sx[1]+d[2]*sx[2])/SR*.5f+.5f)*SM;Y[k]=((d[0]*sy[0]+d[1]*sy[1]+d[2]*sy[2])/SR*.5f+.5f)*SM;D[k]=d[0]*L[0]+d[1]*L[1]+d[2]*L[2];U[k]=p[6];Q[k]=p[7];}
   float a=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);if(fabsf(a)<1e-6f)continue;
   int x0=(int)floorf(fminf(X[0],fminf(X[1],X[2]))),x1=(int)ceilf(fmaxf(X[0],fmaxf(X[1],X[2]))),y0=(int)floorf(fminf(Y[0],fminf(Y[1],Y[2]))),y1=(int)ceilf(fmaxf(Y[0],fmaxf(Y[1],Y[2])));if(x0<0)x0=0;if(x1>SM-1)x1=SM-1;if(y0<by0)y0=by0;if(y1>by1-1)y1=by1-1;
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;float b=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))/a,c=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))/a;if(b<0||c<0||b+c>1)continue;float g=1-b-c,d=g*D[0]+b*D[1]+c*D[2];if(d<=sm[y*SM+x])continue;if(t->at){float o[4];samp(t,g*U[0]+b*U[1]+c*U[2],g*Q[0]+b*Q[1]+c*Q[2],l,o);if(o[3]<.35f)continue;}sm[y*SM+x]=d;}}}}
 for(int pass=0;pass<2;pass++){
 #pragma omp parallel for schedule(dynamic,1)
 for(int band=0;band<48;band++){int by0=H*band/48,by1=H*(band+1)/48;
 for(int m=0;m<nm;m++){const Tex*t=&tx[mt[m]];if((t->blend!=0)!=pass)continue;const float*V=VV[m];const uint16_t*I=II[m];
  for(int q=0;q<nt[m];q++){float P[3][11],C[3][3];int behind=0;for(int k=0;k<3;k++){const float*p=V+11*I[q*3+k];memcpy(P[k],p,44);float d[3]={p[0]-eye[0],p[1]-eye[1],p[2]-eye[2]};for(int j=0;j<3;j++)C[k][j]=d[0]*B[j*3]+d[1]*B[j*3+1]+d[2]*B[j*3+2];if(C[k][2]<.15f)behind++;}
   if(behind==3)continue;
   float S[4][11],T[4][3];int ns=0;const float zn=.15f;
   for(int k=0;k<3;k++){int k2=(k+1)%3;int a=C[k][2]>=zn,b=C[k2][2]>=zn;if(a){memcpy(S[ns],P[k],44);memcpy(T[ns],C[k],12);ns++;}if(a!=b){float f=(zn-C[k][2])/(C[k2][2]-C[k][2]);for(int j=0;j<11;j++)S[ns][j]=P[k][j]+f*(P[k2][j]-P[k][j]);for(int j=0;j<3;j++)T[ns][j]=C[k][j]+f*(C[k2][j]-C[k][j]);ns++;}}
   for(int s=1;s+1<ns;s++){int id[3]={0,s,s+1};float X[3],Y[3],w[3];for(int k=0;k<3;k++){w[k]=1/T[id[k]][2];X[k]=W*.5f+F*T[id[k]][0]*w[k];Y[k]=H*.5f-F*T[id[k]][1]*w[k];}
    float a=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);if(fabsf(a)<1e-7f)continue;if(cull&&a>0)continue;
    float fx0=fminf(X[0],fminf(X[1],X[2])),fx1=fmaxf(X[0],fmaxf(X[1],X[2])),fy0=fminf(Y[0],fminf(Y[1],Y[2])),fy1=fmaxf(Y[0],fmaxf(Y[1],Y[2]));if(fx1<0||fy1<by0||fx0>W||fy0>by1)continue;int x0=fx0<0?0:(int)fx0,x1=fx1>W-1?W-1:(int)fx1,y0=fy0<by0?by0:(int)fy0,y1=fy1>by1-1?by1-1:(int)fy1;
    const float*A=S[id[0]],*Bv=S[id[1]],*Cv=S[id[2]];
    float gu1=((Bv[6]*w[1]-A[6]*w[0])*(Y[2]-Y[0])-(Cv[6]*w[2]-A[6]*w[0])*(Y[1]-Y[0]))/a,gu2=((Cv[6]*w[2]-A[6]*w[0])*(X[1]-X[0])-(Bv[6]*w[1]-A[6]*w[0])*(X[2]-X[0]))/a,gv1=((Bv[7]*w[1]-A[7]*w[0])*(Y[2]-Y[0])-(Cv[7]*w[2]-A[7]*w[0])*(Y[1]-Y[0]))/a,gv2=((Cv[7]*w[2]-A[7]*w[0])*(X[1]-X[0])-(Bv[7]*w[1]-A[7]*w[0])*(X[2]-X[0]))/a,gw1=((w[1]-w[0])*(Y[2]-Y[0])-(w[2]-w[0])*(Y[1]-Y[0]))/a,gw2=((w[2]-w[0])*(X[1]-X[0])-(w[1]-w[0])*(X[2]-X[0]))/a;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;float b=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))/a,c=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))/a;if(b<0||c<0||b+c>1)continue;float g=1-b-c,iz=g*w[0]+b*w[1]+c*w[2],d=1/iz;int o=y*W+x;if(pass?(d>Z[o]+0.0005f*d):(d>=Z[o]))continue;
     float r0=g*w[0]*d,r1=b*w[1]*d,r2=c*w[2]*d,u=r0*A[6]+r1*Bv[6]+r2*Cv[6],v=r0*A[7]+r1*Bv[7]+r2*Cv[7];
     float ux=(gu1-u*gw1)*d*t->w,uy=(gu2-u*gw2)*d*t->w,vx=(gv1-v*gw1)*d*t->h,vy=(gv2-v*gw2)*d*t->h;float e1=ux*ux+vx*vx,e2=uy*uy+vy*vy;float mn=e1<e2?e1:e2,mx=e1<e2?e2:e1;float e=sqrtf(mn>mx/16?mn*3:mx/8);int l=e<=1?0:(int)(.5f+.5f*log2f(e)*1.f+.0f);if(e>1)l=(int)(.5f*log2f(e)+.5f);if(t->at)l+=BIAS;if(l>=t->n)l=t->n-1;if(l<0)l=0;
     float k4[4];samp(t,u,v,l,k4);if(t->at&&k4[3]<(A2C?(((x&1)+2*(y&1))*.25f+.125f):.33f))continue;
     float N[3],wp[3];for(int j=0;j<3;j++){N[j]=r0*A[3+j]+r1*Bv[3+j]+r2*Cv[3+j];wp[j]=r0*A[j]+r1*Bv[j]+r2*Cv[j];}float nl=sqrtf(N[0]*N[0]+N[1]*N[1]+N[2]*N[2])+1e-9f,nd=(N[0]*L[0]+N[1]*L[1]+N[2]*L[2])/nl;if(nd<0)nd=0;
     float sh=1;{float D3[3]={wp[0]+N[0]/nl*.08f-c0[0],wp[1]+N[1]/nl*.08f-c0[1],wp[2]+N[2]/nl*.08f-c0[2]};float X2=((D3[0]*sx[0]+D3[1]*sx[1]+D3[2]*sx[2])/SR*.5f+.5f)*SM,Y2=((D3[0]*sy[0]+D3[1]*sy[1]+D3[2]*sy[2])/SR*.5f+.5f)*SM,Dd=D3[0]*L[0]+D3[1]*L[1]+D3[2]*L[2];int xi=(int)X2,yi=(int)Y2;if(xi>1&&yi>1&&xi<SM-2&&yi<SM-2){int cnt=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)cnt+=sm[(yi+j)*SM+xi+i]>Dd+.35f;sh=1-cnt/9.f;}}
     float hem=.82f+.18f*N[1]/nl,lit=t->amb*2.5f*hem+t->dif*3.2f*nd*sh-(1-sh)*t->amb*.75f;float fg=1-expf(-d/fogd);static const float sky[3]={.66f,.75f,.86f};float col[3];for(int j=0;j<3;j++)col[j]=k4[j]*lit*(1-fg)+sky[j]*fg;
     if(pass){for(int j=0;j<3;j++)img[o*3+j]=img[o*3+j]*(1-k4[3])+col[j]*k4[3];}else{Z[o]=d;for(int j=0;j<3;j++)img[o*3+j]=col[j];}}}}}}}
}
