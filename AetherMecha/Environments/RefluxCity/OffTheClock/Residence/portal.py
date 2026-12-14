# Articulated roll-up on the outside of the portal. Retract above the corridor.
for side in (-1, 1):
    x = 0.869 * side
    b((x, 3.62, 1.271), (0.043, 0.115, 2.51), "Steel")
    b((x, 3.72, 1.255), (0.041, 0.042, 2.505), "Frame")
    path = [(x, track_y, 0.028), (x, track_y, bend)]
    path += [
        (x, track_y + radius * (1 - cos(a * pi / 48)), bend + radius * sin(a * pi / 48))
        for a in range(1, 25)
    ]
    path += [(x, 5.56, bend + radius)]
    pipe(path, 0.021, "Zinc")
    for y in [4.19, 5.41]:
        c((x, y, 2.966), (x, y, 3.94), 0.017, "Cast")
        b((x, y, 2.934), (0.072, 0.102, 0.019), "Steel")
    for z in [0.18, 0.73, 1.31, 1.87, 2.29]:
        b((x, 3.596, z), (0.055, 0.09, 0.061), "Cast")
b((0, 3.594, 2.46), (1.728, 0.04, 0.334), "Black")
b((0, 3.606, 2.317), (1.728, 0.032, 0.08), "Rubber")
# Corridor layers and edge of a side return. Preserve the empty threshold.
for x in [-1.55, 1.86]:
    b((x, 6.18, 1.95), (0.27, 0.23, 3.9), "Cast")
    for z in [0.34, 2.53, 2.62]:
        b((x, 6.18, z), (0.34, 0.28, 0.04), "Steel")
    for dx in [-0.11, 0.11]:
        b((x + dx, 6.039, 1.9), (0.038, 0.086, 3.8), "Steel")
    beam((x, 6.08, 2.48), (x, 5.39, 3.89), 0.143, 0.157, "Steel")
for x in [-1.12, -1.29, -1.41]:
    c((x, 6.874, 0), (x, 6.874, 3.91), 0.047, "Teal")
    for z in [0.42, 1.73, 2.81]:
        c((x, 6.874, z), (x, 6.874, z + 0.052), 0.063, "Zinc")
for z in [0.31, 0.43, 2.68]:
    c((-4.6, 6.9, z), (-1.15, 6.9, z), 0.038, "Steel")
for y in [5.72, 6.7]:
    b((1.46, y, 0.006), (10, 0.032, 0.008), "Spare")
for j in range(24):
    b((1.65 + j * 0.092, 6.23, 1.74), (0.037, 0.102, 3.48), "Teal")
part("Guide", 0.002)
# Interlocking flexible gasket, pressed front and uninterrupted exterior skin.
for name in ["Leaf", "FootLeaf"]:
    b((0, 0, 0), (1.672, 0.067, 0.125), "Frame")
    b((0, 0.036, 0), (1.674, 0.005, 0.125), "Cast")
    plaque((0, -0.035, 0), -X, Z, 1.644, 0.124, 0.009, 0.006, "Steel")
    b((0, -0.039, 0.024), (1.577, 0.009, 0.027), "Cast")
    b((0, 0.0, 0.072), (1.655, 0.012, 0.019), "Rubber")
    if name == "FootLeaf":
        b((0, 0, -0.068), (1.66, 0.063, 0.008), "Rubber")
        for i in range(-5, 6):
            b((i * 0.127, -0.041, -0.026), (0.071, 0.009, 0.022), "Ochre")
    for x in (-0.78, 0.78):
        c((x, -0.042, -0.021), (x, -0.038, -0.021), 0.009, "Zinc", 8)
    for side in (-1, 1):
        c((side * 0.827, 0, 0), (side * 0.857, 0, 0), 0.008, "Zinc", 12)
        c((side * 0.842, 0, 0), (side * 0.848, 0, 0), 0.021, "Rubber", 18)
    part(name, 0.0013)
    i = 0 if name == "FootLeaf" else 1
    _, y, z, a = shutter(i, 1)
    obj = bpy.context.object
    obj.location = fab.point((0, y, z))
    obj.rotation_euler.x = a
    if i:
        for j in range(2, count):
            link = obj.copy()
            bpy.context.collection.objects.link(link)
            _, y, z, a = shutter(j, 1)
            link.location = fab.point((0, y, z))
            link.rotation_euler.x = a
# Solid enclosure, home-made bell bypass switch, a chipped door plate and a key hook.
b((-1.88, 2.91, 1.30), (0.427, 0.087, 0.763), "Frame")
plaque((-1.88, 2.856, 1.30), -X, Z, 0.39, 0.718, 0.039, 0.028, "Steel")
plaque((-1.885, 2.831, 1.411), -X, Z, 0.312, 0.231, 0.019, 0.026, "Black")
for i in range(4):
    for j in range(3):
        b(
            (-1.779 - j * 0.064, 2.826, 1.258 - i * 0.05),
            (0.054, 0.055, 0.037),
            "Spare" if i != 3 else "Teal",
        )
for i in range(5):
    b((-1.88, 2.83, 1.593 + i * 0.01), (0.211, 0.032, 0.005), "Black")
c((-1.998, 2.842, 1.15), (-1.998, 2.799, 1.15), 0.04, "Copper", 32)
c((-1.998, 2.799, 1.15), (-1.998, 2.796, 1.15), 0.027, "Mint", 32)
for i in [-1, 1]:
    wire(
        [
            (-1.839 + i * 0.025, 2.907, 0.95),
            (-1.83 + i * 0.028, 2.91, 0.826),
            (-2.187, 3.1, 0.75),
            (-2.235, 3.275, 1.97),
        ],
        0.009,
        "Black",
    )
    b((-1.883 + i * 0.188, 3.088, 1.85), (0.029, 0.34, 0.039), "Steel")
plaque((-1.885, 2.918, 1.839), -X, Z, 0.669, 0.236, 0.021, 0.046, "Timber")
plaque((-1.885, 2.889, 1.839), -X, Z, 0.628, 0.199, 0.014, 0.018, "Bottle")
for i in [-1, 1]:
    c(
        (-1.885 + i * 0.29, 2.869, 1.839),
        (-1.885 + i * 0.29, 2.9, 1.839),
        0.009,
        "Zinc",
        12,
    )
for i in range(3):
    c(
        (-2.25 - i * 0.084, 3.33, 1.258),
        (-2.25 - i * 0.084, 3.193, 1.258),
        0.01,
        "Steel",
    )
    if i != 1:
        hoop((-2.25 - i * 0.084, 3.202, 1.231), X, Z, 0.027, 0.003, "Zinc")
        for k in range(2):
            beam(
                (-2.25 - i * 0.084, 3.201, 1.205),
                (-2.276 - i * 0.084 + 0.037 * k, 3.202, 1.11),
                0.017,
                0.005,
                "Zinc" if k == 1 else "Copper",
            )
part("EntryKit", 0.0012)
letters("JAY   +   RYDER", (-1.885, 2.879, 1.854), -X, 0.058, 0.50, "Porcelain")
letters("06    /    PRIVATE", (-1.885, 2.878, 1.791), -X, 0.022, 0.315, "Spare")
letters("CALL   /   06", (-1.883, 2.811, 1.445), -X, 0.022, 0.225, "Mint")
letters("OPEN", (-1.883, 2.811, 1.369), -X, 0.037, 0.162, "Spare")
part("Nameplate", 0)
