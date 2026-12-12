#include <Alembic/AbcGeom/All.h>
#include <Alembic/AbcCoreOgawa/All.h>
#include <fstream>
#include <cmath>
#include <vector>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
int main(int argc,char**argv){
    if(argc!=4)return 1;
    std::ifstream input(argv[1],std::ios::binary);
    int dims[2];input.read((char*)dims,sizeof(dims));
    int n=dims[0],k=dims[1];
    if(n<100||k!=17)return 2;
    std::vector<int> counts(n,k);
    std::vector<V> base(n*k),out(n*k);
    std::vector<float> width(n*k);
    input.read((char*)base.data(),sizeof(V)*n*k);
    if(!input.read((char*)width.data(),sizeof(float)*n*k))return 3;
    G::OArchive rest(Alembic::AbcCoreOgawa::WriteArchive(),argv[2]);
    G::OCurves shape(rest.getTop(),"Fibers");
    auto sample=G::OCurvesSchema::Sample(G::P3fArraySample(base),G::Int32ArraySample(counts),G::kLinear,G::kNonPeriodic);
    sample.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(width),G::kVertexScope));shape.getSchema().set(sample);
    G::OArchive cache(Alembic::AbcCoreOgawa::WriteArchive(),argv[3]);
    G::OCurves curves(cache.getTop(),"Fibers",cache.addTimeSampling(G::TimeSampling(1./24,0)));
    for(int f=0;f<=120;++f){
        float t=6.2831853f*(f%120)/120.f;
        for(int i=0;i<n;++i){
            int start=i*k;V p=base[start],last=p;out[start]=p;
            float phase=.14f*p.x+.08f*p.y+.04f*(p.z-167),individual=.09f*std::sin(i*2.37f);
            for(int j=1;j<k;++j){
                float u=float(j)/(k-1);V original=base[start+j]-base[start+j-1];
                V tangent=original.normalized();
                V air(.11f*std::sin(t+phase-u*1.1f)+.049f*std::sin(2*t-.8f*u+individual),
                    .038f*std::sin(2*t+phase-u),.095f*std::sin(t-.8f*u+.8f*phase)+.039f*std::sin(3*t+phase-u));
                last+=(tangent+air*u).normalized()*original.length();out[start+j]=last;
            }
        }
        sample.setPositions(G::P3fArraySample(out));curves.getSchema().set(sample);
    }
}
