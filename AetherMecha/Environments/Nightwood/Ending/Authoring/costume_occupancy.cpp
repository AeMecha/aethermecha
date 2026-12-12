#include <cmath>
#include <algorithm>
#include <vector>
#include <array>
constexpr int X=117,Y=133,Z=113;
using vec=std::array<float,3>;
using tri=std::array<int,3>;
extern "C" void raster(const vec *p,const tri *tris,const unsigned char *groups,int num,unsigned char *volume){
 std::vector<float> near(3*X*Z,1e5f),far(3*X*Z,-1e5f);
 for(int n=0;n<num;++n){
  const vec &a=p[tris[n][0]],&b=p[tris[n][1]],&c=p[tris[n][2]];
  float bx=b[0]-a[0],bz=b[2]-a[2],cx=c[0]-a[0],cz=c[2]-a[2],den=bx*cz-bz*cx;
  if(fabs(den)<1.e-6f)continue;
  int x0=std::max(0,int(ceil(std::min({a[0],b[0],c[0]})+58))),x1=std::min(X-1,int(floor(std::max({a[0],b[0],c[0]})+58)));
  int z0=std::max(0,int(ceil(std::min({a[2],b[2],c[2]})-52))),z1=std::min(Z-1,int(floor(std::max({a[2],b[2],c[2]})-52)));
  for(int z=z0;z<=z1;++z)for(int x=x0;x<=x1;++x){float dx=x-58-a[0],dz=z+52-a[2];float u=(dx*cz-dz*cx)/den,v=(bx*dz-bz*dx)/den;
  if(u<-.0001f||v<-.0001f||u+v>1.0001f)continue;
  float y=a[1]+u*(b[1]-a[1])+v*(c[1]-a[1]);int k=(groups[n]*Z+z)*X+x;
  near[k]=std::min(near[k],y);far[k]=std::max(far[k],y);}
 }
 for(int g=0;g<3;++g)for(int z=0;z<Z;++z)for(int x=0;x<X;++x){int k=(g*Z+z)*X+x;int lo=std::max(0,int(ceil(near[k]+77-.35f))),hi=std::min(Y-1,int(floor(far[k]+77+.35f)));
 for(int y=lo;y<=hi;++y) volume[(z*Y+y)*X+x]=1;}
}
