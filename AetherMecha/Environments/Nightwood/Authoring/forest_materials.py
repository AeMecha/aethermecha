"""Prepare normal and cutout maps for the Unreal forest materials."""
from PIL import Image, ImageOps
from pathlib import Path

D = Path(__file__).resolve().parents[1] / 'Source/Woodland'
for label, folder in [('Fern', 'fern_02'), ('Stone', 'rock_moss_set_01'),
                      ('Deadwood', 'dead_tree_trunk_02')]:
    p = D / folder / 'textures'
    im = Image.open(next(p.glob('*_diff_1k.jpg'))).convert('RGBA')
    if label == 'Fern': im.putalpha(Image.open(D / 'FernAlpha.png').convert('L').resize(im.size))
    im.save(D / (label + '.png'))
    r, g, b = Image.open(next(p.glob('*_nor_gl_1k.jpg'))).convert('RGB').split()
    Image.merge('RGB', (r, ImageOps.invert(g), b)).save(D / (label + '_N.png'))
im = Image.open(D / 'Needles.jpg').convert('RGBA')
im.putalpha(Image.open(D / 'Needles_A.jpg').convert('L').resize(im.size))
im.save(D / 'Spruce.png')

Image.new('RGB', (32, 32), (128, 128, 255)).save(D / 'Flat_N.png')

# Preserve the publisher's UV layout for the scanned leaf and needle silhouettes.
for source, opacity, dest in [('NightwoodLeafColor', 'NightwoodLeafOpacity', 'IslandLeaf'),
                              ('FirColor', 'FirOpacity', 'FirSpray')]:
    surface = Image.open(D / (source + '.jpg')).convert('RGBA')
    surface.putalpha(Image.open(D / (opacity + '.jpg')).convert('L').resize(surface.size))
    surface.save(D / (dest + '.png'))
