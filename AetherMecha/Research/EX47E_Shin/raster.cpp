// Pixel-centred triangle rasterizer for a Blender UV atlas. Return face and barycentric weights.
#include <algorithm>
#include <cmath>
extern "C" long raster(int size,int count,const float* uv,int* face,float* bary) {
    long overlaps=0;
    for(int t=0;t<count;++t) {
        float x[3],y[3];
        for(int j=0;j<3;++j) {x[j]=uv[6*t+2*j]*size-.5f;y[j]=(1-uv[6*t+2*j+1])*size-.5f;}
        float ax=x[1]-x[0],ay=y[1]-y[0],bx=x[2]-x[0],by=y[2]-y[0],det=ax*by-ay*bx;
        if(std::abs(det)<1e-8f) continue;
        for(int row=std::max(0,(int)std::ceil(std::min({y[0],y[1],y[2]})));row<=std::min(size-1,(int)std::floor(std::max({y[0],y[1],y[2]})));++row) {
            for(int col=std::max(0,(int)std::ceil(std::min({x[0],x[1],x[2]})));col<=std::min(size-1,(int)std::floor(std::max({x[0],x[1],x[2]})));++col) {
                float dx=col-x[0],dy=row-y[0],u=(dx*by-dy*bx)/det,v=(ax*dy-ay*dx)/det;
                if(u<0 || v<0 || u+v>1) continue;
                int p=row*size+col;
                if(face[p]>=0 && std::min({u,v,1-u-v})>.001f) ++overlaps;
                face[p]=t;bary[2*p]=u;bary[2*p+1]=v;
            }
        }
    }
    return overlaps;
}
