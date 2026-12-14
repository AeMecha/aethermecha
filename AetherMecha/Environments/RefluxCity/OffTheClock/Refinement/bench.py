from review import *
from balance import correction

r = Image.new("RGB", (900, 5 * 253))
for j, (part, i) in enumerate(
    [
        ("Workshop", 185),
        ("Workshop", 265),
        ("Workshop", 532),
        ("Delivery", 206),
        ("Delivery", 309),
    ]
):
    x, _ = read(raw / (part + "Review") / f"{i:06}.exr")
    for k, m in enumerate([x, correction(x, part, i)]):
        r.paste(
            Image.fromarray(print_frame(m, 0.85, 2 / 3)).resize((450, 253)),
            (450 * k, 253 * j),
        )
r.save(out / "Bench_balance.jpg", quality=97)
