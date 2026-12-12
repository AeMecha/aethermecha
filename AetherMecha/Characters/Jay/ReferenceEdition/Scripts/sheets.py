"""Build contact sheets from the actual portrait, turnarounds and VRM round-trip proofs."""
from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

root = Path(__file__).resolve().parents[1]
out = root / 'Renders'
work = Path(os.getenv('JAY_WORK', '/tmp/jay-reference'))


def font(size):
    for p in [
            '/usr/share/fonts/truetype/space-grotesk/SpaceGrotesk-Regular.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    ]:
        if Path(p).is_file(): return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)


def header(canvas, title, subtitle):
    d = ImageDraw.Draw(canvas)
    d.text((40, 26), title, font=font(46), fill='#eee6dd')
    d.text((42, 88), subtitle, font=font(20), fill='#c1aaa0')


def panel(canvas, path, rect, label):
    x, y, w, h = rect
    im = Image.open(path).convert('RGB')
    p = im.getpixel((2, 2))
    tile = Image.new('RGB', (w, h), p)
    im.thumbnail((w, h), Image.Resampling.LANCZOS)
    tile.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    canvas.paste(tile, (x, y))
    d = ImageDraw.Draw(canvas)
    d.text((x, y + h + 8), label, font=font(21), fill='#ddd4c9')


c = Image.new('RGB', (1640, 1240), '#201e20')
header(c, 'Jay', 'AetherMecha   /   Character turnaround')
for i, (name, caption) in enumerate([('Front', 'Front'), ('FacingLeft', 'Facing left'),
                                     ('Back', 'Back'), ('FacingRight', 'Facing right')]):
    panel(c, out / (name + '.png'), (40 + i * 392, 139, 382, 556), caption)
for i, (name, caption) in enumerate([('Face', 'Face and scarf'), ('Glove', 'Fingerless glove'),
                                     ('Boot', 'Field boot'),
                                     ('Unreal_Portrait', 'Unreal Engine 5.8.4')]):
    panel(c, out / (name + '.png'), (40 + i * 392, 756, 382, 405), caption)
c.save(out / 'Jay_Character_Sheet.jpg', quality=94, subsampling=0)
c = Image.new('RGB', (1640, 770), '#201e20')
header(c, 'Jay in motion', 'Reopened VRM   /   Pose checks')
for i, (name, caption) in enumerate([('Reach', 'Raised arm and forward reach'),
                                     ('Stride', 'Stride and knee bend'),
                                     ('Seated', 'Seated posture'), ('Grip', 'Closed grip')]):
    panel(c, out / ('Pose_' + name + '.png'), (40 + i * 392, 139, 382, 550), caption)
c.save(out / 'Jay_Movement_Checks.jpg', quality=93)
# Keep a record of the first facial study, cropped to the head before the garments were fitted.
c = Image.new('RGB', (1270, 620), '#201e20')
header(c, 'Jay’s face', 'Original face reference   /   First Blender fitting')
im = Image.open(root / 'References/jay_1_face.png').convert('RGB')
im = im.crop((134, 96, 902, 921))
im.thumbnail((375, 393))
c.paste(im, (40 + (375 - im.width) // 2, 139))
ImageDraw.Draw(c).text((40, 548), 'Original', font=font(21), fill='#ddd4c9')
for i, (name, caption) in enumerate([('Study_Front', 'Front study'),
                                     ('Study_Profile', 'Profile study')], 1):
    im = Image.open(work / (name + '.png')).convert('RGB')
    im = im.crop((55, 0, 595, 525))
    im.thumbnail((374, 393))
    c.paste(im, (40 + i * 404, 139))
    ImageDraw.Draw(c).text((40 + i * 404, 548), caption, font=font(21), fill='#ddd4c9')
c.save(out / 'Jay_Likeness_Study.jpg', quality=93)

scarf = Image.new('RGB', (1652, 934), '#201e20')
for i, (name, caption) in enumerate([('Scarf_rest', 'At rest'),
                                     ('Scarf_turn', 'Turning and speaking')]):
    x = i * 832
    scarf.paste(Image.open(work / (name + '.png')).convert('RGB'), (x, 0))
    ImageDraw.Draw(scarf).text((x + 20, 887), caption, font=font(23), fill='#ddd4c9')
scarf.save(out / 'Jay_Scarf_Fit.jpg', quality=94, subsampling=0)
