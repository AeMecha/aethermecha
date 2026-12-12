"""Fit the existing projector performances to the floor's six skeletons."""
from cast_fire_dance import D, rigs, transfer
import gzip
import json

inventory = json.loads((D / 'hologram_inventory.json').read_text())
takes = {'03': json.loads((D / 'cast_fire_dance.json').read_text())}
for label, source in sorted(inventory.items()):
    unit = label[-2:]
    if unit == '03':
        continue
    with gzip.open(D / f'{unit}_original.json.gz', 'rt') as stream:
        original = json.load(stream)
    takes[unit] = {rig: transfer(rig, source['rig'], original, 'A_Ruby_Unit'+unit, source['asset'])
                   for rig in rigs if rig != 'Lhaeira'}
(D / 'projection_cast.json').write_text(json.dumps(takes, indent=2)+'\n')
