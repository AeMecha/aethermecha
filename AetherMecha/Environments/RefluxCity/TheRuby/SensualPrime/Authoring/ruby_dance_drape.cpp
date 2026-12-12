// Comb the Dream hairstyle for an upright dancing character and bake its secondary motion.
// One world-space damped pendulum per fiber. The posed head drives its suspension point.
#include <Alembic/AbcCoreOgawa/All.h>
#include <Alembic/AbcGeom/All.h>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
namespace G=Alembic::AbcGeom;
using V=G::V3f;
constexpr float tau=6.28318530718f;
float ramp(float a,float b,float x){ x=std::clamp((x-a)/(b-a),0.f,1.f);return x*x*(3-2*x); }
V unit(V v){return v/std::max(1e-8f,v.length());}
V mix(V a,V b,float w){return a+(b-a)*w;}
struct Q{
    V xyz;float w;
    V turn(V v) const {V t=2.f*xyz.cross(v);return v+w*t+xyz.cross(t);}
    V inverse(V v) const {V t=-2.f*xyz.cross(v);return v+w*t-xyz.cross(t);}
};
struct Pose{V head,chest; Q h,c;float sy,cy;};
struct Lock{size_t root;int count,group;float arc,phase;};
void read(std::istream& f,V& v){f>>v.x>>v.y>>v.z;}
void read(std::istream& f,Q& q){read(f,q.xyz);f>>q.w;}
void save(G::OCurves& curves,const std::vector<V>& pos,const std::vector<int>& counts,const std::vector<float>& widths,bool first){
    G::OCurvesSchema::Sample s;s.setPositions(G::P3fArraySample(pos));
    if(first){s.setCurvesNumVertices(G::Int32ArraySample(counts));s.setType(G::kLinear);s.setWrap(G::kNonPeriodic);
        s.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(widths),G::kVertexScope));}
    curves.getSchema().set(s);
}
int main(int argc,char**argv){
    if(argc!=6){std::cerr<<"neutral.abc groups.bin take.txt rest.abc animated.abc\n";return 1;}
    G::IArchive input(Alembic::AbcCoreOgawa::ReadArchive(),argv[1]);G::ICurves source(input.getTop(),"Fibers");
    auto& schema=source.getSchema();auto sample=schema.getValue();
    auto points=sample.getPositions();auto topology=sample.getCurvesNumVertices();auto diam=schema.getWidthsParam().getExpandedValue().getVals();
    std::vector<V> rest(points->get(),points->get()+points->size()),posed(rest.size()),tangent(rest.size());
    std::vector<int> counts(topology->get(),topology->get()+topology->size());
    std::vector<float> widths(diam->get(),diam->get()+diam->size()),segment(rest.size()),free(rest.size()),depth(rest.size());
    std::vector<unsigned char> groups(counts.size());std::ifstream ids(argv[2],std::ios::binary);
    if(!ids.read((char*)groups.data(),groups.size())||ids.peek()!=EOF||widths.size()!=rest.size())throw std::runtime_error("Fiber identity mismatch");
    int n;V pivot,restChest;std::ifstream take(argv[3]);take>>n;read(take,pivot);read(take,restChest);
    if(n!=192)throw std::runtime_error("Unexpected dance period");
    std::vector<Pose> pose(n);
    for(auto& p:pose){read(take,p.head);read(take,p.h);read(take,p.chest);read(take,p.c);
        V right=p.h.turn(V(1,0,0));float yaw=std::atan2(right.y,right.x);p.cy=std::cos(yaw);p.sy=std::sin(yaw);}
    if(!take)throw std::runtime_error("Incomplete pose");
    std::vector<Lock> locks;size_t off=0;float fanBefore=0,fanAfter=0;int fanCount=0;
    for(size_t c=0;c<counts.size();++c){
        int count=counts[c],g=groups[c];V root=rest[off],old=root,tip=rest[off+count-1];
        float arc=0,phi=.095f*root.x+.105f*root.y+.037f*tip.x+.021f*tip.y;
        for(int j=1;j<count;++j){size_t i=off+j;V p=rest[i],delta=p-old;old=p;float len=delta.length();
            V d=unit(delta);arc+=len;
            if(g==5){
                // The 18 source ribbons were sculpted 27–47 cm sideways for a windy still.
                // Turn around the helix and nape, then hang with the back layers.
                float bend=.98f*ramp(1.3f,10.f,arc);
                V hang(.16f-.19f*ramp(10,30,arc)+.045f*std::sin(phi+arc*.09f),
                       -.46f+.36f*ramp(6,25,arc),-1);
                d=unit(mix(d,unit(hang),bend));
            } else if(g<=2){
                // Remove the baked sideways stream from the lower shoulder mantle.
                float bend=ramp(6,27,arc);
                d=unit(d+V(-.15f,.11f,-.07f)*bend);
            }
            rest[i]=rest[i-1]+d*len;segment[i]=len;tangent[i]=d;depth[i]=arc;
        }
        if(g==5){++fanCount;fanBefore+=tip.x-root.x;fanAfter+=rest[off+count-1].x-root.x;}
        float longHair=ramp(9,32,arc);
        for(int j=1;j<count;++j){size_t i=off+j;float s=depth[i],u=s/std::max(.01f,arc);
            float release=ramp(1.5f,12.f,s)*(.28f+.72f*longHair);
            // Keep the scalp covered; face-framing ends can still lift and return.
            if(g==7)release*=.12f+.23f*ramp(.60f,1.f,u);
            if(g==6 || g==8)release*=.27f+.64f*ramp(.35f,.93f,u);
            free[i]=release;depth[i]=u;
        }
        locks.push_back({off,count,g,arc,phi});off+=count;
    }
    {G::OArchive neutral(Alembic::AbcCoreOgawa::WriteArchive(),argv[4]);G::OCurves fibers(neutral.getTop(),"Fibers");save(fibers,rest,counts,widths,true);}
    std::vector<V> swing(locks.size()*n);
    for(size_t c=0;c<locks.size();++c){
        const auto& l=locks[c];std::vector<V> center(n),drive(n);
        for(int k=0;k<n;++k)center[k]=pose[k].head+pose[k].h.turn(rest[l.root]-pivot);
        float size=ramp(8,68,l.arc),omega=10.4f-4.6f*size+.4f*std::sin(l.phase);
        for(int k=0;k<n;++k){int a=(k+2)%n,b=(k+n-2)%n;V vel=(center[a]-center[b])*6.f,acc=(center[a]+center[b]-2.f*center[k])*144.f;
            float t=tau*k/n,ph=l.phase;
            V breeze(.19f*std::sin(t+.4f)+.10f*std::sin(2*t+ph*.4f),-.048f+.10f*std::cos(2*t-.4f+ph*.27f),0);
            V v=breeze-vel/155.f-acc/750.f;drive[k]=V(.61f*std::tanh(v.x/.61f),.42f*std::tanh(v.y/.42f),0);
        }
        V angle(0),velocity(0);
        for(int k=0;k<3*n;++k){int f=k%n;
            for(int sub=1;sub<=4;++sub){V dest=mix(drive[(f+n-1)%n],drive[f],sub*.25f);
                velocity+=((dest-angle)*(omega*omega)-velocity*(1.42f*omega))/96.f;angle+=velocity/96.f;}
            if(k>=2*n)swing[c*n+f]=angle;
        }
    }
    G::OArchive animation(Alembic::AbcCoreOgawa::WriteArchive(),argv[5]);
    G::OCurves fibers(animation.getTop(),"Fibers",animation.addTimeSampling(G::TimeSampling(1./24,0.)));
    std::vector<V> firstPose;float lenError=0,worstFanSlope=0,minFanDrop=1000;
    for(int f=0;f<=n;++f){int k=f%n;const Pose& p=pose[k];float time=tau*k/n;
        for(size_t c=0;c<locks.size();++c){const Lock& l=locks[c];size_t root=l.root;V start=p.head+p.h.turn(rest[root]-pivot),world=start;posed[root]=rest[root];
            for(int j=1;j<l.count;++j){size_t i=root+j;float u=depth[i],rel=free[i],len=segment[i];V d=tangent[i];
                // Gravity stays vertical as the head rolls; propagation takes longer to reach the hem.
                V level(p.cy*d.x-p.sy*d.y,p.sy*d.x+p.cy*d.y,d.z);
                float delay=u*(2.f+4.f*ramp(12,70,l.arc));int lag=int(delay);
                V inertia=mix(swing[c*n+(k-lag+n)%n],swing[c*n+(k-lag-1+n)%n],delay-lag);
                float phase=l.phase+.044f*rest[i].x;
                V wave(.12f*std::sin(2*time-5.2f*u+phase)+.04f*std::sin(3*time-6.2f*u-.65f*phase),
                       .11f*std::sin(time-4.5f*u-phase),0);
                V direction=unit(mix(p.h.turn(d),level,.94f*rel)+rel*(inertia*(.72f+.65f*u)+wave));
                // Keep free lengths on the outside of her moving upper back and chest.
                if(rel>.24f && world.z<p.chest.z+25.f && world.z>p.chest.z-29.f){
                    V q=p.c.inverse(world+direction*len-p.chest);
                    float at=std::clamp((q.z+25.f)/45.f,0.f,1.f);
                    float rx=11.8f+3.0f*at,ry=8.6f+1.9f*at;
                    float radius=std::sqrt(q.x*q.x/(rx*rx)+q.y*q.y/(ry*ry));
                    if(radius<1 && radius>.001f){
                        V correction=p.c.turn(V(q.x,q.y,0)*(1/radius-1.f));
                        direction=unit(direction+correction/std::max(len,.01f));
                    }
                }
                world+=direction*len;posed[i]=pivot+p.h.inverse(world-p.head);
                lenError=std::max(lenError,std::abs((posed[i]-posed[i-1]).length()-len));
            }
            if(l.group==5){V v=world-start;minFanDrop=std::min(minFanDrop,-v.z);worstFanSlope=std::max(worstFanSlope,std::hypot(v.x,v.y)/std::max(1.f,-v.z));}
        }
        if(f==0)firstPose=posed;
        if(f==n && firstPose!=posed)throw std::runtime_error("Loop mismatch");
        save(fibers,posed,counts,widths,f==0);
    }
    std::cout<<locks.size()<<" fibers, "<<n+1<<" frames; worst length error "<<lenError<<" cm\n";
    if(fanCount)std::cout<<"ear locks: "<<fanCount<<"; mean rest lateral reach "<<fanBefore/fanCount<<" -> "<<fanAfter/fanCount<<" cm; minimum animated drop "<<minFanDrop<<" cm; max horizontal/drop "<<worstFanSlope<<"\n";
    if(lenError>.001 || (fanCount && (minFanDrop<26 || worstFanSlope>.90)))throw std::runtime_error("Invalid drape");
}
