// Carry one continuous gust through the rendered fibers. Rotating each segment
// before integration keeps both its arc length and the root attachment intact.
#include <Alembic/AbcCoreOgawa/All.h>
#include <Alembic/AbcGeom/All.h>
#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
#include <cmath>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
constexpr int groups=7, stations=25, frames=141;
struct Quaternion { V v; float w; V rotate(const V& p) const {
    auto u=v.cross(p);return p+2.f*(w*u+v.cross(u)); } };
struct Node { V segment; float distance, fraction,field, pin; };
float smooth(float v){v=std::clamp(v,0.f,1.f);return v*v*(3-2*v);}
int main(int argc,char** argv){
    if(argc!=5)return 1;
    G::IArchive input(Alembic::AbcCoreOgawa::ReadArchive(),argv[1]);
    G::ICurves curves(input.getTop(),"Fibers");
    auto rest=curves.getSchema().getValue();auto counts=rest.getCurvesNumVertices();
    auto positions=rest.getPositions();auto widths=curves.getSchema().getWidthsParam().getExpandedValue();
    std::vector<unsigned char> ids(counts->size());std::ifstream labels(argv[2],std::ios::binary);
    labels.read((char*)ids.data(),ids.size());if(!labels)return 2;
    std::vector<Quaternion> field(frames*groups*stations);
    static_assert(sizeof(Quaternion)==4*sizeof(float));
    std::ifstream rotations(argv[3],std::ios::binary);rotations.read((char*)field.data(),field.size()*sizeof(Quaternion));
    if(!rotations)return 3;
    G::OArchive output(Alembic::AbcCoreOgawa::WriteArchive(),argv[4]);
    G::OCurves groom(output.getTop(),"Fibers",output.addTimeSampling(G::TimeSampling(1./24.,0.)));
    const auto size=positions->size(),nc=counts->size();
    std::vector<Node> nodes(size);std::vector<size_t> offsets(nc);std::vector<float> phases(nc),length(nc);
    size_t offset=0;
    for(size_t c=0;c<nc;++c){
        offsets[c]=offset;int n=(*counts)[c];V ref=(*positions)[offset+n/3];
        phases[c]=.31f*std::sin(.13f*ref.x+.077f*ref.y)+.19f*std::sin(.27f*ref.y);
        for(int j=1;j<n;++j){
            auto& p=nodes[offset+j];p.segment=(*positions)[offset+j]-(*positions)[offset+j-1];
            length[c]+=p.segment.length();p.distance=length[c];
        }
        for(int j=1;j<n;++j){
            auto& p=nodes[offset+j];p.fraction=p.distance/length[c];
            bool main=ids[c]<5;
            p.field=24.f*(main ? std::clamp((151.f-(*positions)[offset+j].z)/62.f,0.f,1.f) : p.fraction);
            p.pin=main?smooth((158.f-(*positions)[offset+j].z)/12.f):smooth((p.fraction-.06f)/.24f);
        }
        offset+=n;
    }
    std::vector<V> posed(size),last(nc),lastVelocity(nc),minimum(nc),maximum(nc);
    float maxLengthError=0,acceleration=0,step=0;
    for(int frame=0;frame<frames;++frame){
        float t=(frame-32)/24.f;
        for(size_t c=0;c<nc;++c){
            const int g=ids[c],n=(*counts)[c];const size_t first=offsets[c];
            posed[first]=(*positions)[first];
            for(int j=1;j<n;++j){
                size_t i=first+j;auto& p=nodes[i];float u=p.fraction;
                if(g==7){posed[i]=(*positions)[i];continue;} // Cap stays seated against the scalp.
                const auto* row=&field[(frame*groups+g)*stations];
                int a=std::min(stations-2,int(p.field));float f=p.field-a;
                auto v=row[a].rotate(p.segment)*(1-f)+row[a+1].rotate(p.segment)*f;
                v=p.segment*(1-p.pin)+v*p.pin;
                // The stylized flyaways were originally sculpted almost straight
                // sideways. Let their tips hang, lift and trail on the moving air.
                float lag=2.17f*t-3.25f*u+phases[c];
                float flutter=g==5 ? ( .49f+.24f*std::sin(lag+.24f)+.13f*std::sin(1.63f*lag+phases[c]))*smooth((u-.13f)/.77f)
                                   : .10f*std::sin(lag+phases[c])*smooth((u-.20f)/.8f);
                float cs=std::cos(flutter),sn=std::sin(flutter);
                V twisted(cs*v.x+sn*v.z,v.y,-sn*v.x+cs*v.z);
                auto rotated=twisted.normalized()*p.segment.length();
                posed[i]=posed[i-1]+rotated;
                maxLengthError=std::max(maxLengthError,std::abs((posed[i]-posed[i-1]).length()-p.segment.length()));
            }
            V tip=posed[first+n-1],velocity=tip-last[c];
            if(frame>=32 && frame<128){
                if(frame==32){minimum[c]=maximum[c]=tip;}
                for(int k=0;k<3;++k){minimum[c][k]=std::min(minimum[c][k],tip[k]);maximum[c][k]=std::max(maximum[c][k],tip[k]);}
                acceleration=std::max(acceleration,(velocity-lastVelocity[c]).length());step=std::max(step,velocity.length());
            }
            last[c]=tip;lastVelocity[c]=velocity;
        }
        G::OCurvesSchema::Sample sample;sample.setPositions(G::P3fArraySample(posed));
        if(!frame){sample.setCurvesNumVertices(*counts);sample.setType(G::kLinear);sample.setWrap(G::kNonPeriodic);
            sample.setWidths(G::OFloatGeomParam::Sample(*widths.getVals(),G::kVertexScope));}
        groom.getSchema().set(sample);
    }
    std::vector<float> ranges;
    for(size_t c=0;c<nc;++c)if(length[c]>38 && ids[c]!=7)ranges.push_back((maximum[c]-minimum[c]).length());
    std::sort(ranges.begin(),ranges.end());
    std::cout<<nc<<" strands; long-lock tip span p25/median/p75 (cm): ";
    for(float p:{.25f,.5f,.75f})std::cout<<ranges[size_t((ranges.size()-1)*p)]<<" ";
    std::cout<<"; maximum speed cm/frame "<<step<<"; maximum acceleration cm/frame^2 "<<acceleration<<"; max length error cm "<<maxLengthError<<"\n";
    return maxLengthError<.001 && acceleration<1 && ranges[ranges.size()/2]>6?0:4;
}
