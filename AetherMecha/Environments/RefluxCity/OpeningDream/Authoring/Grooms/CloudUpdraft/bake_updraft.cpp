// Build a seamless guide cache over the approved scalp, fringe and flyaways.
#include <Alembic/AbcCoreOgawa/All.h>
#include <Alembic/AbcGeom/All.h>
#include <algorithm>
#include <cmath>
#include <iostream>
#include <vector>
namespace G = Alembic::AbcGeom;

struct Bend {
    float weight, delay, radialX, radialY, spread, lightness;
};

int main(int argc, char** argv) {
    if (argc != 3) return 1;
    G::IArchive input(Alembic::AbcCoreOgawa::ReadArchive(), argv[1]);
    G::ICurves curves(input.getTop(), "Fibers");
    auto rest = curves.getSchema().getValue();
    auto counts = rest.getCurvesNumVertices();
    auto points = rest.getPositions();
    auto widths = curves.getSchema().getWidthsParam().getExpandedValue();
    auto diameter = widths.getVals();
    G::OArchive output(Alembic::AbcCoreOgawa::WriteArchive(), argv[2]);
    constexpr int samples = 144;
    constexpr double period = 12., tau = 6.283185307179586;
    G::OCurves result(output.getTop(), "Fibers", output.addTimeSampling(G::TimeSampling(period / samples, 0.0)));

    std::vector<Bend> bends(points->size());
    std::vector<G::V3f> posed(points->size());
    size_t offset = 0;
    for (size_t strand = 0; strand < counts->size(); ++strand) {
        int n = (*counts)[strand];
        const auto tip = (*points)[offset+n-1];
        const auto root = (*points)[offset];
        float az = std::atan2(tip.x + .05f, tip.y - .5f);
        float lane = .42f * root.x + .18f * root.y + .08f * tip.x;
        // Crown undercoat is sheltered. Fine fibers peel away from each main lock.
        bool undercoat = strand < 168*83;
        float fine = std::clamp((.020f - (*diameter)[offset] / .74f) / .007f, 0.f, 1.f);
        float strength = undercoat ? .30f : (.91f + .21f * fine);
        for (int j = 0; j < n; ++j) {
            float t = float(j) / (n-1);
            float free = std::clamp((t-.18f)/.82f, 0.f, 1.f);
            bends[offset+j] = {strength*free*free, .35f*std::sin(az-.4f)+.19f*std::sin(lane)-.42f*free+.12f*fine,
                std::sin(az), std::cos(az), std::sin(lane+.55f*az), fine};
        }
        offset += n;
    }
    if (offset != points->size()) return 2;
    double maxRise = 0, maxDrop = 0, maxPinned = 0, maxStretch = 0, maxSpeed = 0;
    std::vector<G::V3f> previous;
    for (int frame = 0; frame <= samples; ++frame) {
        const float phase = float(tau * (frame % samples) / samples);
        for (size_t i = 0; i < posed.size(); ++i) {
            const Bend& b = bends[i];
            const float p = phase + b.delay;
            // Three gentle overlapping swells with different periods. Neighboring
            // tips fan apart slightly on a rise and settle toward the rest shape.
            float lift = .56f*std::sin(2*p-.66f) + .24f*std::sin(3*p+.62f) + .13f*std::cos(p-.4f);
            float carry = .37f*std::sin(2*p-.08f) + .16f*std::sin(p+.7f);
            float fan = .27f + .32f*lift + (.13f+.09f*b.lightness)*b.spread*std::sin(3*p-.19f);
            G::V3f displacement(carry + b.radialX*fan, .32f*carry + b.radialY*fan, .24f+lift);
            posed[i] = (*points)[i] + b.weight*displacement;
        }
        // Keep the segment lengths fixed. The rising ends roll away from the head
        // instead of telescoping along locks that are almost vertical.
        size_t start=0;
        for (size_t c=0; c<counts->size(); ++c) {
            size_t n=(*counts)[c];
            auto priorTarget=posed[start];
            for (size_t j=1; j<n; ++j) {
                size_t i=start+j;
                auto target=posed[i];
                auto delta=target-priorTarget;
                float len=((*points)[i]-(*points)[i-1]).length();
                if (delta.length()>1.e-7f) posed[i]=posed[i-1]+delta*(len/delta.length());
                priorTarget=target;
                maxStretch=std::max(maxStretch, double(std::abs((posed[i]-posed[i-1]).length()-len)));
            }
            const auto d=posed[start+n-1]-(*points)[start+n-1];
            maxRise=std::max(maxRise, double(d.z)); maxDrop=std::min(maxDrop,double(d.z));
            maxPinned=std::max(maxPinned,double((posed[start]-(*points)[start]).length()));
            if(!previous.empty()) maxSpeed=std::max(maxSpeed,double((posed[start+n-1]-previous[start+n-1]).length()*samples/period));
            start+=n;
        }
        previous=posed;
        G::OCurvesSchema::Sample sample;
        sample.setPositions(G::P3fArraySample(posed));
        if(frame==0) {
            sample.setCurvesNumVertices(*counts); sample.setType(G::kLinear); sample.setWrap(G::kNonPeriodic);
            sample.setWidths(G::OFloatGeomParam::Sample(*diameter,G::kVertexScope));
        }
        result.getSchema().set(sample);
    }
    std::cout << counts->size() << " strands, " << samples << " intervals, max tip rise/drop cm " << maxRise << " / "
              << maxDrop << ", max tip speed cm/s " << maxSpeed << ", root drift " << maxPinned
              << ", segment length error cm " << maxStretch << "\n";
    return maxPinned==0 && maxStretch<.001 && maxRise>.5 && maxSpeed<3.0 ? 0 : 3;
}
