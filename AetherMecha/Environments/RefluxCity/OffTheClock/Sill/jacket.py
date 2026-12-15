"""Check the exposed wrist, forearm and fingers against the jacket torso."""

from carry import *
import seamtest as st

fr = np.r_[80:146, 171:188, 234:272, 289:316]
shell = a.data("Mechanic | continuous armholes")
arm = sum(
    shell["w"][:, list(shell["names"]).index("J_Bip_" + s + "_" + k)]
    for s in "LR"
    for k in ("UpperArm", "LowerArm")
)
shell = st.group(shell, arm[shell["tri"]].mean(1) < 0.48)
for s in "RL":
    hand(s)
    v, g, tri = skin(s, fr)
    sel = ~np.isin(g, ["Shoulder", "UpperArm"])
    els = p.world(p.fk("J_Bip_" + s + "_LowerArm")[0])[fr]
    shell_hits = []
    for j, i in enumerate(fr):
        exposed = sel & (np.linalg.norm(v[j] - els[j], axis=1) > 7)
        body = trimesh.Trimesh(a.surface(shell, i), shell["tri"], process=False)
        limb = trimesh.Trimesh(v[j], tri[np.all(exposed[tri], 1)], process=False)
        hits = st.hits(limb, body) + st.hits(body, limb)
        if hits:
            shell_hits.append([int(i), int(hits)])
    print("Jacket", s, len(fr), shell_hits, flush=True)
