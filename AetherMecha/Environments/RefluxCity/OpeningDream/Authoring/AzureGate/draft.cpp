// Small, periodic displacements are projected back onto constant-length strand segments.
#include <Alembic/AbcGeom/All.h>
#include <Alembic/AbcCoreOgawa/All.h>
#include <cmath>
#include <vector>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
int main(int argc,char** argv){
    if(argc!=3)return 1;
    G::IArchive input(Alembic::AbcCoreOgawa::ReadArchive(),argv[1]);
    G::ICurves src(input.getTop(),"Fibers");
    auto sample=src.getSchema().getValue();
    auto p=sample.getPositions();auto counts=sample.getCurvesNumVertices();
    auto widths=src.getSchema().getWidthsParam().getExpandedValue().getVals();
    G::OArchive out(Alembic::AbcCoreOgawa::WriteArchive(),argv[2]);
    G::OCurves dst(out.getTop(),"Fibers",out.addTimeSampling(G::TimeSampling(1./12.,0.)));
    std::vector<V> posed(p->size());
    for(int f=0;f<49;++f){
        const float phase=f*(6.2831853f/48.f);
        size_t i=0;
        for(size_t c=0;c<counts->size();++c){
            int n=(*counts)[c];const V root=(*p)[i];
            posed[i]=root;
            float drift=root.x*.055f+root.y*.041f+.18f*std::sin(float(c));
            for(int j=1;j<n;++j){
                float w=float(j)/(n-1);V seg=(*p)[i+j]-(*p)[i+j-1];
                float v=w*w*(.045f*std::sin(phase+drift-w)+.017f*std::sin(phase*2+root.z*.12f-w*1.4f));
                V bent=seg+seg.length()*V(v,.25f*v,.33f*v);
                posed[i+j]=posed[i+j-1]+bent.normalized()*seg.length();
            }
            i+=n;
        }
        G::OCurvesSchema::Sample frame;frame.setPositions(G::P3fArraySample(posed));
        if(!f){frame.setCurvesNumVertices(*counts);frame.setType(G::kLinear);frame.setWrap(G::kNonPeriodic);frame.setWidths(G::OFloatGeomParam::Sample(*widths,G::kVertexScope));}
        dst.getSchema().set(frame);
    }
}
