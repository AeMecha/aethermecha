"""Arrange the rendered inspection views without retouching the character."""
from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
out = root / 'Renders'
work = Path(os.environ.get('LHAEIRA_WORK', '/tmp/lhaeira-build'))
fpath = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def font(size):
    try:
        return ImageFont.truetype(fpath, size)
    except OSError:
        return ImageFont.load_default(size=size)


def board(dest, title, sub, rows):
    W = 1380
    H = 1080
    bg = (23, 20, 26)
    im = Image.new('RGB', (W, H), bg)
    draw = ImageDraw.Draw(im)
    draw.text((33, 18), title, font=font(33), fill=(236, 228, 223))
    draw.text((35, 66), sub, font=font(17), fill=(187, 160, 167))
    for row, (start, hh) in enumerate(((108, 505), (659, 358))):
        for col, (path, label) in enumerate(rows[row]):
            x = 30 + col * 447
            w = 426
            pic = Image.open(path).convert('RGB')
            pic.thumbnail((w, hh), Image.Resampling.LANCZOS)
            region = Image.new('RGB', (w, hh), (29, 25, 31))
            region.paste(pic, ((w - pic.width) // 2, (hh - pic.height) // 2))
            im.paste(region, (x, start))
            draw.text((x, start + hh + 7), label, font=font(17), fill=(216, 204, 204))
    im.save(out / dest, quality=94, subsampling=0)


board('Lhaeira_Character_Sheet.jpg', 'Lhaeira', 'AetherMecha   /   Character study',
      [[(out / (n + '.png'), s)
        for n, s in [('Front', 'Front'), ('Profile', 'Profile'), ('Back', 'Back')]],
       [(out / (n + '.png'), s)
        for n, s in [('Face', 'Face and ears'), ('Pendant',
                                                 'Antique-bronze pendant'), ('Hand',
                                                                             'Silver nail plates')]]])
board('Lhaeira_Deformation.jpg', 'Lhaeira', 'VRM 0.0   /   Reopened export',
      [[(work / ('VRM_' + n + '.png'), s)
        for n, s in [('standing', 'Relaxed standing'), (
            'arm_head', 'Arm lift and head turn'), ('stride', 'Stride and knee flexion')]],
       [(work / ('VRM_' + n + '.png'), s)
        for n, s in [('grasp', 'Finger curl'), ('blink', 'Closed eyelids'), ('vowel', 'Open A vowel')]]])
# Preserve the original likeness-stage observations next to the canonical crop.
early = [work / 'Likeness_front.png', work / 'Likeness_profile.png']
if all(x.exists() for x in early):
    src = Image.open(root / 'References/Lhaeira_Canonical_Portrait.png').convert('RGB')
    w, h = src.size
    ref = src.crop((int(w * .18), 0, int(w * .83), int(h * .49)))
    im = Image.new('RGB', (1440, 455), (23, 20, 26))
    d = ImageDraw.Draw(im)
    d.text((25, 16), 'Lhaeira   /   Likeness study', font=font(27), fill=(232, 225, 222))
    for i, (pic, title) in enumerate([(ref, 'Canonical portrait'),
                                      (Image.open(early[0]), 'Initial front'),
                                      (Image.open(early[1]), 'Initial profile'),
                                      (Image.open(out / 'Face.png'), 'Final face')]):
        pic = pic.convert('RGB')
        pic.thumbnail((340, 330), Image.Resampling.LANCZOS)
        im.paste(pic, (i * 360 + (360 - pic.width) // 2, 61 + (330 - pic.height) // 2))
        d.text((20 + 360 * i, 405), title, font=font(16), fill=(205, 190, 192))
    im.save(out / 'LikenessStudy.jpg', quality=92)
