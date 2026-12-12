"""Human cast and their own VRoid skeletons for the pump exchange."""
D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief'
VR='/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/'
RESIDENT=['Sample1','Sample3','HairSample','Sample2','Sample4','Sample3','Sample1','Sample4','Sample2']
RESIDENT+=['Sample3','Sample1','Sample2','Sample4','HairSample','Sample3','Sample4','Sample1','Sample2','HairSample','Sample1','Sample4','Sample3']
WATCH=['ShiftWatch']*6
UNIFORMS=('Iron','Ash','Flint','Iron','Ash','Flint')
def body(name):return VR+name+'/SK_'+name
def guard_mesh(i):return D+'/SK_Watch_'+UNIFORMS[i]
def watch_take(i):return D+('/A_Rail_KeeperReport' if i==0 else '/A_Watch_Breach'+str(i))
def bone_name(short):
 return {'Head':'J_Bip_C_Head','Spine2':'J_Bip_C_Chest','R-Hand':'J_Bip_R_Hand','L-Hand':'J_Bip_L_Hand','R-Finger21':'J_Bip_R_Middle2','L-Finger21':'J_Bip_L_Middle2'}[short]


def evac_mesh(name):return D+'/SK_Evac_'+name
