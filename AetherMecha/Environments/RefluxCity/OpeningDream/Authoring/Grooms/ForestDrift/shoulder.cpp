// Feather the motion of the lower hair crossing Lhaeira's right shoulder.
// Keep the authored roots, length of every segment and all independent strand detail.
#include <Alembic/AbcCoreOgawa/All.h>
#include <Alembic/AbcGeom/All.h>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <vector>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
float ease(float x){
    x=std::clamp(x,0.f,1.f);
    return x*x*x*(10.f+x*(6.f*x-15.f));
}
struct Lock{size_t first;int count;float mask;};
int main(int argc,char** argv){
    if(argc!=5)return 1;
    G::IArchive source(Alembic::AbcCoreOgawa::ReadArchive(),argv[1]);
    G::IArchive neutral(Alembic::AbcCoreOgawa::ReadArchive(),argv[2]);
    G::ICurves curves(source.getTop(),"Fibers"),restCurves(neutral.getTop(),"Fibers");
    auto& schema=curves.getSchema();auto& ref=restCurves.getSchema();
    auto neutralSample=ref.getValue();auto rest=neutralSample.getPositions();auto counts=neutralSample.getCurvesNumVertices();
    auto widths=schema.getWidthsParam().getExpandedValue();const int frames=schema.getNumSamples();
    std::vector<unsigned char> groups(counts->size());std::ifstream ids(argv[3],std::ios::binary);
    ids.read(reinterpret_cast<char*>(groups.data()),groups.size());if(!ids||frames!=141)return 2;
    std::vector<G::P3fArraySamplePtr> input;
    for(int f=0;f<frames;++f)input.push_back(schema.getValue(G::ISampleSelector(G::index_t(f))).getPositions());
    std::vector<Lock> locks;std::vector<float> weight(rest->size()),referenceLength(rest->size());
    size_t offset=0;int affected=0;
    for(size_t c=0;c<groups.size();++c){
        int n=(*counts)[c],group=groups[c];
        V mid=(*rest)[offset+n/2];
        float side=ease((-mid.x-1.f)/7.f);
        if(group==2 || group==4)side=1.f;
        if(group!=0 && group!=2 && group!=4 && group!=9)side=0;
        float total=0;
        for(int j=1;j<n;++j){auto i=offset+j;referenceLength[i]=((*rest)[i]-(*rest)[i-1]).length();total+=referenceLength[i];}
        float arc=0;
        for(int j=1;j<n;++j){
            size_t i=offset+j;arc+=referenceLength[i];
            // The moving section starts below the ear, and gains weight as
            // it approaches the shoulder. The far side and bangs stay intact.
            weight[i]=side*ease((151.0f-(*rest)[i].z)/13.0f)*ease((arc/total-.095f)/.43f);
        }
        locks.push_back({offset,n,side});offset+=n;affected+=(side>.01f);
    }
    G::OArchive output(Alembic::AbcCoreOgawa::WriteArchive(),argv[4]);
    G::OCurves archive(output.getTop(),"Fibers",output.addTimeSampling(G::TimeSampling(1./24.,0.)));
    std::vector<V> posed(rest->size()),avg(rest->size());
    constexpr int radius=23;std::vector<float> kernel(2*radius+1);
    float sum=0;
    for(int k=-radius;k<=radius;++k){float t=(k+2.8f)/8.4f;sum+=(kernel[k+radius]=std::exp(-.5f*t*t));}
    for(auto& v:kernel)v/=sum;
    float maxError=0,maxShift=0;size_t unchangedFrames=0;
    for(int frame=0;frame<frames;++frame){
        float shot=(frame-32)/24.f;
        float envelope=ease((shot-1.13f)/.87f)*(1-ease((shot-3.04f)/.86f));
        const auto& old=*input[frame];std::copy(old.get(),old.get()+old.size(),posed.begin());
        if(envelope>.000001f){
            for(const auto& l:locks){
                if(l.mask<.000001f)continue;
                std::fill_n(avg.begin()+l.first,l.count,V(0));
                for(int k=-radius;k<=radius;++k){
                    const auto& sampled=*input[std::clamp(frame+k,0,frames-1)];
                    for(int j=0;j<l.count;++j)avg[l.first+j]+=sampled[l.first+j]*kernel[k+radius];
                }
                for(int j=1;j<l.count;++j){
                    size_t i=l.first+j;float w=envelope*weight[i];
                    if(w<.000001f && posed[i-1]==old[i-1])continue;
                    V current=old[i]-old[i-1],neutralT=(*rest)[i]-(*rest)[i-1],slow=avg[i]-avg[i-1];
                    // Remove the quick common swing while keeping a little of
                    // each fiber's own response. Add a modest gravity bias so
                    // the longest tips round the shoulder instead of kicking out.
                    V relaxed=.73f*slow+.27f*neutralT;
                    relaxed.z-=.105f*referenceLength[i];
                    V dir=current*(1-.94f*w)+relaxed*(.94f*w);
                    posed[i]=posed[i-1]+dir.normalized()*referenceLength[i];
                    maxError=std::max(maxError,std::abs((posed[i]-posed[i-1]).length()-referenceLength[i]));
                    maxShift=std::max(maxShift,(posed[i]-old[i]).length());
                }
            }
        }else ++unchangedFrames;
        G::OCurvesSchema::Sample sample;sample.setPositions(G::P3fArraySample(posed));
        if(!frame){sample.setCurvesNumVertices(*counts);sample.setType(G::kLinear);sample.setWrap(G::kNonPeriodic);
            sample.setWidths(G::OFloatGeomParam::Sample(*widths.getVals(),G::kVertexScope));}
        archive.getSchema().set(sample);
    }
    std::cout<<affected<<" right-side curves, "<<unchangedFrames<<" identical whole frames, largest tip adjustment "<<maxShift<<" cm, length error "<<maxError<<" cm\n";
    return affected && maxShift>.05f && maxError<.001f?0:3;
}
