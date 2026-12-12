"""Bleed valve stations (metres) and ceiling ballasts scheduled for intermittent failure."""
vents=[(-1,8.2,3.23), (1,19.2,3.23),(-1,32.1,2.42),(1,44.5,2.42),
       (1,52.5,2.42),(-1,66.8,2.42),(-1,76.4,2.42),(1,86.1,2.42)]
failed_bays=(-2,1,4,7,9,11,14,17)
def outlet(side,y,z):
    # First two stations tap the wall mains. Others tap the header tanks.
    return (side*(4.49 if z>3 else 3.46),y,z+.09)
