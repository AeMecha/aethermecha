// Carry one continuous gust through the rendered fibers. Rotating each segment
// before integration keeps both its arc length and the root attachment intact.
#include <Alembic/AbcCoreOgawa/All.h>
#include <Alembic/AbcGeom/All.h>
#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
#include <random>
#include <cmath>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
constexpr int groups=7, stations=25, frames=141;
struct Quaternion { V v; float w; V rotate(const V& p) const {
    auto u=v.cross(p);return p+2.f*(w*u+v.cross(u)); } };
struct Fiber {
    float phase, phase2, rate, flexibility, spread, side, patch;
};
V rotateXZ(const V& v,float a,float b){
    float ca=std::cos(a),sa=std::sin(a),cb=std::cos(b),sb=std::sin(b);
    float x=ca*v.x+sa*v.z;
    return V(cb*x-sb*v.y,sb*x+cb*v.y,-sa*v.x+ca*v.z);
}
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
    std::vector<Fiber> fibers(nc);
    std::mt19937 gen(ids[0]==8?7521:1451);
    std::uniform_real_distribution<float> unit(0,1);
    size_t offset=0;
    for(size_t c=0;c<nc;++c){
        offsets[c]=offset;int n=(*counts)[c];V ref=(*positions)[offset+n/3];
        float weight=unit(gen);
        fibers[c]={6.283f*unit(gen),6.283f*unit(gen),1.4f+1.7f*unit(gen),
            .026f+.037f*unit(gen)+(weight>.86f?.12f:0.f),
            (unit(gen)-.5f)*(.08f+(weight>.86f?.20f:0.f)),ref.x<0?-1.f:1.f,
            .28f*std::sin(.41f*ref.x)+.21f*std::sin(.34f*ref.y)};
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
    std::vector<float> finalSpeeds, neighbourSpeeds;
    float maxLengthError=0,acceleration=0,step=0;
    for(int frame=0;frame<frames;++frame){
        float t=(frame-32)/24.f;
        for(size_t c=0;c<nc;++c){
            const int g=ids[c],n=(*counts)[c];const size_t first=offsets[c];
            posed[first]=(*positions)[first];
            for(int j=1;j<n;++j){
                size_t i=first+j;auto& p=nodes[i];float u=p.fraction;
                auto& h=fibers[c];
                const int family=g<7?g:(g==9?(h.side>0?1:2):6);
                const auto* row=&field[(frame*groups+family)*stations];
                int a=std::min(stations-2,int(p.field));float f=p.field-a;
                auto v=row[a].rotate(p.segment)*(1-f)+row[a+1].rotate(p.segment)*f;
                float following=p.pin*(g==7?.10f:g==8?.33f:g==9?.62f:.88f);
                v=p.segment*(1-following)+v*following;
                float lag=2.17f*t-3.25f*u+phases[c];
                float drape=g==5 ? (.92f+.17f*std::sin(lag+.24f)+.10f*std::sin(1.63f*lag+phases[c]))*smooth((u-.035f)/.64f)
                                  : .064f*std::sin(lag+phases[c])*smooth((u-.20f)/.8f);
                // The same band of air moves neighboring fibers, but their
                // differing free lengths, weights and phases split their tips.
                float free=smooth((u-.07f)/.82f);
                float wave=std::sin(1.94f*t-2.75f*u+.42f+h.patch);
                float micro=std::sin(h.rate*t-3.85f*u+h.phase)
                           +.40f*std::sin((h.rate+.92f)*t-5.2f*u+h.phase2);
                float sideDrift=free*(h.flexibility*micro+h.spread);
                float curl=free*(h.flexibility*.74f*std::sin(h.rate*t-4.3f*u+h.phase2)+h.spread*.72f);
                if(g>=6){
                    // A continuous sweep along the part, still traveling at the
                    // last frame. A changing wind direction keeps the profile
                    // alive even when the lateral displacement reaches a crest.
                    float response=g==7?.39f:(g==9?.83f:(g==8?.83f:1.f));
                    float carry=std::sin(1.57f*(t-3.53f)-.92f*u+.38f);
                    float cross=std::cos(1.46f*(t-3.53f)-1.3f*u+.27f);
                    sideDrift+=free*response*( .115f*wave+.145f*carry+.031f*std::sin(2.85f*t-2.6f*u+h.patch));
                    curl+=free*response*(.072f*wave+.16f*cross);
                    if(g==9)sideDrift-=h.side*free*(.12f+.095f*std::sin(2.05f*t-2.1f*u+h.patch));
                }else{
                    sideDrift+=free*.068f*wave;
                    curl+=free*.074f*std::cos(1.7f*t-2.75f*u+h.patch);
                }
                V twisted=rotateXZ(v,drape+sideDrift,curl);
                auto rotated=twisted.normalized()*p.segment.length();
                posed[i]=posed[i-1]+rotated;
                if(g==8 && (*positions)[i].y>5.f && (*positions)[i].z<158.f){
                    // Rotate around the head instead of crossing through the forehead.
                    const V source=(*positions)[i];
                    float restRadius=std::hypot(source.x,source.y-.3f);
                    float x=posed[i].x, y=posed[i].y-.3f;
                    float radius=std::hypot(x,y);
                    if(radius+.018f<restRadius && radius>1.f){
                        float standOff=(restRadius-.018f)/radius;
                        V target(x*standOff,y*standOff+.3f,posed[i].z);
                        V direction=(target-posed[i-1]).normalized();
                        posed[i]=posed[i-1]+direction*p.segment.length();
                    }
                }
                maxLengthError=std::max(maxLengthError,std::abs((posed[i]-posed[i-1]).length()-p.segment.length()));
            }
            V tip=posed[first+n-1],velocity=tip-last[c];
            if(frame>=32 && frame<128){
                if(frame==32){minimum[c]=maximum[c]=tip;}
                for(int k=0;k<3;++k){minimum[c][k]=std::min(minimum[c][k],tip[k]);maximum[c][k]=std::max(maximum[c][k],tip[k]);}
                acceleration=std::max(acceleration,(velocity-lastVelocity[c]).length());step=std::max(step,velocity.length());
            }
            if(frame==127){
                finalSpeeds.push_back(velocity.length());
                if(c && ids[c]==ids[c-1])neighbourSpeeds.push_back((velocity-lastVelocity[c-1]).length());
            }
            last[c]=tip;lastVelocity[c]=velocity;
        }
        G::OCurvesSchema::Sample sample;sample.setPositions(G::P3fArraySample(posed));
        if(!frame){sample.setCurvesNumVertices(*counts);sample.setType(G::kLinear);sample.setWrap(G::kNonPeriodic);
            sample.setWidths(G::OFloatGeomParam::Sample(*widths.getVals(),G::kVertexScope));}
        groom.getSchema().set(sample);
    }
    auto median=[](std::vector<float>& x){std::sort(x.begin(),x.end());return x[x.size()/2];};
    std::cout<<nc<<" individual curves; last-frame median tip speed (cm/sec) "<<24*median(finalSpeeds)
       <<"; adjacent hair relative velocity (cm/sec) "<<24*median(neighbourSpeeds)
       <<"; max segment length error "<<maxLengthError<<"; max acceleration "<<acceleration<<" cm/frame^2\n";
    return maxLengthError<.001 && acceleration<1 && median(neighbourSpeeds)>.003?0:4;
}
