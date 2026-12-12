"""Pose the licensed BodyParts3D bones around the crawler's four ground contacts."""
from pathlib import Path
import numpy as np
from math import pi
from mathutils import Vector

# Convert the old crawl contact space into a narrower thorax and a shorter stride.
BODY_SCALE=np.array([.56,.72,.655])
HEAD_SCALE=np.array([.52,.56,.515])
ORIGIN=np.array([-9.,49.,113.])

def bone_parts(mesh,tube,limbs,align):
    source=np.load(Path(__file__).resolve().parents[1]/'Source/Relief/PaleOsteology/Bones.npz')
    shoulders=[v[1][0]*BODY_SCALE for v in limbs[:2]]
    clavicle_center=np.mean(shoulders,axis=0)
    pelvis=np.mean([v[1][0]*BODY_SCALE for v in limbs[2:]],axis=0)
    up=clavicle_center-pelvis;up/=np.linalg.norm(up)
    # Sternum lies below the spine as the trunk pitches forward to crawl.
    forward=np.array([0.,up[2],-up[1]])
    axes={key:np.array([x,y,z],float) for key,x,y,z in [('h',160,-69,1333),('e',220,-68,1048),('w',247,-90,822),('p',80,-83,820),('k',91,-73,403),('a',84,-73,61)]}
    for key in source.files:
        if not key.endswith('_v'):continue
        name=key[:-2];v=source[key].astype(float);face=source[name+'_f'][:,::-1]
        jaw=name=='mandible' or ('lower_' in name and 'tooth' in name)
        cranium=jaw or ('tooth' in name or name.endswith(('frontal_bone','occipital_bone','temporal_bone','parietal_bone','sphenoid_bone','zygomatic_bone','nasal_bone','maxilla')))
        if cranium:
            x,y,z=v.T
            # The eye socket, cheek arch, dental roots, jaw sockets and back of the
            # cranium are registered as a unit. Taper the lower jaw from the condyles.
            X=(x+.72)*.101*(1.-.105*np.clip((1510-z)/75,0,1))
            Y=(-y-93)*.104
            Z=(z-1529)*.105+5.6
            if jaw:
                # Small hinge opening about the condyles. Both tooth rows stay seated.
                angle=.12;dy=Y-.8;dz=Z-3.5
                Y=.8+dy*np.cos(angle)+dz*np.sin(angle)
                Z=3.5+dz*np.cos(angle)-dy*np.sin(angle)
            p=np.c_[X,Y,Z]
            mesh('Dentition' if 'tooth' in name else ('Mandible' if jaw else 'Cranium'),ORIGIN+p/HEAD_SCALE,face,'jaw' if jaw else 'head')
            continue
        side=1 if name.startswith('left_') else -1
        kind=name.split('_')[-1]
        tissue=any(term in name for term in ('abdominis','gluteus','sartorius','tibialis','brachialis','biceps','carpi','vastus','deltoid','pectoralis','sternocleidomastoid'))
        if tissue:
            side=-1
            if any(t in name for t in ('biceps','brachialis','deltoid')):kind='humerus'
            if 'carpi' in name:kind='radius'
            if any(t in name for t in ('sartorius','vastus')):kind='femur'
            if 'tibialis' in name:kind='tibia'
        if kind in ('femur','fibula','tibia','radius','ulna','humerus'):
            leg=kind in ('femur','fibula','tibia')
            joint=limbs[(1 if side>0 else 0)+(2 if leg else 0)][1]*BODY_SCALE
            if kind in ('humerus','femur'):first,last=('p','k') if leg else ('h','e');a,b=joint[:2]
            else:first,last=('k','a') if leg else ('e','w');a,b=joint[1:]
            start,end=axes[first]*[side,1,1],axes[last]*[side,1,1]
            rel=(v-start)*[1,-1,1];d=(end-start)*[1,-1,1];u=d/np.linalg.norm(d);s=rel@u/np.linalg.norm(d)
            perp=rel-(s[:,None]*d)
            p=a+(b-a)*s[:,None]+.096*(perp@align(d,b-a).T)
        else:
            x,y,z=v.T;s=(z-820)/516
            p=pelvis+s[:,None]*(clavicle_center-pelvis)+np.c_[x*.105,np.zeros_like(z),np.zeros_like(z)]+(-y-73)[:,None]*.099*forward
            if name.endswith('cervical_vertebra'):
                # Cervical column curves out of the thorax as the head comes up.
                s=np.clip((z-1387)/92,0,1)
                anchor=clavicle_center+(clavicle_center-pelvis)*.101
                p=anchor+s[:,None]*(BODY_SCALE*ORIGIN+[0,-2,0]-anchor)+np.c_[x*.097,np.zeros_like(z),np.zeros_like(z)]+(-y-66)[:,None]*.09*forward
        mesh('Tissue' if tissue else 'Axial',p/BODY_SCALE,face,'body')
    # Fine flexible black conduits accompany the limbs, leaving the joint surfaces readable.
    for j,(_,links,_) in enumerate(limbs):
        a,b,c=links*BODY_SCALE;sg=1 if j%2 else -1
        for k in range(3):
            t=np.linspace(0,1,22)
            p=(1-t[:,None])**2*a+2*(1-t[:,None])*t[:,None]*b+t[:,None]**2*c
            p[:,0]+=sg*(1.1+.42*k)*np.sin(t*pi);p[:,2]+=(k-1)*.55
            tube(p/BODY_SCALE,(.18+.26*np.sin(t*pi))/.58,'Alloy','body',7)
    # Silver-black fibre follows each side of the separate mobile mandible.
    for sg in (-1,1):
        t=np.linspace(0,1,22)
        p=np.c_[sg*(2.65+2.82*t),8.1-6.2*t,-2.95+2.9*t*t]
        tube(ORIGIN+p/HEAD_SCALE,(.12+.11*np.sin(pi*t))/.53,'Alloy','jaw',8)

