"""Replace only the marked mech's breakaway glazing and claw performance."""
from pathlib import Path
a=Path(__file__).resolve().parent
source_text=(a/'relief_exchange_surge_import.py').read_text()
prefix=(a/'relief_overrun_import.py').read_text().split('tex=imp(')[0]
exec(compile(prefix,str(a/'relief_overrun_import.py'),'exec'))
exec(source_text[source_text.index("orig=asset('SM_Line_SealedHull')"):source_text.index('for name,end,material')])
code=(a/'relief_stalker_import.py').read_text().replace("'GC_Breach_'","'GC_UnitTwo_Rake'").replace('frame_end=201','frame_end=176')
exec(code)
