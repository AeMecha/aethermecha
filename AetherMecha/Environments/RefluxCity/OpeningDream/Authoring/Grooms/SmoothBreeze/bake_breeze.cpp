// Keep the approved curves. A periodic displacement bends the free ends in head space.
#include <Alembic/AbcGeom/All.h>
#include <Alembic/AbcCoreOgawa/All.h>
#include <algorithm>
#include <cmath>
#include <iostream>
#include <vector>
namespace G=Alembic::AbcGeom;
int main(int argc, char** argv) {
    if(argc!=3) return 1;
    G::IArchive input(Alembic::AbcCoreOgawa::ReadArchive(),argv[1]);
    G::ICurves source(input.getTop(),"Fibers");
    auto rest=source.getSchema().getValue();
    auto counts=rest.getCurvesNumVertices();
    auto xyz=rest.getPositions();
    auto widths=source.getSchema().getWidthsParam().getExpandedValue();
    G::OArchive output(Alembic::AbcCoreOgawa::WriteArchive(),argv[2]);
    constexpr double period=12.0, pi=3.141592653589793;
    constexpr unsigned samples=72;
    auto clock=output.addTimeSampling(G::TimeSampling(period/samples,0.0));
    G::OCurves fiber(output.getTop(),"Fibers",clock);
    std::vector<G::V3f> p(xyz->size());
    std::vector<float> weight(p.size()),phase(p.size()),detail(p.size());
    size_t offset=0;
    for(size_t c=0;c<counts->size();++c) {
        const int n=(*counts)[c]; const auto tip=(*xyz)[offset+n-1];
        const bool undercoat=c<13944; // 168 crown bundles x 83 fibers in feather_jay.py
        const float az=std::atan2(tip.x,tip.y);
        const float activation=undercoat?.25f:1.f;
        for(int i=0;i<n;++i) {
            float t=float(i)/(n-1);
            // First fifth stays pinned. Tips in neighboring locks follow with a slight lag.
            float free=std::clamp((t-.20f)/.80f,0.f,1.f);
            weight[offset+i]=activation*free*free*(.84f+.14f*std::cos(az-.4f));
            phase[offset+i]=.66f*std::sin(az)+.14f*std::cos(2*az)-.22f*free;
            detail[offset+i]=.54f*std::cos(az-.7f)-.22f*free;
        }
        offset+=n;
    }
    if(offset!=p.size()) return 2;
    double largest=0.;
    for(unsigned frame=0;frame<=samples;++frame) {
        double t=(frame%samples)*2.0*pi/samples;
        for(size_t i=0;i<p.size();++i) {
            float a=t+phase[i], b=2*t+detail[i];
            G::V3f d(.38f*std::sin(a)+.055f*std::sin(b),
                     .082f*std::sin(a-.52f)+.024f*std::sin(b-.48f),
                     .12f*std::sin(a-.78f)+.034f*std::sin(b-.90f));
            d*=weight[i]; p[i]=(*xyz)[i]+d;
            largest=std::max(largest,double(d.length()));
        }
        G::OCurvesSchema::Sample sample;
        sample.setPositions(G::P3fArraySample(p));
        if(frame==0) {
            sample.setCurvesNumVertices(*counts);sample.setType(G::kLinear);sample.setWrap(G::kNonPeriodic);
            sample.setWidths(G::OFloatGeomParam::Sample(*widths.getVals(),G::kVertexScope));
        }
        fiber.getSchema().set(sample);
    }
    std::cout<<counts->size()<<" strands, "<<samples<<" + closing pose, maximum excursion "<<largest<<" cm\n";
}