def wisps(tube):
    # Locks cross the forehead in a shallow S. They peel away from the skull at
    # three points, leaving the surviving eye and the broken ridge exposed.
    rng=np.random.default_rng(974);t=np.linspace(0,1,31)
    for j in range(54):
        q=j/54
        x=(1-t)**2*(5.8-2*q)+2*t*(1-t)*(-1.-3*q)+t*t*(-10.0-5.5*q)
        z=(1-t)**2*(35.4-1.4*q)+2*t*(1-t)*(32.-8*q)+t*t*(12.5-8.5*q)
        y=13.0+9.6*np.sin(t*pi*.87)-2.9*q+np.sin(8*t+q*3.2)*.58
        y+=1.8*np.sin(t*pi)
        tube(ORIGIN+np.c_[x+.67*np.sin(5*t+j*.09),y,z],(.17+.38*rng.random())*(.18+.82*np.sin(.15+2.82*t))*(1-.93*t**4),'Fibres','hair',5)

def fangs(phase,tube):
    """A pair of mercury canines. The second strand pulls into a liquid bridge at the tip."""
    for sg in (-1,1):
        lead=2*pi*(phase+.11*sg);t=np.linspace(0,1,31);stretch=.5+.5*np.sin(lead)
        # In final head cm. The fang is rooted in the maxillary canine arcade.
        pts=np.c_[sg*(1.94+3.2*t+1.24*np.sin(pi*t)+.45*np.sin(4*t+lead)*t*t),
                  9.14+(5.4+3.1*stretch)*t+1.6*np.sin(pi*t),
                  -.70-(10.25+3.0*stretch)*t**1.11]
        radius=(.67*(1.-t)**.66+.018)*(1.+.18*np.sin(12*t-lead)*t)
        for lane in (0,1):
            p=pts.copy()
            if lane:
                p[:,0]+=sg*.37*np.sin(pi*t)*(1.+.3*np.sin(5*t+lead));p[:,1]-=.46*np.sin(pi*t)
            tube(p,radius*(.39 if lane else 1.),10)
        p=pts[-1]+np.c_[.10*np.sin(t*4+lead)*t,.15*t,-t*(.70+1.75*(1.-stretch))]
        tube(p,.018+.050*np.sin(t*pi)**2+.095*t**6,7)

