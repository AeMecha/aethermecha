"""Make the matching aisle seat used next to Jay in the first coach."""
from pathlib import Path
p=Path(__file__).resolve().parent
car=(p/'carriage.py').read_text()
exec(car[:car.index('# Formed steel')])
seats=car[car.index('for x in (-2.9,-.48,2.15):'):car.index('for x in (-3.14')]
exec(seats.replace('(-2.9,-.48,2.15)','(0.,)').replace('(-1,1)','(1,)').replace('y=side*.86','y=0.'))
g.save('SM_NightCompanionSeat')
