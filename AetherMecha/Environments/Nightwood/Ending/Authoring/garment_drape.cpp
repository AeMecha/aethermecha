// Keep the approved air/water motion, fitting only the hair lengths that approach
// Lhaeira's dressed silhouette. Fields are measured in the groom attachment space.
#include <Alembic/AbcCoreOgawa/All.h>
#include <Alembic/AbcGeom/All.h>
#include <Imath/half.h>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <vector>

namespace G = Alembic::AbcGeom;
using V = G::V3f;
struct Contact { float d,x,y,z; };
Contact mix(Contact a, Contact b,float t){
    return {a.d+t*(b.d-a.d),a.x+t*(b.x-a.x),a.y+t*(b.y-a.y),a.z+t*(b.z-a.z)};
}
struct Field {
    static constexpr int nx=117,ny=133,nz=113;
    std::vector<Contact> data;
    // Front and back sheets are continuous across the space between an arm and the torso.
    // A lock follows the same side along its length and over the entire breeze cycle.
    std::vector<float> sheets[2];
    float surface(V p,int front)const {
        float x=std::clamp(p.x+58,0.f,float(nx-2)),z=std::clamp(p.z-52,0.f,float(nz-2));
        int i=int(x),k=int(z);float a=x-i,c=z-k;
        const auto &v=sheets[front];
        auto row=[&](int y){return v[y*nx+i]*(1-a)+v[y*nx+i+1]*a;};
        return row(k)*(1-c)+row(k+1)*c;
    }
    explicit Field(std::istream& in):data(nx*ny*nz){
        std::vector<IMATH_NAMESPACE::half> half(data.size()*4);
        if(!in.read(reinterpret_cast<char*>(half.data()),half.size()*2))throw std::runtime_error("Short clearance field");
        for(size_t i=0;i<data.size();++i)data[i]={half[4*i],half[4*i+1],half[4*i+2],half[4*i+3]};
        for(int front=0;front<2;front++){
            auto &v=sheets[front];v.assign(nx*nz,-160);
            for(int z=0;z<nz;z++)for(int x=0;x<nx;x++)for(int y=0;y<ny;y++){
                if(data[(z*ny+y)*nx+x].d<1.15f)v[z*nx+x]=std::max(v[z*nx+x],float((front?1:-1)*(y-77)));
            }
            // Lipschitz envelope prevents a thin strand folding around a single cuff edge.
            for(int z=0;z<nz;z++){for(int x=1;x<nx;x++)v[z*nx+x]=std::max(v[z*nx+x],v[z*nx+x-1]-.72f);
                for(int x=nx-2;x>=0;x--)v[z*nx+x]=std::max(v[z*nx+x],v[z*nx+x+1]-.72f);}
            for(int x=0;x<nx;x++){for(int z=1;z<nz;z++)v[z*nx+x]=std::max(v[z*nx+x],v[(z-1)*nx+x]-.85f);
                for(int z=nz-2;z>=0;z--)v[z*nx+x]=std::max(v[z*nx+x],v[(z+1)*nx+x]-.85f);}
            auto initial=v;
            for(int z=0;z<nz;z++)for(int x=0;x<nx;x++){float wsum=0,sum=0;
                for(int dz=-4;dz<=4;dz++)for(int dx=-4;dx<=4;dx++){
                    float w=std::exp(-.19f*(dx*dx+dz*dz));sum+=w*initial[std::clamp(z+dz,0,nz-1)*nx+std::clamp(x+dx,0,nx-1)];wsum+=w;}
                v[z*nx+x]=sum/wsum+2.55f;}
        }
    }
    Contact at(V p) const {
        float x=p.x+58,y=p.y+77,z=p.z-52;
        if(x<0||y<0||z<0||x>=nx-1||y>=ny-1||z>=nz-1)return {100,0,0,0};
        int i=int(x),j=int(y),k=int(z);float a=x-i,b=y-j,c=z-k;
        auto row=[&](int J,int K){const Contact* v=&data[(K*ny+J)*nx+i];return mix(v[0],v[1],a);};
        return mix(mix(row(j,k),row(j+1,k),b),mix(row(j,k+1),row(j+1,k+1),b),c);
    }
};
float smooth(float x){x=std::clamp(x,0.f,1.f);return x*x*(3-2*x);}
int main(int argc,char**argv){
    if(argc!=6){std::cerr<<"source.abc clearance.sdf out.abc zone layer\n";return 2;}
    std::string zone=argv[4],layer=argv[5];bool reach=zone=="Reach";int count;
    std::ifstream envelope(argv[2],std::ios::binary);envelope.read(reinterpret_cast<char*>(&count),4);
    if(count!=(reach?49:1))throw std::runtime_error("Wrong envelope for take");
    std::vector<Field> fields;fields.reserve(count);for(int k=0;k<count;k++)fields.emplace_back(envelope);
    G::IArchive in(Alembic::AbcCoreOgawa::ReadArchive(),argv[1]);G::ICurves source(in.getTop(),"Fibers");
    auto &reader=source.getSchema();auto neutral=reader.getValue();auto topology=neutral.getCurvesNumVertices();auto radii=reader.getWidthsParam().getExpandedValue().getVals();
    G::OArchive dest(Alembic::AbcCoreOgawa::WriteArchive(),argv[3]);int n=reach?146:144;
    G::OCurves strands(dest.getTop(),"Fibers",dest.addTimeSampling(G::TimeSampling(1./(reach?12.:15.),0.)));
    std::vector<V> p(neutral.getPositions()->size()),out(p.size());
    size_t nearCount=0,before=0,after=0,midInside=0;float furthest=0;double square=0;
    // Choose the drape side in the rest groom so it remains stable as the locks breathe.
    for(int f=0;f<=n;++f){
        double u=reach?std::fmod(((6096-5209)/24.+f/12.)*(layer=="Mantle"?.81:.97)*15.,144.):f;
        auto s0=reader.getValue(G::ISampleSelector(static_cast<Alembic::AbcCoreAbstract::index_t>(int(u)))).getPositions();
        auto s1=reader.getValue(G::ISampleSelector(static_cast<Alembic::AbcCoreAbstract::index_t>(int(u)<144?int(u)+1:144))).getPositions();
        float fract=u-int(u);for(size_t i=0;i<p.size();++i)p[i]=(*s0)[i]+((*s1)[i]-(*s0)[i])*fract;
        float gridTime=reach?std::min(48.f,f/3.f):0;int field=int(gridTime);auto sample=[&](V v){Contact c=fields[field].at(v);if(reach&&field<48)c=mix(c,fields[field+1].at(v),gridTime-field);return c;};
        size_t start=0;
        const auto rest=neutral.getPositions();
        for(size_t strand=0;strand<topology->size();++strand){
            int m=(*topology)[strand];
            int landmark=0;
            for(int j=1;j<m;j++)if(std::abs((*rest)[start+j].z-128.)<std::abs((*rest)[start+landmark].z-128.))landmark=j;
            bool front=(*rest)[start+landmark].y>.15f;
            bool swept=front && (zone=="Glade"||zone=="Walk"||reach);
            if(swept)front=false;
            float sign=front?1.f:-1.f;
            for(int j=0;j<m;j++){
                const size_t i=start+j;V v=p[i],original=v;
                if(j>=2&&v.z<149.f){
                    float attachment=smooth((149.f-v.z)/(reach?4.f:10.f));
                    if(swept){
                        float side=(*rest)[start+landmark].x>0?1.f:-1.f;
                        v.x+=side*4.0f*attachment;
                    }
                    float boundary=fields[field].surface(v,front);
                    if(reach&&field<48)boundary+=(fields[field+1].surface(v,front)-boundary)*(gridTime-field);
                    float d=boundary-sign*v.y;
                    // Smooth maximum with a short adhesion zone: moving air never creates a hinge.
                    float correction=d<-1.8f?0.f:(d>1.8f?d:(d+1.8f)*(d+1.8f)/7.2f);
                    v.y+=sign*correction*attachment;
                }
                out[i]=v;
                if(j<2||original.z<54||original.z>146)continue;
                ++nearCount;if(sample(original).d<0)++before;
                if(sample(v).d<-.05f)++after;
                if(j>2&&sample((v+out[i-1])*.5f).d<-.05f)++midInside;
                float move=(v-original).length();square+=move*move;furthest=std::max(furthest,move);
            }
            start+=m;
        }
        G::OCurvesSchema::Sample frame;frame.setPositions(G::P3fArraySample(out));
        if(!f){frame.setCurvesNumVertices(G::Int32ArraySample(topology->get(),topology->size()));frame.setType(G::kLinear);frame.setWrap(G::kNonPeriodic);frame.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(radii->get(),radii->size()),G::kVertexScope));}
        strands.getSchema().set(frame);
    }
    std::cout<<zone<<" "<<layer<<" samples "<<nearCount<<" inside before "<<before<<" after "<<after<<" segment midpoints inside "<<midInside<<" mean square shift "<<square/nearCount<<" max cm "<<furthest<<"\n";
    return after>nearCount/2000||midInside>nearCount/1000;
}
