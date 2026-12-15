from film import *
from PIL import Image, ImageDraw


def board(job, keys, size=398, cols=3):
    h = round(size * 9 / 16)
    page = Image.new("RGB", (size * cols, (h + 14) * ((len(keys) + cols - 1) // cols)))
    with ThreadPoolExecutor(5) as pool:
        for j, (key, img) in enumerate(
            zip(keys, pool.map(lambda i: r.develop(("Workshop" + job, i), True), keys))
        ):
            xy = (j % cols * size, j // cols * (h + 14))
            page.paste(Image.fromarray(img).resize((size, h)), xy)
            ImageDraw.Draw(page).text((xy[0] + 6, xy[1] + h), str(key))
    page.save(r.raw / (job + ".jpg"), quality=96)


if __name__ == "__main__":
    board(sys.argv[1], list(map(int, sys.argv[2:])))
