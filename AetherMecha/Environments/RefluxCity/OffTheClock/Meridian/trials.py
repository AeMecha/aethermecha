# Inclusive first, exclusive last. Shot clocks in frames at 24 fps.
tests = {
    "WorkshopTool": ("Workshop", 218, 487),
    "WorkshopBall": ("Workshop", 603, 648),
    "DeliveryFall": ("Delivery", 34, 93),
    "WorkshopKeys": ("Workshop", 120, 218),
    "WorkshopDial": ("Workshop", 218, 272),
    "WorkshopSwitch": ("Workshop", 502, 562),
    "DeliveryWalk": ("Delivery", 134, 444),
    "SupperBack": ("Supper", 0, 302),
    "SupperBite": ("Supper", 520, 818),
    "SupperShadow": ("Supper", 347, 353),
    "SupperWide": ("Supper", 756, 761),
    "StudyKeys": ("Study", 136, 137),
    "StudyDial": ("Study", 232, 233),
    "StudySwitch": ("Study", 529, 530),
}
tests["LabPad"]=("StudyDelivery",306,313)
tests["FilmPad"]=("Delivery",306,313)
tests["LabKeys"]=("Study",136,137)
tests["FilmKeys"]=("Workshop",136,137)
tests["LabDial"]=("Study",230,231)
tests["FilmDial"]=("Workshop",230,231)
tests["LabTest"]=("Study",529,530)
tests["FilmTest"]=("Workshop",529,530)
tests["BodyWrench"]=("WholeWorkshop",300,425)
tests["BodyPress"]=("WholeWorkshop",501,551)
tests["BodyStride"]=("WholeDelivery",142,353)
tests["BodyTaste"]=("WholeSupper",578,657)
tests["BodyPlayer"]=("WholeWorkshop",120,160)
