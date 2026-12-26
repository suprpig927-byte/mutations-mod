#include <math.h>
// parallelogram quad rasteriser: origin o, edges u,v in screen space (x,y,z); z larger = nearer
void quad(float*rgb,float*zb,float*em,int W,int H,const float*o,const float*u,const float*v,const unsigned char*tx,int tw,int th,const float*lt,float glow,int blend){
  float det=u[0]*v[1]-u[1]*v[0]; if(fabsf(det)<1e-6f)return;
  float xs[4]={o[0],o[0]+u[0],o[0]+v[0],o[0]+u[0]+v[0]},ys[4]={o[1],o[1]+u[1],o[1]+v[1],o[1]+u[1]+v[1]};
  float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(int i=0;i<4;i++){if(xs[i]<x0)x0=xs[i];if(xs[i]>x1)x1=xs[i];if(ys[i]<y0)y0=ys[i];if(ys[i]>y1)y1=ys[i];}
  int ix0=x0<0?0:(int)x0,ix1=x1>=W?W-1:(int)ceilf(x1),iy0=y0<0?0:(int)y0,iy1=y1>=H?H-1:(int)ceilf(y1);
  for(int y=iy0;y<=iy1;y++)for(int x=ix0;x<=ix1;x++){
    float px=x+.5f-o[0],py=y+.5f-o[1];
    float a=(px*v[1]-py*v[0])/det,b=(u[0]*py-u[1]*px)/det;
    if(a<-1e-4f||a>1.0001f||b<-1e-4f||b>1.0001f)continue;
    int s=(int)(a*tw),t=(int)(b*th);if(s<0)s=0;if(t<0)t=0;if(s>=tw)s=tw-1;if(t>=th)t=th-1;
    const unsigned char*p=tx+4*(t*tw+s);if(p[3]<8)continue;
    float z=o[2]+a*u[2]+b*v[2];int k=y*W+x;if(z<=zb[k])continue;
    // lt: light at 4 corners (AO)
    float L=(1-b)*((1-a)*lt[0]+a*lt[1])+b*((1-a)*lt[2]+a*lt[3]);
    float al=blend?p[3]/255.f:1;
    for(int c=0;c<3;c++){float col=p[c]/255.f;float lit=glow>0?col*(L*(1-glow)+glow*1.05f):col*L;
      rgb[3*k+c]=rgb[3*k+c]*(1-al)+lit*al; em[3*k+c]=em[3*k+c]*(1-al)+(glow>0?col*glow*al:0);}
    if(!blend)zb[k]=z;
  }
}
