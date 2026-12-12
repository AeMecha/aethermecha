// Split the two temple locks from the approved dry groom. The other fibers are
// copied verbatim. Project only contacting lengths against the animated costume.
#include <Alembic/AbcCoreOgawa/All.h>
#include <Alembic/AbcGeom/All.h>
#include <fstream>
#include <iostream>
#include <algorithm>
#include <vector>
#include <cmath>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
using Index=Alembic::AbcCoreAbstract::index_t;
struct Surface {
    int lo,hi,count; std::vector<int> frames; std::vector<float> depth;
    explicit Surface(const std::string &file){
        std::ifstream s(file,std::ios::binary);int h[3];
        if(!s.read((char*)h,12))throw std::runtime_error(file);
        lo=h[0];hi=h[1];count=h[2];frames.resize(count);depth.resize(109*95*count);
        s.read((char*)frames.data(),count*4);
        if(!s.read((char*)depth.data(),depth.size()*4))throw std::runtime_error("Incomplete surface");
    }
    float get(int k,float x,float z)const{
        if(x<-27||x>27||z<85||z>147)return -60;
        float X=(x+27)*2,Z=(z-85)*1.5;int j=std::min((int)X,107),i=std::min((int)Z,93);
        const float *d=depth.data()+k*95*109+i*109+j;float ax=X-j,az=Z-i;
        return (1-az)*(d[0]+ax*(d[1]-d[0]))+az*(d[109]+ax*(d[110]-d[109]));
    }
};
int main(int argc,char**argv){
    if(argc!=6)return 2;
    std::string input=argv[1],output=argv[2],mode=argv[3],layer=argv[4],surface=argv[5];
    bool front=mode!="rest",timed=mode=="fit",shape=mode=="shape"||mode=="restshape";
    if(mode=="restshape")front=false;
    G::IArchive in(Alembic::AbcCoreOgawa::ReadArchive(),input);G::ICurves src(in.getTop(),"Fibers");
    auto &reader=src.getSchema();auto first=reader.getValue();auto p0=first.getPositions();
    auto topology=first.getCurvesNumVertices();auto radius=reader.getWidthsParam().getExpandedValue().getVals();
    std::vector<int> indices,counts;std::vector<float> widths;
    int off=0;
    for(size_t strand=0;strand<topology->size();++strand){int n=(*topology)[strand];
        int knee=0;
        for(int j=1;j<n;j++)if(std::abs((*p0)[off+j].z-128)<std::abs((*p0)[off+knee].z-128))knee=j;
        bool lock=(*p0)[off+n-1].z<139 && (*p0)[off+knee].y>-.55;
        if(front==lock){
            counts.push_back(n);
            for(int j=0;j<n;j++){indices.push_back(off+j);widths.push_back((*radius)[off+j]);}
        }
        off+=n;
    }
    std::vector<V> points(indices.size());std::vector< std::vector<V> > clips;
    // Cache the source cycle for the small animated front population.
    if(timed)for(int i=0;i<145;i++){
        auto a=reader.getValue(G::ISampleSelector(Index(i))).getPositions();
        clips.emplace_back();auto &k=clips.back();k.reserve(indices.size());
        for(int j:indices)k.push_back((*a)[j]);
    }
    std::unique_ptr<Surface> sheet;if(timed)sheet.reset(new Surface(surface));
    int origin=timed&&sheet->lo>=5209?5209:0;
    int frames=shape?1:timed?((sheet->hi-sheet->lo+1)/2+1):145;
    G::OArchive dest(Alembic::AbcCoreOgawa::WriteArchive(),output);
    G::OCurves strands(dest.getTop(),"Fibers",dest.addTimeSampling(G::TimeSampling(1./(timed?12.:15.),0.)));
    double penetration=0,shift=0;long affected=0;
    for(int i=0;i<frames;i++){
        if(!timed){
            auto a=reader.getValue(G::ISampleSelector(Index(i))).getPositions();
            for(size_t j=0;j<indices.size();j++)points[j]=(*a)[indices[j]];
        }else{
            int f=std::min(sheet->hi-1,sheet->lo+i*2);
            double ph=std::fmod((f-origin)*(layer=="Mantle"?.81:.97)*15./24.,144.);
            // In the woodland the original wind track runs continuously from frame zero.
            int k=int(ph);float dt=ph-k;
            int c=std::max(0,int(std::upper_bound(sheet->frames.begin(),sheet->frames.end(),f)-sheet->frames.begin())-1);
            int b=std::min(c+1,sheet->count-1);float u=b==c?0.f:float(f-sheet->frames[c])/(sheet->frames[b]-sheet->frames[c]);
            size_t o=0;
            for(int n:counts){
                std::vector<float> dx(n,0.f);
                for(int j=0;j<n;j++){
                    auto &p=points[o+j];p=clips[k][o+j]+dt*(clips[k+1][o+j]-clips[k][o+j]);
                    if(j<2||p.z>=147)continue;
                    float y=sheet->get(c,p.x,p.z)*(1-u)+sheet->get(b,p.x,p.z)*u;
                    // Leave the outermost fibers slightly proud of the surface so contact retains depth.
                    float gap=y+.20f+.18f*std::sin(1.341f*indices[o])+ .06f*std::sin(.57f*j)-p.y;
                    if(gap>0)dx[j]=gap;
                }
                // Constrain the change in offset along the fiber before smoothing, so a
                // neckline or a strap cannot crease a strand at a single control point.
                for(int j=2;j<n;j++)dx[j]=std::max(dx[j],dx[j-1]-.68f*(points[o+j]-points[o+j-1]).length());
                for(int j=n-2;j>=2;j--)dx[j]=std::max(dx[j],dx[j+1]-.68f*(points[o+j+1]-points[o+j]).length());
                for(int j=2;j<n;j++){
                    float avg=(dx[std::max(0,j-1)]+2*dx[j]+dx[std::min(n-1,j+1)])*.25;
                    float disp=std::max(dx[j],avg);
                    if(disp>0){points[o+j].y+=disp;shift=std::max(shift,double(disp));affected++;}
                    auto p=points[o+j];
                    if(p.z<147)penetration=std::max(penetration,double(sheet->get(c,p.x,p.z)*(1-u)+sheet->get(b,p.x,p.z)*u-p.y));
                }o+=n;
            }
        }
        G::OCurvesSchema::Sample a;a.setPositions(G::P3fArraySample(points));
        if(!i){a.setCurvesNumVertices(G::Int32ArraySample(counts));a.setType(G::kLinear);a.setWrap(G::kNonPeriodic);a.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(widths),G::kVertexScope));}
        strands.getSchema().set(a);
    }
    std::cout<<mode<<" "<<layer<<" strands "<<counts.size()<<" samples "<<frames<<" max penetration "<<penetration<<" max shift "<<shift<<" corrected "<<affected<<std::endl;
    return penetration>.05;
}
