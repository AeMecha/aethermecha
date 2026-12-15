"""Measure the left load path on every frame in the receiving angle."""

from carry import *

hand("L")
ix = np.arange(171, 188)
vertices, g, _ = skin("L", ix)
q = np.einsum("fij,fvj->fvi", after[ix].inv().as_matrix(), vertices - cen[ix, None, :])
dist = (abs(q) - [16.45, 16.42, 2.54]).max(2) * 10
for i, a in zip(ix, dist):
    gap = {
        label: float(a[np.char.startswith(g, label)].min())
        for label in ["Thumb", "Index", "Middle", "LowerArm"]
    }
    print(
        "Receive frame",
        i - 171 + 302,
        "mm",
        {k: round(v, 3) for k, v in gap.items()},
        "contacts within 1 mm",
        int(np.sum(a < 1.0)),
    )
    assert (
        a.min() >= -0.2
        and gap["LowerArm"] > 2
        and max(gap[k] for k in ("Thumb", "Index", "Middle")) < 1
    )
