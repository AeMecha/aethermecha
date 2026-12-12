#include <Alembic/AbcGeom/All.h>
#include <Alembic/AbcCoreOgawa/All.h>
#include <cstdint>
#include <fstream>
#include <stdexcept>
#include <vector>

namespace G = Alembic::AbcGeom;
template<class T> void read(std::ifstream& input, T* data, size_t count) {
    if (!input.read(reinterpret_cast<char*>(data), count * sizeof(T)))
        throw std::runtime_error("Truncated refuge strand samples");
}
int main(int argc,char** argv) {
    if (argc!=4) return 1;
    std::ifstream input(argv[1],std::ios::binary);
    int32_t header[3]; read(input,header,3);
    size_t count=size_t(header[0])*header[1];
    std::vector<int32_t> vertices(header[0],header[1]);
    std::vector<float> widths(count); read(input,widths.data(),count);
    std::vector<G::V3f> points(count);
    G::OArchive rest(Alembic::AbcCoreOgawa::WriteArchive(),argv[2]);
    G::OArchive motion(Alembic::AbcCoreOgawa::WriteArchive(),argv[3]);
    G::OCurves base(rest.getTop(),"Fibers");
    G::OCurves wind(motion.getTop(),"Fibers",motion.addTimeSampling(G::TimeSampling(1./12.,0.)));
    for (int i=0;i<header[2];i++) {
        read(input,points.data(),count);
        G::OCurvesSchema::Sample frame;
        frame.setPositions(G::P3fArraySample(points));
        if (!i) {
            frame.setCurvesNumVertices(G::Int32ArraySample(vertices));
            frame.setType(G::kLinear); frame.setWrap(G::kNonPeriodic);
            frame.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(widths),G::kVertexScope));
            base.getSchema().set(frame);
        }
        wind.getSchema().set(frame);
    }
}
