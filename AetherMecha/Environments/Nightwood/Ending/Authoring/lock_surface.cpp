// Front depth of the dressed torso and the near sleeves in groom attachment space.
#include <algorithm>
#include <array>
#include <cmath>
using P=std::array<float,3>;
extern "C" void surface(const P *v,const std::array<int,3> *tri,const unsigned char *groups,int count,float *out){
    constexpr int W=109,H=95; // half-centimeter grid over the two temple locks
    std::fill(out,out+W*H,-60.f);
    for(int i=0;i<count;i++){
        P a=v[tri[i][0]],b=v[tri[i][1]],c=v[tri[i][2]];
        if(groups[i] && std::min({a[1],b[1],c[1]})>17.f)continue;
        float dx=b[0]-a[0],dz=b[2]-a[2],ex=c[0]-a[0],ez=c[2]-a[2],det=dx*ez-dz*ex;
        if(std::abs(det)<1e-6f)continue;
        int x0=std::max(0,(int)std::ceil((std::min({a[0],b[0],c[0]})+27)*2)),x1=std::min(W-1,(int)std::floor((std::max({a[0],b[0],c[0]})+27)*2));
        int z0=std::max(0,(int)std::ceil((std::min({a[2],b[2],c[2]})-85)*1.5)),z1=std::min(H-1,(int)std::floor((std::max({a[2],b[2],c[2]})-85)*1.5));
        for(int k=z0;k<=z1;k++)for(int j=x0;j<=x1;j++){
            float x=j*.5f-27-a[0],z=k/1.5f+85-a[2];
            float s=(x*ez-z*ex)/det,t=(dx*z-dz*x)/det;
            if(s<0||t<0||s+t>1)continue;
            float y=a[1]+s*(b[1]-a[1])+t*(c[1]-a[1]);float &value=out[k*W+j];
            if(!groups[i] || y<19.f)value=std::max(value,y);
        }
    }
}
