#include <Alembic/AbcGeom/All.h>
#include <Alembic/AbcCoreOgawa/All.h>
#include <fstream>
#include <stdexcept>
#include <vector>
namespace G = Alembic::AbcGeom;
template<class T> void read(std::ifstream& f, T* p, size_t n) {
    if (!f.read(reinterpret_cast<char*>(p), n*sizeof(T))) throw std::runtime_error("Incomplete strand archive input");
}
int main(int argc, char** argv) {
    if (argc != 3) return 1;
    std::ifstream f(argv[1], std::ios::binary);
    int32_t dims[2];
    read(f,dims,2);
    const size_t n = size_t(dims[0])*dims[1];
    std::vector<G::V3f> points(n);
    std::vector<float> widths(n);
    read(f,points.data(),n); read(f,widths.data(),n);
    std::vector<int32_t> counts(dims[0],dims[1]);
    G::OArchive archive(Alembic::AbcCoreOgawa::WriteArchive(),argv[2]);
    G::OCurves curves(archive.getTop(),"Fibers");
    G::OCurvesSchema::Sample sample(G::P3fArraySample(points),G::Int32ArraySample(counts),G::kLinear,G::kNonPeriodic);
    sample.setWidths(G::OFloatGeomParam::Sample(G::FloatArraySample(widths),G::kVertexScope));
    curves.getSchema().set(sample);
}
