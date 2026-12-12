// A root stays at the comb line. The HVAC draft travels out along each fiber.
#include <Alembic/AbcGeom/All.h>
#include <Alembic/AbcCoreOgawa/All.h>
#include <algorithm>
#include <cmath>
#include <iostream>
#include <vector>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
int main(int argc,char** argv){
 if(argc!=3)return 1;
 G::IArchive a(Alembic::AbcCoreOgawa::ReadArchive(),argv[1]);G::ICurves src(a.getTop(),"Fibers");
 auto sm=src.getSchema().getValue();auto p=sm.getPositions();auto ns=sm.getCurvesNumVertices();auto widths=src.getSchema().getWidthsParam().getExpandedValue().getVals();
 G::OArchive out(Alembic::AbcCoreOgawa::WriteArchive(),argv[2]);G::OCurves curves(out.getTop(),"Fibers",out.addTimeSampling(G::TimeSampling(1./12.,0.)));
 std::vector<V> posed(p->size());double peak=0.;
 for(int f=0;f<=72;++f){
   float time=float(f%72)*6.2831853f/72.f;size_t i=0;
   for(size_t k=0;k<ns->size();++k){
     int n=(*ns)[k];V root=(*p)[i];posed[i]=root;
     float loose=std::clamp((root.z-(*p)[i+n-1].z-6.f)/32.f,0.f,1.f);
     float region=root.x*.088f+root.y*.049f;float strand=.30f*std::sin(float(k)*9.99f);
     for(int j=1;j<n;++j){
       float u=float(j)/(n-1);V seg=(*p)[i+j]-(*p)[i+j-1];
       float w=u*u*(.018f+.982f*loose);
       float crest=.24f*std::sin(time-2.8f*u+region)+.093f*std::sin(2*time-4.25f*u+strand+region);
       V bend(w*(.047f+crest),w*(-.024f+.062f*std::sin(time-2.45f*u+.6f+strand)),w*.044f*std::sin(2*time-3.f*u+region));
       V dir=seg+bend*seg.length();posed[i+j]=posed[i+j-1]+dir.normalized()*seg.length();
     }
     peak=std::max(peak,double((posed[i+n-1]-(*p)[i+n-1]).length()));i+=n;
   }
   G::OCurvesSchema::Sample s;s.setPositions(G::P3fArraySample(posed));
   if(!f){s.setCurvesNumVertices(*ns);s.setType(G::kLinear);s.setWrap(G::kNonPeriodic);s.setWidths(G::OFloatGeomParam::Sample(*widths,G::kVertexScope));}
   curves.getSchema().set(s);
 }
 std::cout<<"Max tip travel from neutral: "<<peak<<" cm\n";
}

