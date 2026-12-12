// Bake coherent sea breeze and water-drag cycles in the groom's head space.
// Input and output keep identical curve order, vertex widths and strand lengths.
#include <Alembic/AbcCoreOgawa/All.h>
#include <Alembic/AbcGeom/All.h>
#include <algorithm>
#include <cmath>
#include <vector>
#include <fstream>
#include <iostream>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
int main(int argc,char** argv){
 if(argc!=5)return 2;
 constexpr int W=185,H=237;
 std::vector<float> face(W*H*2);std::ifstream hull(argv[4],std::ios::binary);
 if(!hull.read(reinterpret_cast<char*>(face.data()),face.size()*sizeof(float)))return 3;
 auto ease=[](float v){v=std::clamp(v,0.f,1.f);return v*v*(3-2*v);};
 auto skin=[&](float x,float z,int k){
    x=std::clamp((x+11.5f)*8.f,0.f,W-1.001f);z=std::clamp((z-136.f)*8.f,0.f,H-1.001f);
    int i=int(x),j=int(z);float a=x-i,b=z-j;
    auto get=[&](int ix,int iz){return face[2*(iz*W+ix)+k];};
    return (1-b)*((1-a)*get(i,j)+a*get(i+1,j))+b*((1-a)*get(i,j+1)+a*get(i+1,j+1));
 };
 unsigned long long corrected=0;
 bool afloat=std::string(argv[3])=="water";
 G::IArchive in(Alembic::AbcCoreOgawa::ReadArchive(),argv[1]);
 G::ICurves src(in.getTop(),"Fibers"); auto& s=src.getSchema();auto b=s.getValue();
 auto pos=b.getPositions();auto topo=b.getCurvesNumVertices();auto widths=s.getWidthsParam().getExpandedValue().getVals();
 G::OArchive out(Alembic::AbcCoreOgawa::WriteArchive(),argv[2]);constexpr int n=144;
 G::OCurves curves(out.getTop(),"Fibers",out.addTimeSampling(G::TimeSampling(1./15,0.)));
 std::vector<V> p(pos->get(),pos->get()+pos->size()),q(p.size());
 for(int f=0;f<=n;++f){
  const float phase=6.2831853f*(f%n)/n;size_t off=0;
  for(size_t k=0;k<topo->size();++k){
   int count=(*topo)[k];const V root=p[off];q[off]=root;
   float arc=0;float total=0;for(int j=1;j<count;++j)total+=(p[off+j]-p[off+j-1]).length();
   const float ph=root.x*.072f+root.y*.083f+(p[off+count-1].x-root.x)*.024f;
   const float individual=.6f*std::sin(k*1.633f)+.4f*std::sin(k*.427f);
   for(int j=1;j<count;++j){size_t i=off+j;V d=p[i]-p[i-1];float len=std::max(d.length(),.00001f);arc+=len;
    float u=arc/std::max(total,.01f), release=std::clamp((arc-.9f)/12.f,0.f,1.f);release=release*release*(3-2*release)*(.27f+.73f*u);
    float lag=phase-2.0f*u+.24f*ph;
    float cross=.23f*std::sin(lag)+.11f*std::sin(2*phase-3.1f*u+.51f*ph)+.046f*std::sin(3*phase-4.5f*u+individual+ph);
    float lift=.09f*std::cos(lag+ph*.36f)+.044f*std::sin(2*phase-4*u+individual*.6f);
    float side=std::tanh((root.x+.25f*p[i].x)*.42f);
    V dir=d/len+release*(afloat?V(.39f*side+.50f*cross,.13f+lift*.44f,.09f*std::sin(lag)):V(.12f+cross,-.10f+lift,.11f*std::sin(lag-.5f)));
    q[i]=q[i-1]+len*dir/std::max(dir.length(),.001f);
   }
   // Project just the moving fringe and cheek locks onto the anterior skin envelope.
   // Use the undisturbed shape as the eligibility test so back hair never jumps forward.
   for(int j=1;j<count;++j){
     size_t i=off+j;V &v=q[i];const V& rest=p[i];
     if(v.z<138.f || v.z>166.f || std::abs(v.x)>11.f || rest.y<-.8f)continue;
     float weight=ease((rest.y+.8f)/2.6f)*skin(v.x,v.z,1)*ease(float(j)/3.f);
     float gap=skin(v.x,v.z,0)+.42f-v.y;
     if(gap>0 && weight>.001f){v.y+=gap*weight;corrected++;}
   }
   off+=count;
  }
  G::OCurvesSchema::Sample frame;frame.setPositions(G::P3fArraySample(q));
  if(!f){frame.setCurvesNumVertices(G::Int32ArraySample(topo->get(),topo->size()));frame.setType(G::kLinear);frame.setWrap(G::kNonPeriodic);frame.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(widths->get(),widths->size()),G::kVertexScope));}
  curves.getSchema().set(frame);
 }
 std::cout<<"Baked "<<topo->size()<<" fibers, "<<corrected<<" face clearance samples "<<argv[2]<<"\n";
}
