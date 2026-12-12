"""Blocking for the service exit, in centimetres and local 24 fps shot time."""
from relief_cues import ramp,REFUGE_EXIT

def crossing(f,start,end,ease):
 # Integrate a trapezoidal velocity profile, including a short planted pause.
 t=max(0,min(f-start,end-start));duration=end-start
 if t<ease:v=t*t/(2*ease)
 elif t>duration-ease:v=duration-ease-(duration-t)**2/(2*ease)
 else:v=t-ease/2
 return v/(duration-ease)

def position(i,t):
 f=t*24
 if i==8:
  approach=crossing(f,-8,43,13);exit=crossing(f,217,362,24)
  return (111-3*approach-7*exit,3664+106*approach+210*exit,4)
 approach=crossing(f,10,111,23);exit=crossing(f,215,350,23)
 return (158-9*approach-8*exit,3546+223*approach+210*exit,4)

def camera(lo,t,v):
 f=t*24;local=t-REFUGE_EXIT/24
 if lo==1080:
  return (227-5*v,3838+28*v,143-3*v),(124-5*v,position(8,local)[1]-17,116+8*v)
 if lo==1140:
  return (4-4*v,3758+7*v,154+v),(5-v,3838,153+v)
 if lo==1180:
  y=position(8,local)[1];return (149+13*v,y+138+4*v,125-3*v),(129,y,126+v)
 if lo==1258:
  y=position(8,local)[1];return (172-5*v,y+128-4*v,110+1*v),(126,y+9,101.+v)
 if lo==1308:
  y=position(8,local)[1];return (204+12*v,4006+91*v,128-3*v),(129,y+3,116+3*v)
 y=position(8,local)[1];return (188+2*v,4076+9*v,129+5*v),(127,y,129+10*v)
