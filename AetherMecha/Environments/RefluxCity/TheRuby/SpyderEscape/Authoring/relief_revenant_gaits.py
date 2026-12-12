"""Contact-driven locomotion in the creature's anatomical frame (centimetres)."""
import math
import numpy as np
from relief_revenant_pose import anchors, rotation, between, chain, PELVIS, CHEST, HEAD, TAU

DRAG_STRIDE = 46.
CRAWL_STRIDE = 57.

def contact(phase, stride, stance):
    """Linear world plant, then a Hermite recovery with matching endpoint velocity."""
    q = phase % 1.
    t = max(0., (q-stance)/(1.-stance))
    return stride*(stance*.5-q+t*t*(3.-2.*t)), math.sin(math.pi*t)**2

def pose(phase, crawling):
    a=TAU*phase
    wave=math.sin(a)
    rot=lambda axis,angle: rotation(np.eye(3)[axis],angle)
    if crawling:
        pelvis=np.array([1.8*wave,-7.,31.5+1.5*math.cos(a+.35)])
        hips=rot(2,.095*wave)@rot(0,-.77)
        rib=rot(2,-.11*wave)@rot(0,-1.26+.045*math.sin(a-.5))
        neck=rot(2,-.10+.15*math.sin(a-1.10))@rot(1,-.105)@rot(0,-.24+.026*math.sin(a-.85))
    else:
        pelvis=np.array([2.7+2.65*math.cos(a-.50),.80*math.sin(a-.2),74.4+1.35*math.cos(a-.25)])
        hips=rot(1,-.064-.044*wave)@rot(2,.102*math.cos(a-.22))
        rib=rot(2,-.09-.092*math.cos(a-.60))@rot(1,.053+.038*math.cos(a-.56))@rot(0,-.168-.041*math.sin(a-.58))
        # She listens across the rail before the skull settles over the weight-bearing leg.
        listen=(.5+.5*math.cos(a-.38))**2
        neck=rot(2,.07+.205*listen)@rot(1,-.076-.054*listen)@rot(0,-.071+.035*math.sin(a-.18))
    chest=pelvis+rib@(CHEST-PELVIS)
    head=pelvis+rib@(HEAD-PELVIS)
    jp=HEAD+[0.,.8,3.5]
    tr={'trunk':(PELVIS,pelvis,rib),'pelvis':(PELVIS,pelvis,hips),'head':(HEAD,head,neck),
        'jaw':(jp,head+neck@(jp-HEAD),neck@rot(0,-.33-.044*math.sin(a-.45)))}
    for s in (-1,1):
        h,k,an,sh,el,wr=anchors(s)
        H=pelvis+hips@(h-PELVIS)
        shoulder=pelvis+rib@(sh-PELVIS)
        def solve(start,target,pole,p,q,r):
            return chain(start,target,np.asarray(pole,float),np.linalg.norm(q-p),np.linalg.norm(r-q))
        def segment(name,rest,tip,start,end):
            tr[name+str(s)]=(rest,start,between(tip-rest,end-start))
        gap=np.zeros(3)
        if crawling:
            offset,lift=contact(phase+(.04 if s<0 else .54),CRAWL_STRIDE,.65)
            # The hand carries the weight across the heel of the palm, fingertips ahead.
            handrot=rot(2,-s*.16)@rot(0,1.17-.30*lift)
            palm=np.array([s*(24.4+2.5*lift),50.+offset,6.9+7.*lift])
            elbow,wrist=solve(shoulder,palm,[s,-.55,.18],sh,el,wr)
            rear,hike=contact(phase+(.54 if s<0 else .04),CRAWL_STRIDE,.68)
            footrot=rot(2,s*.25)@rot(0,-.68+.12*hike)
            foot=np.array([s*(16.5+hike*2),-49.+rear,15.2+3.6*hike])
            knee,ankle=solve(H,foot,[s*.52,.83,-1.35],h,k,an)
            # Knees plant at the floor. Solve from that knee to keep the shin in length.
            if knee[2]<3.5:
                vec=knee-H;vec[2]=3.5-H[2]
                vec[:2]*=np.sqrt(max(.1,np.linalg.norm(k-h)**2-vec[2]**2))/np.linalg.norm(vec[:2]);knee=H+vec
                vec=foot-knee;ankle=knee+vec*(np.linalg.norm(an-k)/np.linalg.norm(vec))
        else:
            # Sound side takes the weight. The other toe trails without a recovery lift.
            offset,lift=contact(phase+.04,DRAG_STRIDE,.68)
            if s>0:
                pitch=-.23*lift;footrot=rot(2,-.045)@rot(0,pitch)
                foot=np.array([10.5,offset,6.2+7.*lift])
            else:
                gap=np.array([-2.3,-2.4,-5.2-.95*math.cos(a-.5)])
                pitch=-.54-.12*math.sin(a-.85);footrot=rot(2,.46+.055*wave)@rot(1,-.12)@rot(0,pitch)
                sole=min((footrot@np.array([xx,yy,-5.4]))[2] for xx in (-2,2) for yy in (-5.,17.))
                foot=np.array([-17.3-2.0*math.sin(a-.25),-32.5+6.8*math.sin(a-.95),.30-sole])
            knee,ankle=chain(H,foot-gap,np.array([-.40 if s<0 else .08,1.,-.10]),np.linalg.norm(k-h),np.linalg.norm(an-k))
            ankle+=gap
            offset=(8. if s<0 else 5.)*math.cos(a-.61)
            reach=(.5+.5*math.cos(a-1.15))**2 if s<0 else 0.
            palm=shoulder+[s*(5.5+2.3*math.sin(a-.67)+2.8*reach),4.6+s*offset+13.*reach,-49.+1.1*math.sin(a-.92)+7.2*reach]
            elbow,wrist=solve(shoulder,palm,[s*.54,-1.,-.12],sh,el,wr)
            handrot=rot(2,-s*(.13+.14*reach))@rot(1,s*.058*math.sin(a-1.35))@rot(0,-.12+.11*math.cos(a-1.16))
        segment('thigh',h,k,H,knee);segment('shin',k,an,knee+gap,ankle)
        segment('arm',sh,el,shoulder,elbow);segment('fore',el,wr,elbow,wrist)
        tr['foot'+str(s)]=(an,ankle,footrot);tr['hand'+str(s)]=(wr,wrist,handrot)
    return tr

