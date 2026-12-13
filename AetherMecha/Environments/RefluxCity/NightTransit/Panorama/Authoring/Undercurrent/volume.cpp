// Project a small set of lit air volumes through two film gates. Units are metres.
// Keep the pressure release, the electrical vault and the rail lights in world space.
#include <algorithm>
#include <cmath>
#include <cstdint>
using std::min;
using std::max;

static float hash(int x, int y, int z) {
    uint32_t u = uint32_t(x)*19349663u ^ uint32_t(y)*73856093u ^ uint32_t(z)*83492791u;
    u ^= u>>16; u *= 0x7feb352du; u ^= u>>15; u *= 0x846ca68bu; u ^= u>>16;
    return u*2.3283064e-10f;
}
static float fade(float x){return x*x*(3-2*x);}
static float mix(float x,float y,float t){return x+(y-x)*t;}
static float noise(float x,float y,float z){
    int i=floorf(x),j=floorf(y),k=floorf(z);
    x=fade(x-i); y=fade(y-j); z=fade(z-k);
    auto row=[&](int b,int c){return mix(hash(i,b,c),hash(i+1,b,c),x);};
    return mix(mix(row(j,k),row(j+1,k),y),mix(row(j,k+1),row(j+1,k+1),y),z);
}
static float sq(float x){return x*x;}
struct Light {
    float x,y,z,rx,ry,rz,lean,slope,r,g,b,air;
};
// Radiance at the centre, radius at 1/e, drift and fall. Air is the turbulent fraction.
static const Light bank[]={
    {197,-11,-39, 7,4,14,.26,-.48,   .003,.064,.091,1.0},
    {156,-12,-32, 8,9,16,-.44,-.36,   .003,.028,.081,.89},
    {158,-26,-96,15, 7,37,.26,.18,   .002,.036,.089,.81},
    {130,-36,-46,12, 9,19,-.24,.3,   .005,.038,.081,.97},
    {105, 13,-48,10, 9,24,.25,.1,   .004,.043,.068,.93},
    {147,  0,  8, 6, 6, 5,.16,.4,   .001,.022,.039,.75},
    {176, 17,  8,12,16,10,-.26,.34,   .002,.026,.041,.83},
    {189, -3,-21,22, 6, 7,-.38,.19,   .004,.045,.088,.93},
    {170,-17,-54,11, 5,19,-.14,.71,   .005,.039,.069,.98},
    {127,-22,-85,12, 7,19,-.36,.15,   .004,.019,.047,.83},
    {185,32,  8,22,13,18, .15,0,     .004,.059,.124,.27},
    {183,22, -2, 9, 5, 6, .65,.22,   .007,.115,.185,.84},
    {158, 8, 16, 7, 6, 5, .1,0,      .113,.003,.004,.42},
    {145, 6, 10, 9, 6, 8, .5,.1,     .004,.021,.039,.55},
    {193, 6, -9,14, 6, 5, .18,.1,    .006,.038,.086,.65},
    {168,-2,  1, 7, 4, 2, .12,.1,    .013,.037,.058,.25},
    {149, 0,-10,10, 6, 9,-.22,.11,   .002,.047,.062,.7},
    {144, -6,-35,10, 7,16, .39,0,    .002,.038,.133,.66},
    {193, -7,-41,15, 8,10, .24,.35,  .003,.067,.136,.88},
    {201,-17,-63, 9, 8,17,-.5,0,     .003,.022,.087,.58},
    {158,-10,-73,22,10,19,-.44,.24,  .005,.012,.066,.73},
    {160,-21,-76, 6, 4,15,-.38,0,    .009,.096,.225,.92},
    {151,-32,-97,14, 7,28, .41,.2,   .002,.050,.145,.76},
    {149,-31,-116,9, 9,23, .17,0,    .001,.079,.142,.7},
    {185,-28,-98,12, 6, 9,-.22,.41,  .076,.004,.003,.74},
    {190,-24,-142,17,13,31,-.1,.16,  .004,.046,.139,.79},
    {174,-36,-172,18,14,21,-.34,0,   .002,.076,.138,.58},
    {124,-47,-151,27,18,46,-.2,0,    .002,.009,.037,.48},
    {109,-18,-61,14,19,28,.12,0,     .002,.026,.088,.57},
    { 86, -9,-24,19,14,19,.38,-.18,  .003,.043,.078,.66},
    { 74,-50,-62,25,19,32,.2,0,      .003,.023,.059,.6},
    {225,  5,-56,20,15,29,0,.12,     .002,.014,.041,.56},
    {221,23, 13,21,16,11,.12,0,      .001,.027,.051,.5},
};
extern "C" void vapor(int w,int h,const float *cam,const float *depth,float *rgba){
    #pragma omp parallel for schedule(dynamic,4) num_threads(24)
    for (int j=0;j<h;++j)for(int i=0;i<w;++i){
        const int idx=j*w+i;
        float u=(i+.5f-w*.5f)/w,v=(h*.5f-j-.5f)/w;
        float dx=cam[3]+u*cam[6]+v*cam[9],dy=cam[4]+u*cam[7]+v*cam[10],dz=cam[5]+u*cam[8]+v*cam[11];
        float len=sqrtf(dx*dx+dy*dy+dz*dz);
        float far=min(320.f,depth[idx]*.01f);
        float r=0,g=0,b=0;
        for (float start=24.f;start<far;){
            float ds=min(1.6f+.006f*start,far-start),t=start+ds*.5f;
            start+=ds;
            float x=cam[0]+t*dx,y=cam[1]+t*dy,z=cam[2]+t*dz;
            float turb=-1.f;
            for(const auto &e:bank){
                float a=x-e.x, c=z-e.z;
                if(fabsf(c)>e.rz*3+e.rx || fabsf(a)>e.rx*3+e.rz*2) continue;
                float d=sq((a+e.lean*c)/e.rx)+sq((y-e.y)/e.ry)+sq((c+e.slope*a)/e.rz);
                if (d>6.8f) continue;
                if(turb<0.f){
                    float q=.114f*x+.034f*z,k=.097f*y-.021f*x,l=.151f*z-.072f*y;
                    float s=noise(q,k,l);
                    float f=.55f*s+.237f*noise(2.12f*q+s,2.13f*k,2.03f*l+1.7f*s)
                          + .126f*noise(4.4f*q,4.2f*k-s,4.4f*l+s)+.06f*noise(8.94f*q,8.9f*k,9.14f*l)
                          + .027f*noise(17.9f*q,18.3f*k,18.7f*l);
                    turb=4.3f*sq(max(0.f,min(1.f,(f-.345f)*2.52f)));
                }
                float f=expf(-d)*ds*len*.80f/(e.ry+e.rz)*mix(1.f,turb,e.air);
                r+=f*e.r;g+=f*e.g;b+=f*e.b;
            }
        }
        float tr=expf(-.0059f*max(0.f,far*len-61.f));
        rgba[4*idx]=r+.00045f*(1-tr);
        rgba[4*idx+1]=g+.0039f*(1-tr);
        rgba[4*idx+2]=b+.011f*(1-tr);
        rgba[4*idx+3]=tr;
    }
}
