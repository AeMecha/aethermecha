#include <Alembic/AbcGeom/All.h>
#include <Alembic/AbcCoreOgawa/All.h>
#include <iostream>
#include <stdexcept>
#include <vector>
namespace G=Alembic::AbcGeom;
template<class T> void read(T* p,size_t n){if(!std::cin.read(reinterpret_cast<char*>(p),sizeof(T)*n))throw std::runtime_error("Incomplete groom stream");}
void put(G::OCurves& o,const std::vector<G::V3f>& p,const std::vector<int>& ns,const std::vector<float>& ws,bool topology){
 G::OCurvesSchema::Sample s;s.setPositions(G::P3fArraySample(p));
 if(topology){s.setCurvesNumVertices(G::Int32ArraySample(ns));s.setType(G::kLinear);s.setWrap(G::kNonPeriodic);s.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(ws),G::kVertexScope));}
 o.getSchema().set(s);
}
int main(int argc,char**argv){
 if(argc!=3)return 1;
 int h[3];read(h,3);std::vector<int> counts(h[0],h[1]);std::vector<G::V3f> p(h[0]*h[1]);std::vector<float> widths(p.size());read(widths.data(),widths.size());read(p.data(),p.size());
 {G::OArchive a(Alembic::AbcCoreOgawa::WriteArchive(),argv[1]);G::OCurves c(a.getTop(),"Fibers");put(c,p,counts,widths,true);}
 G::OArchive a(Alembic::AbcCoreOgawa::WriteArchive(),argv[2]);G::OCurves c(a.getTop(),"Fibers",a.addTimeSampling(G::TimeSampling(1./24,0.)));
 for(int f=0;f<h[2];++f){read(p.data(),p.size());put(c,p,counts,widths,f==0);}
}
