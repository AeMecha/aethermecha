"""Retain the source frames and integrate the shaft only where the depth permits."""

from grade import RAW, OUT, cv2, F, optics, read, print_frame, np, OpenEXR
import sys, shutil, math


def cam(h):
    v = lambda k: float(h["unreal/camera/" + k])
    a, p = map(math.radians, [v("curRot/yaw"), v("curRot/pitch")])
    pos = F([v("curPos/" + s) / 100 for s in "xyz"])
    d = F([math.cos(p) * math.cos(a), math.cos(p) * math.sin(a), math.sin(p)])
    r = F([-math.sin(a), math.cos(a), 0])
    scale = 36 / float(next(v for k, v in h.items() if k.endswith("/focalLength")))
    return np.concatenate((pos, d, r * scale, np.cross(d, r) * scale))


def depth(path):
    with OpenEXR.File(str(path)) as e:
        return F(
            e.channels()["FinalImageMovieRenderQueue_WorldDepth"].pixels[..., 0]
        ).copy(), dict(e.header())


def art(name):
    src = OUT / "Linear"
    src.mkdir(parents=True, exist_ok=True)
    file = next((RAW / name).glob("*.exr"), None)
    if file:
        shutil.copyfile(file, src / (name + ".exr"))
    c, h = read(src / (name + ".exr"))
    print(name, c.shape, cam(h), np.quantile(c @ optics.Y, [0.5, 0.9, 0.99, 0.999, 1]))
    if name == "DropPath":
        zpath = next((RAW / "PrintDepth").glob("*.exr"), None)
        if zpath:
            z, zh = depth(zpath)
            assert z.shape == c.shape[:2] and np.max(abs(cam(zh) - cam(h))) < 0.012
            OpenEXR.File({"units": "cm"}, {"Z": z}).write(str(src / "Depth.exr"))
        else:
            with OpenEXR.File(str(src / "Depth.exr")) as e:
                z = F(e.channels()["Z"].pixels).copy()
        pic = optics.finish(c, z, cam(h))
    else:
        pic = print_frame(c, 1.0 if name == "IntakePath" else 0.85, c.shape[1] / 1920)
    cv2.imwrite(str(OUT / (name + ".png")), pic[:, :, ::-1])


if __name__ == "__main__":
    for name in sys.argv[1:]:
        art(name)
