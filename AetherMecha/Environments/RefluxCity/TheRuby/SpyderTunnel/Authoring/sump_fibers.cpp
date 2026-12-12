// The writer accepts one frame at a time so the full strand cache never lives in RAM.
#include <Alembic/AbcGeom/All.h>
#include <Alembic/AbcCoreOgawa/All.h>
#include <iostream>
#include <vector>
#include <stdexcept>
namespace G=Alembic::AbcGeom;
template<class T> void readBlock(std::vector<T>& out){
    if (!std::cin.read(reinterpret_cast<char*>(out.data()),out.size()*sizeof(T))) throw std::runtime_error("incomplete groom stream");
}
int main(int argc,char** argv){
    if(argc!=3)return 1;
    std::vector<int32_t> dims(3);readBlock(dims);
    int n=dims[0],k=dims[1],frames=dims[2];
    if(n<100 || k<8 || frames<2)return 2;
    std::vector<int32_t> counts(n,k);std::vector<G::V3f> positions(n*k);std::vector<float> widths(n*k);
    readBlock(positions);readBlock(widths);
    G::OArchive rest(Alembic::AbcCoreOgawa::WriteArchive(),argv[1]);
    G::OCurves neutral(rest.getTop(),"Fibers");
    G::OCurvesSchema::Sample sample(G::P3fArraySample(positions),G::Int32ArraySample(counts),G::kLinear,G::kNonPeriodic);
    sample.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(widths),G::kVertexScope));neutral.getSchema().set(sample);
    G::OArchive motion(Alembic::AbcCoreOgawa::WriteArchive(),argv[2]);
    G::OCurves cache(motion.getTop(),"Fibers",motion.addTimeSampling(G::TimeSampling(1./12,0)));
    for(int f=0;f<frames;++f){readBlock(positions);sample.setPositions(G::P3fArraySample(positions));cache.getSchema().set(sample);}
}

