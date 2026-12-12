"""Restore the fine silhouette against the forest fog on Lhaeira's right.

The foreground and two forest-only plates below share the camera, sample
times and resolution. Recover the fine hair coverage before applying the
shot's lens softness. The surrounding forest keeps its own focal distance.
"""
import os
import cv2
import numpy as np
import OpenImageIO as oiio

from finish_shoulder import EYE_MARKS, ease, source_image

START = 51
END = 83
FOREST = 1848


def finish_flyaways(frame, base, output, plates):
    local = frame - FOREST
    strength = ease((local - START) / 7) * ease((END - local) / 10)
    if strength == 0:
        return

    # A feathered window follows the eyes through the push-in and head turn.
    # These coordinates use the same measured reference as the strand pass.
    marks = np.asarray(EYE_MARKS)
    left, right = np.array([np.interp(local, marks[:, 0], col)
                            for col in marks[:, 1:].T]).reshape(2, 2)
    axis = right - left
    scale = 120.0 / np.dot(axis, axis)
    spec, original = source_image(base)
    x = np.arange(spec.width, dtype='f') * (1680 / spec.width) - left[0]
    y = np.arange(spec.height, dtype='f')[:, None] * (704 / spec.height) - left[1]
    across = 340 + (x * axis[0] + y * axis[1]) * scale
    down = 143 + (y * axis[0] - x * axis[1]) * scale
    mask = strength * ease((across - 32) / 48) * ease((245 - across) / 35) * ease((down - 203) / 55)
    rows, cols = np.nonzero(mask)
    roi = np.s_[max(0, rows.min()-4):min(spec.height, rows.max()+5),
                max(0, cols.min()-4):min(spec.width, cols.max()+5)]

    def read_crop(layer):
        path = plates / layer / base.name
        _, image = source_image(path)
        return image[roi][:, :, :3].astype('f')

    forest = read_crop('ForestPlate')
    foreground = read_crop('FiberFocus')
    sharp_forest = read_crop('FiberBackground')
    # The green channel separates garnet fibers from green foliage and blue fog.
    # Recover premultiplied fiber color so leaves can still move behind the wisps.
    alpha = np.clip((sharp_forest[:, :, 1] - foreground[:, :, 1]) /
                    np.maximum(sharp_forest[:, :, 1] - .0025, .002), 0, 1)
    premul = foreground - (1 - alpha[:, :, None]) * sharp_forest
    # The strands are near the plane of her face. Give them a small, continuous
    # lens footprint in the 4K master rather than the far forest's blur circle.
    sigma = .72 * spec.width / 3840
    blurred = cv2.GaussianBlur(premul, (0, 0), sigma)
    coverage = cv2.GaussianBlur(alpha, (0, 0), sigma)
    fibers = blurred + (1 - coverage[:, :, None]) * forest
    src = original[roi][:, :, :3].astype('f')
    w = mask[roi].astype('f')[:, :, None]
    original[roi][:, :, :3] = src + (fibers - src) * w

    tmp = output.with_name(output.stem + '.fibers.exr')
    writer = oiio.ImageOutput.create(str(tmp))
    if not writer or not writer.open(str(tmp), spec):
        raise OSError(f'Cannot write {tmp}')
    try:
        if not writer.write_image(original):
            raise OSError(writer.geterror())
    finally:
        writer.close()
    os.replace(tmp, output)
