// Wind and turn inertia for the forest close-up, in the groom's reference space (cm).
#include <Alembic/AbcCoreOgawa/All.h>
#include <Alembic/AbcGeom/All.h>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <vector>
namespace G=Alembic::AbcGeom;
struct Lock {size_t start;int count;float length,phase;};
int main(int argc,char** argv) {
    if(argc!=4)return 1;
    G::IArchive input(Alembic::AbcCoreOgawa::ReadArchive(),argv[1]);
    G::ICurves curves(input.getTop(),"Fibers");
    auto rest=curves.getSchema().getValue();auto counts=rest.getCurvesNumVertices();
    auto points=rest.getPositions();auto widths=curves.getSchema().getWidthsParam().getExpandedValue();
    std::ifstream turnFile(argv[2]);std::vector<float> yaw;float value;
    while(turnFile>>value)yaw.push_back(value);
    if(yaw.size()<97)return 2;
    auto angle=[&](float sample){
        sample=std::clamp(sample,0.f,float(yaw.size()-1));size_t i=size_t(sample);
        return yaw[i]+(yaw[std::min(i+1,yaw.size()-1)]-yaw[i])*(sample-i);
    };
    std::vector<Lock> locks;size_t offset=0;
    std::vector<float> lengths(points->size());
    for(size_t c=0;c<counts->size();++c) {
        int n=(*counts)[c];float length=0;
        for(int j=1;j<n;++j){size_t i=offset+j;lengths[i]=((*points)[i]-(*points)[i-1]).length();length+=lengths[i];}
        const auto root=(*points)[offset];
        locks.push_back({offset,n,length,.26f*std::sin(root.x*.14f)+.14f*std::sin(root.y*.24f)});
        offset+=n;
    }
    G::OArchive output(Alembic::AbcCoreOgawa::WriteArchive(),argv[3]);
    G::OCurves groom(output.getTop(),"Fibers",output.addTimeSampling(G::TimeSampling(1./24.,0.)));
    std::vector<G::V3f> posed(offset),previous(offset),priorVelocity(locks.size());
    double maxRoot=0,maxTip=0,maxAccel=0,maxStretch=0;
    for(int frame=0;frame<=104;++frame) {
        const float t=frame/24.f;
        for(size_t k=0;k<locks.size();++k) {
            const auto& l=locks[k];const auto root=(*points)[l.start];
            float longness=std::clamp((l.length-12.f)/43.f,0.f,1.f);
            float bow=.028f+.205f*longness;
            posed[l.start]=root;
            for(int j=1;j<l.count;++j) {
                size_t i=l.start+j;auto v=(*points)[i]-(*points)[i-1];
                float free=std::clamp((float(j)/(l.count-1)-.16f)/.84f,0.f,1.f);
                float blend=free*free*(3.f-2.f*free);
                float delay=(.12f+.31f*longness)*blend;
                float phase=(t-delay)*1.30f+l.phase;
                float gust=.69f*std::sin(phase+.52f)+.20f*std::sin(1.58f*phase-.27f)+.11f*std::cos(.63f*phase);
                // Rotate successive rest tangents, which preserves length even at
                // a folded tip. The face-framing roots stay pinned.
                float lag=.24f*std::tanh((angle(frame-delay*24.f)-angle(frame))*3.0f)*blend*longness;
                float pitch=-bow*(.32f+gust)*blend;
                float roll=-bow*(.11f+.25f*std::sin(phase-.29f))*blend;
                G::V3f tilted(std::cos(pitch)*v.x+std::sin(pitch)*v.z,v.y,
                              -std::sin(pitch)*v.x+std::cos(pitch)*v.z);
                G::V3f lifted(tilted.x,std::cos(roll)*tilted.y-std::sin(roll)*tilted.z,
                              std::sin(roll)*tilted.y+std::cos(roll)*tilted.z);
                G::V3f tangent(std::cos(lag)*lifted.x-std::sin(lag)*lifted.y,
                               std::sin(lag)*lifted.x+std::cos(lag)*lifted.y,lifted.z);
                posed[i]=posed[i-1]+tangent;
                maxStretch=std::max(maxStretch,double(std::abs((posed[i]-posed[i-1]).length()-lengths[i])));
            }
            size_t tip=l.start+l.count-1;auto vel=posed[tip]-previous[tip];
            if(frame>1)maxAccel=std::max(maxAccel,double((vel-priorVelocity[k]).length()));
            maxRoot=std::max(maxRoot,double((root-posed[l.start]).length()));
            maxTip=std::max(maxTip,double((posed[tip]-(*points)[tip]).length()));
            priorVelocity[k]=vel;
        }
        previous=posed;G::OCurvesSchema::Sample sample;sample.setPositions(G::P3fArraySample(posed));
        if(!frame){sample.setCurvesNumVertices(*counts);sample.setType(G::kLinear);sample.setWrap(G::kNonPeriodic);
            sample.setWidths(G::OFloatGeomParam::Sample(*widths.getVals(),G::kVertexScope));}
        groom.getSchema().set(sample);
    }
    std::cout<<locks.size()<<" strands; tip excursion cm "<<maxTip<<"; peak tip acceleration cm/frame^2 "<<maxAccel
        <<"; root drift cm "<<maxRoot<<"; segment length error cm "<<maxStretch<<"\n";
    return maxRoot==0 && maxStretch<.001 && maxAccel<.15 ? 0:3;
}
