// top.c : highest (lowest) surface of many triangles under many points.  gcc -O2 -shared -o circle/top.dll circle/top.c   Used by feel.py
#include <stdlib.h>
#include <math.h>
// T: nt x 9 (x y z per corner), Q: nq x 2 (x z), lim: highest allowed y, out: y, id: triangle or -1
__declspec(dllexport) long long top(long long nt,const double*T,long long nq,const double*Q,const double*lim,double cell,double*out,int*id){
  double x0=1e18,z0=1e18,x1=-1e18,z1=-1e18; for(long long i=0;i<nq;i++){double x=Q[2*i],z=Q[2*i+1]; if(x<x0)x0=x; if(x>x1)x1=x; if(z<z0)z0=z; if(z>z1)z1=z; out[i]=-1e9; id[i]=-1;}
  long long nx=(long long)((x1-x0)/cell)+1,nz=(long long)((z1-z0)/cell)+1; long long*h=calloc(nx*nz+1,8); if(!h) return -1; int*o=malloc(nq*4); long long*c=malloc(nq*8);
  for(long long i=0;i<nq;i++){ c[i]=(long long)((Q[2*i]-x0)/cell)*nz+(long long)((Q[2*i+1]-z0)/cell); h[c[i]+1]++; }
  for(long long i=0;i<nx*nz;i++) h[i+1]+=h[i];
  for(long long i=nq-1;i>=0;i--) { long long k=--h[c[i]+1]; o[k]=(int)i; }   // after this h[c+1] is the start of c
  for(long long t=0;t<nt;t++){ const double*p=T+9*t; double ax=p[0],ay=p[1],az=p[2],bx=p[3],by=p[4],bz=p[5],cx=p[6],cy=p[7],cz=p[8];
    double lx=fmin(ax,fmin(bx,cx)),hx=fmax(ax,fmax(bx,cx)),lz=fmin(az,fmin(bz,cz)),hz=fmax(az,fmax(bz,cz)); if(hx<x0||lx>x1||hz<z0||lz>z1) continue;
    double e=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz); if(fabs(e)<1e-10) continue;
    long long i0=lx<x0?0:(long long)((lx-x0)/cell),i1=(long long)((hx-x0)/cell),k0=lz<z0?0:(long long)((lz-z0)/cell),k1=(long long)((hz-z0)/cell); if(i1>=nx)i1=nx-1; if(k1>=nz)k1=nz-1;
    for(long long i=i0;i<=i1;i++) for(long long k=k0;k<=k1;k++){ long long g=i*nz+k; long long a=h[g+1],b=(g+2<=nx*nz)?h[g+2]:nq;
      for(long long j=a;j<b;j++){ int q=o[j]; double x=Q[2*q],z=Q[2*q+1],u=((bz-cz)*(x-cx)+(cx-bx)*(z-cz))/e,v=((cz-az)*(x-cx)+(ax-cx)*(z-cz))/e; if(u<-1e-6||v<-1e-6||u+v>1+1e-6) continue; double y=u*ay+v*by+(1-u-v)*cy; if(y>out[q]&&y<=lim[q]){out[q]=y;id[q]=(int)t;} } } }
  free(h);free(o);free(c); return 0; }
