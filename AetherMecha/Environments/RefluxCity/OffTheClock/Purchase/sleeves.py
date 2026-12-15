from stage import *
import seamtest

objects = seamtest.probes()
for v in ["Purchase", "Aside"]:
    a.pose(a.read(v))
    result = {}
    for i in range(224, 469):
        result[i] = seamtest.test(objects, i)
    (raw / (v + "Seams.json")).write_text(json.dumps(result))
    print(
        v,
        len([k for k, x in result.items() if sum(x)]),
        np.sum(list(result.values()), axis=0),
    )
