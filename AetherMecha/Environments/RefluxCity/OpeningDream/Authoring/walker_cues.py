"""Picture frames and original recording offsets at 24 fps / 48 kHz."""
# (sound-wave name, source file, picture in, picture out, source start seconds)
CUES=(
 ('SW_LoaderSeal','mechsuit_closing_hatch.mp3',761,823,0.0),
 ('SW_LoaderTreads','mechsuit_taking_steps.mp3',840,956,.825),
)
# Locate each heel and load transfer on the 24 fps grid nearest the low-band strikes.
HEEL1,LOAD1=865/24,875/24
HEEL2,LOAD2=914/24,924/24
def press(t):
 def ramp(lo,hi):
  x=max(0.,min(1.,(t-lo)/(hi-lo)))
  return x*x*(3.-2.*x)
 return ramp(31.50,31.80)*(1.-ramp(32.02,32.40))
SEALED=801/24

