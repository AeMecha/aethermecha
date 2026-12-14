import perform as p
import sys

p.part = sys.argv[1] if len(sys.argv) > 1 else "Workshop"
p.N = p.parts[p.part] + 1
p.t = p.np.arange(p.N) / 24
p.approach()
for jay in [True, False]:
    p.bake(jay)
    for dt in [float(x) for x in sys.argv[2:]] or [1]:
        for side in ["L", "R"]:
            b = "J_Bip_" + side + "_"
            print("t", dt, side)
            for k in [
                "Hand",
                "Index1",
                "Index3_end",
                "Middle3_end",
                "Ring3_end",
                "Little3_end",
                "Thumb3_end",
            ]:
                if b + k in p.ref:
                    print(k, p.world(p.fk(b + k)[0])[round(dt * 24)].round(2))
