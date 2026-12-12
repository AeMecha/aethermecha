// Retain the Dream strands. Recut the beanie silhouette and bend the dancer's
// strands in response to her performance, keeping the roots and segment lengths.
#include <Alembic/AbcGeom/All.h>
#include <Alembic/AbcCoreOgawa/All.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
constexpr float pi=3.14159265f;
float saturate(float x){return std::clamp(x,0.f,1.f);}
float smooth(float a,float b,float v){float x=saturate((v-a)/(b-a));return x*x*(3.f-2.f*x);}
float noise(unsigned v){v^=v>>16;v*=0x7feb352d;v^=v>>15;v*=0x846ca68b;v^=v>>16;return (v>>8)/16777216.f;}
struct Response{V turn,travel;};
struct Lock{size_t first;int count; float length,phase;};
V rotate(V x,V a){
    float rad=a.length();if(rad<1e-6f)return x;
    V axis=a/rad;return x*std::cos(rad)+axis.cross(x)*std::sin(rad)+axis*axis.dot(x)*(1-std::cos(rad));
}
void sample(G::OCurves& dest,const std::vector<V>& p,const std::vector<int>& counts,const std::vector<float>& widths,bool first){
    G::OCurvesSchema::Sample s;s.setPositions(G::P3fArraySample(p));
    if(first){s.setCurvesNumVertices(G::Int32ArraySample(counts));s.setType(G::kLinear);s.setWrap(G::kNonPeriodic);
        s.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(widths),G::kVertexScope));}
    dest.getSchema().set(s);
}
int main(int argc,char** argv){
 if(argc!=6){std::cerr<<"mode input geometry-or-motion output-cache frame-rate\n";return 1;}
 bool jay=std::string(argv[1])=="jay";int fps=std::stoi(argv[5]);
 G::IArchive input(Alembic::AbcCoreOgawa::ReadArchive(),argv[2]);
 G::ICurves curves(input.getTop(),"Fibers");auto& sc=curves.getSchema();
 auto src=sc.getValue();auto pts=src.getPositions();auto sizes=src.getCurvesNumVertices();
 auto wp=sc.getWidthsParam().getExpandedValue().getVals();
 std::vector<V> rest(pts->get(),pts->get()+pts->size()),posed(rest.size());
 std::vector<int> counts(sizes->get(),sizes->get()+sizes->size());
 std::vector<float> widths(wp->get(),wp->get()+wp->size()),length(rest.size()),arc(rest.size());
 if(widths.size()!=rest.size())throw std::runtime_error("Width topology");
 std::vector<Lock> locks;size_t first=0;float maxCut=0;
 for(size_t c=0;c<counts.size();++c){
    int n=counts[c]; auto tip=rest[first+n-1];float rand=noise(c+517);
    if(jay){
        // Pull the temple layers around the ear and stagger the ends. All
        // widths taper to a fine tip, including those forming the undercoat.
        float side=smooth(5.2,8.8,std::abs(tip.x)),front=smooth(4,-6,tip.y);
        float keep=1-(.014+.036*rand+side*(.034+.103*noise(c+23)))*(1-.53*front);
        if(c<13944)keep-=.021+.06*rand;
        keep=std::max(.77f,keep);std::vector<V> original(rest.begin()+first,rest.begin()+first+n);
        for(int j=0;j<n;++j){
            float u=float(j)/(n-1),t=keep*j;int k=std::min(n-2,int(t));
            auto p=original[k]+(original[k+1]-original[k])*(t-k);
            float zone=smooth(5.8,9.8,std::abs(p.x))*(1-smooth(156,164,p.z))*smooth(145,152,p.z);
            // Part the side hair just above the ear, toward the temple or nape.
            p.y+=zone*(1.36f*std::tanh((p.y+.35f)/2.9f))*smooth(.16,.91,u);
            p.x+=std::copysign(.20f*zone*smooth(.16,.91,u),p.x);
            // Fit the outer locks over Jay's actual helix in cap space. A flush
            // sheet here used to intersect the ear, leaving a bright triangular gap.
            float cy=(p.y*.885f+.10f+.60f)/3.80f;
            float cz=(p.z*.935f+9.88f-159.85f)/4.30f;
            float rr=1.f-cy*cy-cz*cz;
            if(rr>0 && std::abs(p.x)>8.f){
                float outer=(9.65f+2.12f*std::sqrt(rr)+.16f*rand)/.89f;
                float open=smooth(0.f,.33f,rr)*smooth(8.f,9.5f,std::abs(p.x));
                p.x+=std::copysign(open*std::max(0.f,outer-std::abs(p.x)),p.x);
            }
            rest[first+j]=p;
            widths[first+j]*=(1-.51f*smooth(.54,.985,u))*(c<13944?.70f:.94f);
        }
        maxCut=std::max(maxCut,(tip-rest[first+n-1]).length());
    }
    float total=0;for(int j=1;j<n;++j){size_t i=first+j;length[i]=(rest[i]-rest[i-1]).length();total+=length[i];arc[i]=total;}
    for(int j=1;j<n;++j)arc[first+j]/=std::max(1e-6f,total);
    locks.push_back({first,n,total,2*pi*rand});first+=n;
 }
 int periods=72;V pivot(0);std::vector<std::array<Response,3>> track;std::vector<V> wind,gravity;
 if(jay){
    G::OArchive file(Alembic::AbcCoreOgawa::WriteArchive(),argv[3]);G::OCurves shape(file.getTop(),"Fibers");sample(shape,rest,counts,widths,true);
 }else{
    std::ifstream in(argv[3]);in>>periods>>pivot.x>>pivot.y>>pivot.z;track.resize(periods);
    wind.resize(periods);gravity.resize(periods);
    for(int f=0;f<periods;++f){
        for(auto& r:track[f])in>>r.turn.x>>r.turn.y>>r.turn.z>>r.travel.x>>r.travel.y>>r.travel.z;
        in>>wind[f].x>>wind[f].y>>wind[f].z>>gravity[f].x>>gravity[f].y>>gravity[f].z;
    }
    if(!in)throw std::runtime_error("Missing dance response");
 }
 G::OArchive file(Alembic::AbcCoreOgawa::WriteArchive(),argv[4]);
 G::OCurves out(file.getTop(),"Fibers",file.addTimeSampling(G::TimeSampling(1./fps,0.)));
 int steps=periods*fps/24;float peak=0,error=0;std::vector<V> closing(rest.size());
 for(int frame=0;frame<=steps;++frame){
    int k=(frame*24/fps)%periods;float time=k*2*pi/periods;
    for(auto& lock:locks){
        size_t root=lock.first;auto p0=rest[root];posed[root]=p0;
        float flexibility=smooth(5,34,lock.length),phase=lock.phase;
        float lag=1.50f*flexibility+.32f*(.5f+.5f*std::sin(.25f*p0.x+.13f*p0.y))+.12f*std::sin(phase);
        lag=std::clamp(lag,0.f,2.f);int lo=std::min(1,int(lag));float x=lag-lo;
        Response r;
        if(!jay){
          auto l=track[k][lo],h=track[k][lo+1];
          r.turn=l.turn*(1-x)+h.turn*x;r.travel=l.travel*(1-x)+h.travel*x;
        }
        V priorTarget=p0;
        for(int j=1;j<lock.count;++j){
            size_t i=root+j;float u=arc[i];V p=rest[i],target=p;
            if(jay){
                float w=smooth(.20,.98,u);target+=V(.12f*std::sin(time+.14f*p0.x),.13f*std::sin(time+1.1f+phase*.16f),.055f*std::sin(time+.22f*p0.y))*w*w;
            }else{
                float w=smooth(.035,1,u);w*=w*(.52f+.48f*flexibility);
                target=pivot+rotate(p-pivot,r.turn*w*.86f)+r.travel*(w*.75f);

            }
            V tangent=target-priorTarget;if(!jay){
                // Bend along the fiber. A crest passes the middle of a lock before
                // reaching its tip. Neighboring locks share a gust but keep their own curl.
                float free=smooth(.04f,.85f,u);
                float depth=free*(.12f+.88f*flexibility);
                float region=.085f*p0.x+.071f*p0.y+.035f*rest[root+lock.count-1].x;
                float wave=std::sin(time*2.f-4.25f*u+region+.15f*std::sin(phase));
                float ripple=std::sin(time*3.f-5.1f*u+.8f*region+.36f*std::sin(phase));
                V curl(.29f*wave+.075f*ripple,.12f*std::sin(time-3.3f*u-region),.065f*ripple);
                V air=wind[k]*(.80f+.18f*wave)+curl;
                // Pull loose lengths back down as their head socket tilts.
                tangent+=length[i]*depth*(air+.52f*gravity[k]);
            }
            float le=tangent.length();posed[i]=posed[i-1]+(le>1e-6f?tangent*(length[i]/le):rest[i]-rest[i-1]);priorTarget=target;
            error=std::max(error,std::abs((posed[i]-posed[i-1]).length()-length[i]));
        }
        peak=std::max(peak,(posed[root+lock.count-1]-rest[root+lock.count-1]).length());
    }
    if(!frame)closing=posed;
    if(frame==steps)for(size_t i=0;i<posed.size();++i)if((posed[i]-closing[i]).length()>1e-5f)throw std::runtime_error("Loop seam");
    sample(out,posed,counts,widths,frame==0);
 }
 std::cout<<argv[1]<<": "<<locks.size()<<" strands; tip displacement "<<peak<<" cm, recut "<<maxCut<<" cm, segment error "<<error<<" cm; loop closes\n";
 return error<.001f && peak>.03f?0:2;
}
